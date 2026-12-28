"""Exact full-size raster identity for metadata-only copies of ordinary JPEG/PNG files."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from hashlib import file_digest, sha256
import os
from pathlib import Path

from PIL import Image

from ..sources.fingerprints import _safe_stat


@dataclass(frozen=True)
class Raster:
    pixels: bytes
    size: tuple[int, int]
    mode: str
    orientation: int
    color: tuple


def _stat_key(stat):
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


def _png_rendering(file, strong=True):
    """Preserve color/rendering chunks including ones the decoder does not expose."""
    file.seek(8)
    rendering = sha256() if strong else bytearray()
    while True:
        header = file.read(8)
        if len(header) != 8:
            raise ValueError('PNG_INCOMPLETE')
        size = int.from_bytes(header[:4], 'big')
        kind = header[4:]
        if kind == b'IEND':
            return rendering.digest() if strong else rendering
        if kind == b'IHDR':
            data = file.read(size) if size == 13 else b''
            if len(data) != 13 or data[8] != 8:
                raise ValueError('PNG_PRECISION_UNSUPPORTED')
        elif kind in {b'IDAT', b'tEXt', b'iTXt', b'zTXt', b'eXIf', b'tIME', b'pHYs'}:
            file.seek(size, 1)
        else:
            if not strong and len(rendering) + size > 16 * 1024**2:
                raise ValueError("PNG_METADATA_LIMIT")
            update = rendering.update if strong else rendering.extend
            update(header)
            while size:
                block = file.read(min(size, 1 << 16))
                if not block:
                    raise ValueError('PNG_INCOMPLETE')
                update(block)
                size -= len(block)
        file.seek(4, 1)  # CRC


def _metadata(image, file, strong):
    if (image.format not in {'JPEG', 'PNG'} or image.mode not in {'RGB', 'RGBA', 'L', 'LA'}
            or getattr(image, 'n_frames', 1) != 1 or image.width * image.height > 64_000_000):
        return None
    if image.format == 'JPEG' and getattr(image, 'bits', 0) != 8:
        return None
    image.load()
    exif = image.getexif()
    orientation = exif.get(274, 1)
    if orientation not in range(1, 9):
        return None
    exif_ifd = exif.get_ifd(34665) if 34665 in exif else {}
    interop_space = exif.get_ifd(40965).get(1) if 40965 in exif_ifd else None
    profile = image.info.get('icc_profile')
    color = (image.format, None if profile is None else (sha256(profile).digest() if strong else profile),
             exif.get(40961), exif_ifd.get(40961), interop_space, exif.get(34675),
             image.info.get('adobe_transform'),
             _png_rendering(file, strong) if image.format == 'PNG' else None)
    return orientation, color


def _fast_rasters(a, b):
    from contextlib import ExitStack
    from time import perf_counter
    from ..diagnostics import timing
    from ..sources.verification import pinned, saved_roots
    start, total = perf_counter(), 0
    try:
        with ExitStack() as stack:
            images, metadata = [], []
            for row in (a, b):
                path = row.asset.path
                if row.asset.media_type == "RAW" or path.suffix.lower() not in (".jpg", ".jpeg", ".png"):
                    return None
                roots = saved_roots(row.source_fingerprints)
                if not roots:
                    return None
                stack.enter_context(pinned((path, *row.asset.companions), roots, row.source_fingerprints))
                file = stack.enter_context(path.open("rb"))
                image = stack.enter_context(Image.open(file))
                info = _metadata(image, file, False)
                if info is None:
                    return None
                images.append(image)
                metadata.append(info)
            left, right = images
            if left.size != right.size or left.mode != right.mode:
                return None
            for y in range(0, left.height, 128):
                box = (0, y, left.width, min(y+128, left.height))
                with left.crop(box) as x, right.crop(box) as y_band:
                    lhs, rhs = x.tobytes(), y_band.tobytes()
                    total += len(lhs) + len(rhs)
                    if lhs != rhs:
                        return None
            return metadata[0] == metadata[1]
    except (OSError, ValueError, TypeError, SyntaxError, MemoryError, Image.DecompressionBombError):
        return None
    finally:
        timing.perf_count("raster_compare_bytes", total)
        timing.perf_count("raster_compare_us", int((perf_counter() - start) * 1e6))


@lru_cache(maxsize=512)
def _verified_raster(path: Path, expected: str, identity: tuple):
    try:
        with path.open('rb') as file:
            # On Windows pathname stat and fstat can expose different values
            # for ctime. Compare common fields across the two views, then
            # recheck each complete identity against its own initial value.
            handle_identity = _stat_key(os.fstat(file.fileno()))
            if handle_identity[:4] != identity[:4] or file_digest(file, 'sha256').hexdigest() != expected:
                return None
            file.seek(0)
            with Image.open(file) as image:
                metadata = _metadata(image, file, True)
                if metadata is None:
                    return None
                orientation, color = metadata
                # Compare the native channels, including alpha, with no resizing,
                # color conversion or lossy normalization. Equal orientation is
                # checked separately so a rotation can never be hidden by EXIF.
                pixels = sha256()
                for y in range(0, image.height, 128):
                    with image.crop((0, y, image.width, min(image.height, y+128))) as band:
                        pixels.update(band.tobytes())
                raster = Raster(pixels.digest(), image.size, image.mode, orientation, color)
            if (_stat_key(os.fstat(file.fileno())) == handle_identity and _stat_key(_safe_stat(path)) == identity):
                return raster
    except (OSError, ValueError, TypeError, SyntaxError, MemoryError, Image.DecompressionBombError):
        pass
    return None


def _source_raster(record):
    path = record.asset.path
    digest = record.source_fingerprints.get(str(path), {}).get('sha256')
    if (record.asset.media_type == 'RAW' or path.suffix.casefold() not in {'.jpg', '.jpeg', '.png'}
            or not isinstance(digest, str) or len(digest) != 64):
        return None
    try:
        identity = _stat_key(path.stat(follow_symlinks=False))
    except OSError:
        return None
    return _verified_raster(path, digest, identity)


def exact_primary_rasters(a, b):
    # A real pixel match always passes these inexpensive deterministic gates.
    # Restrict full decoding to potential metadata-only copies.
    if a.phash is None or a.phash != b.phash or not a.color_signature or a.color_signature != b.color_signature:
        return None
    from ..sources.verification import fast_key, primary_key
    if fast_key(primary_key(a)) or fast_key(primary_key(b)):
        return _fast_rasters(a, b)
    left = _source_raster(a)
    if left is None:
        return None
    right = _source_raster(b)
    if right is None or left.pixels != right.pixels:
        return None
    return left == right
