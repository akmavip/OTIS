"""Image reading, deterministic pHash256 and source-oriented quality metrics.

Stage 0: safe read-only processing and diagnostics. Proprietary ML weights
are not used in this standalone distribution.
"""
from __future__ import annotations

from pathlib import Path
from hashlib import sha1
from io import BytesIO
import os
import numpy as np
import cv2
from PIL import Image, ImageOps

from .core import PhotoAsset
from .sources.exif import inspect_jpeg, upright_size


JPG_EXTENSIONS = frozenset({".jpg", ".jpeg"})
OTHER_IMAGE_EXTENSIONS = frozenset({".png", ".webp", ".bmp", ".tif", ".tiff"})
RAW_EXTENSIONS = frozenset({".cr2", ".cr3", ".nef", ".arw", ".dng", ".raf"})
SIDECAR_EXTENSIONS = frozenset({".xmp"})
SUPPORTED = JPG_EXTENSIONS | OTHER_IMAGE_EXTENSIONS | RAW_EXTENSIONS


class UnsupportedRawPreview(ValueError):
    """RAW could not be previewed; this is not grounds for deleting a photo."""


def _scan_files(root: Path, recursive: bool, diagnostics: list[str] | None):
    """Walk without following links and retain typed directory I/O failures."""
    pending = [root]
    while pending:
        folder = pending.pop()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    try:
                        if entry.is_symlink():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            if recursive:
                                pending.append(Path(entry.path))
                        elif entry.is_file(follow_symlinks=False):
                            yield Path(entry.path)
                    except OSError as exc:
                        if diagnostics is not None:
                            diagnostics.append("SOURCE_ENTRY_IO:" + type(exc).__name__)
        except OSError as exc:
            if diagnostics is not None:
                diagnostics.append("SOURCE_SCAN_IO:" + type(exc).__name__)


def scan_folder(folder: Path, mode: str = "JPG_PLUS_RAW", *, recursive: bool = True,
                diagnostics: list[str] | None = None) -> list[PhotoAsset]:
    """Group same-directory JPG/RAW/XMP companions into one logical photo.

    This conservative, root-scoped pairing is a documented reconstruction
    fallback: it never merges equal basenames from different folders and
    never mutates source files. RAW_ONLY selects RAW as primary.
    """
    root = Path(folder).resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(root)
    normalized = str(mode).upper()
    if normalized not in ("JPG_PLUS_RAW", "RAW_ONLY"):
        raise ValueError("SOURCE_MODE_UNSUPPORTED:" + str(mode))
    families: dict[tuple[str, str], list[Path]] = {}
    for path in _scan_files(root, recursive, diagnostics):
        if not path.is_file() or path.is_symlink():
            continue
        if path.suffix.lower() not in SUPPORTED | SIDECAR_EXTENSIONS:
            continue
        if any(parent.is_symlink() for parent in path.parents if parent != root):
            continue
        if not path.resolve(strict=True).is_relative_to(root):
            continue
        relative_parent = path.parent.relative_to(root).as_posix().casefold()
        key = (relative_parent, path.stem.casefold())
        families.setdefault(key, []).append(path)

    result: list[PhotoAsset] = []
    for family in families.values():
        files = sorted(family, key=lambda p: p.name.casefold())
        jpgs = [p for p in files if p.suffix.lower() in JPG_EXTENSIONS]
        raws = [p for p in files if p.suffix.lower() in RAW_EXTENSIONS]
        sidecars = [p for p in files if p.suffix.lower() in SIDECAR_EXTENSIONS]
        others = [p for p in files if p.suffix.lower() in OTHER_IMAGE_EXTENSIONS]
        chosen: list[tuple[Path, tuple[Path, ...]]] = []
        if normalized == "RAW_ONLY":
            if raws:
                chosen.append((raws[0], tuple(jpgs + sidecars + raws[1:])))
        else:
            if jpgs:
                chosen.append((jpgs[0], tuple(raws + sidecars)))
                chosen.extend((p, ()) for p in jpgs[1:])
            elif raws:
                chosen.append((raws[0], tuple(sidecars + raws[1:])))
            chosen.extend((p, ()) for p in others)
        for primary, companions in chosen:
            relative = primary.relative_to(root).as_posix()
            identity = sha1(
                (str(root).casefold() + "|" + relative.casefold()).encode("utf-8")
            ).hexdigest()
            captured_at = primary.stat().st_mtime
            timestamp_confidence = "FALLBACK_MTIME"
            width = height = 0
            if primary.suffix.lower() not in RAW_EXTENSIONS:
                try:
                    header = inspect_jpeg(primary, captured_at)
                    captured_at = header.captured_at_utc.timestamp()
                    timestamp_confidence = header.timestamp_confidence
                    width, height = upright_size(header.width, header.height, header.orientation)
                except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
                    # A damaged/unsupported header is diagnosed by the decoder.
                    # Missing EXIF offset keeps the explicit filesystem fallback.
                    pass
            result.append(
                PhotoAsset(
                    asset_id=identity,
                    path=primary,
                    root=root,
                    relative_path=relative,
                    width=width, height=height, source_dimensions_known=width > 0 and height > 0,
                    captured_at=captured_at, timestamp_confidence=timestamp_confidence,
                    media_type="RAW" if primary.suffix.lower() in RAW_EXTENSIONS
                               else "JPG" if primary.suffix.lower() in JPG_EXTENSIONS
                               else "OTHER",
                    companions=tuple(sorted(companions, key=lambda p: p.name.casefold())),
                )
            )
    return sorted(result, key=lambda asset: asset.relative_path.casefold())


def _reduce_before_orientation(size: tuple[int, int], max_side: int) -> bool:
    """Only move Pillow's existing 2x2 box reduction across a flip/rotation."""
    short, long = sorted(size)
    if max_side <= 0 or long % 2 or short % 2 or not 4 * max_side <= long < 6 * max_side:
        return False
    # thumbnail rounds the short edge up or down to preserve aspect ratio.
    # With reducing_gap=2 both choices must give floor(input / output / 2) == 2.
    lower, remainder = divmod(short * max_side, long)
    upper = lower + bool(remainder)
    return 4 * upper <= short < 6 * lower


def _decode_raw_preview(path: Path, max_side: int = 0) -> Image.Image:
    """Use local rawpy if installed. Prefer embedded JPEG preview when present."""
    try:
        import rawpy
    except ImportError as exc:
        raise UnsupportedRawPreview("RAW_DECODER_NOT_INSTALLED") from exc
    try:
        with rawpy.imread(str(path)) as raw:
            try:
                thumb = raw.extract_thumb()
            except rawpy.LibRawNoThumbnailError:
                thumb = None
            if thumb is not None:
                if thumb.format == rawpy.ThumbFormat.JPEG:
                    with Image.open(BytesIO(thumb.data)) as embedded:
                        if embedded.mode == "RGB" and _reduce_before_orientation(embedded.size, max_side):
                            # Complete 2x2 blocks have the same integer sum in any EXIF
                            # orientation. Leave the final upright Lanczos pass unchanged.
                            reduced = embedded.reduce(2)
                            # Release the full RGB buffer before allocating a rotated frame.
                            embedded.close()
                            ImageOps.exif_transpose(reduced, in_place=True)
                            return reduced
                        if embedded.mode == "RGB" and embedded.format == "JPEG":
                            # This decoder owns the single frame. Load before leaving the
                            # stream context and avoid copying an already upright image.
                            ImageOps.exif_transpose(embedded, in_place=True)
                            return embedded
                        image = ImageOps.exif_transpose(embedded)
                        return image if image.mode == "RGB" else image.convert("RGB")
                if thumb.format == rawpy.ThumbFormat.BITMAP:
                    return Image.fromarray(thumb.data).convert("RGB")
            return Image.fromarray(
                raw.postprocess(use_camera_wb=True, no_auto_bright=True,
                                output_bps=8, output_color=rawpy.ColorSpace.sRGB)
            ).convert("RGB")
    except Exception as exc:
        raise UnsupportedRawPreview(f"RAW_PREVIEW_UNAVAILABLE:{type(exc).__name__}") from exc


def raw_crop_box(sizes, shape):
    """Crop box (top, left, bottom, right) in decoded sensor coordinates.

    LibRaw postprocess() returns the full sensor frame and does not apply
    the crop margins in raw.sizes, so the usable image area must be cut
    here. ``shape`` is the decoded array shape (full or half resolution);
    margins scale with it. Missing/invalid crop metadata returns the
    whole frame. Pure function: no I/O.
    """
    height, width = int(shape[0]), int(shape[1])
    sensor_w = int(getattr(sizes, "width", 0) or 0)
    sensor_h = int(getattr(sizes, "height", 0) or 0)
    left = int(getattr(sizes, "crop_left_margin", 0) or 0)
    top = int(getattr(sizes, "crop_top_margin", 0) or 0)
    crop_w = int(getattr(sizes, "crop_width", 0) or 0)
    crop_h = int(getattr(sizes, "crop_height", 0) or 0)
    if (sensor_w <= 0 or sensor_h <= 0 or crop_w <= 0 or crop_h <= 0
            or left < 0 or top < 0 or left + crop_w > sensor_w
            or top + crop_h > sensor_h):
        return (0, 0, height, width)
    scale_x = width / sensor_w
    scale_y = height / sensor_h
    box = (round(top * scale_y), round(left * scale_x),
           round((top + crop_h) * scale_y), round((left + crop_w) * scale_x))
    if box[2] <= box[0] or box[3] <= box[1]:
        return (0, 0, height, width)
    return box


def decode_raw_sensor(path: Path, *, half: bool = False) -> np.ndarray | None:
    """Upright sensor RGB cut to the real image area (v11.20 T1).

    Same colour flags as the legacy detail/hand fallback. ``half=True``
    decodes at half resolution for analysis (owner decision 2026-12-25,
    speed first); zoom/preview keeps the full frame. Orientation is
    applied after cropping so crop margins stay in sensor coordinates.
    """
    import rawpy
    with rawpy.imread(str(path)) as raw:
        sizes = raw.sizes
        if sizes.width * sizes.height > 80_000_000:
            return None
        image = raw.postprocess(use_camera_wb=True, no_auto_bright=True,
                                output_bps=8, output_color=rawpy.ColorSpace.sRGB,
                                half_size=half, user_flip=0)
        top, left, bottom, right = raw_crop_box(sizes, image.shape)
        image = image[top:bottom, left:right]
        flip = int(getattr(sizes, "flip", 0) or 0)
        if flip == 3:
            image = np.rot90(image, 2)
        elif flip == 5:
            image = np.rot90(image, 1)
        elif flip == 6:
            image = np.rot90(image, -1)
        return np.ascontiguousarray(image)


def load_raw_sensor_rgb(path: Path) -> np.ndarray | None:
    """Full-resolution cropped sensor RGB (zoom/preview, legacy callers)."""
    return decode_raw_sensor(path, half=False)


def load_rgb(path: Path, max_side: int = 1600) -> np.ndarray:
    """Return EXIF-upright contiguous RGB uint8; never writes source."""
    source = Path(path)
    is_raw = source.suffix.lower() in RAW_EXTENSIONS
    from .diagnostics import timing as _timing
    _timing.perf_count("decode_calls", kind="raw_preview" if is_raw else "raster",
                       frame="full" if max_side == 0 else "preview")
    with (_decode_raw_preview(source, max_side) if is_raw else Image.open(source)) as image:
        if not is_raw:
            # Decode before resizing, preserving the original upright Lanczos input.
            ImageOps.exif_transpose(image, in_place=True)
        rgb = image if image.mode == "RGB" else image.convert("RGB")
        if max_side > 0 and max(rgb.size) > max_side:
            rgb.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
        return np.ascontiguousarray(np.asarray(rgb, dtype=np.uint8))


def grayscale_900(rgb: np.ndarray) -> np.ndarray:
    arr = np.asarray(rgb)
    if arr.ndim == 3 and arr.shape[2] == 3:
        gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    elif arr.ndim == 2:
        gray = arr
    else:
        raise ValueError(f"Expected RGB HxWx3 or gray HxW, got {arr.shape}")
    height, width = gray.shape
    longest = max(height, width)
    if longest > 900:
        factor = 900.0 / longest
        gray = cv2.resize(
            gray,
            (max(1, round(width * factor)), max(1, round(height * factor))),
            interpolation=cv2.INTER_AREA,
        )
    return gray


def compute_phash256(rgb: np.ndarray, gray: np.ndarray | None = None) -> bytes:
    """Source-derived 64x64 DCT/16x16 pHash, 256 bits, little bitorder.

    ``gray`` may carry a precomputed grayscale_900(rgb) (PR-04 shared
    preprocessing); it must be exactly that array, never a different
    resize/interpolation.
    """
    if gray is None:
        gray = grayscale_900(rgb)
    small = cv2.resize(gray, (64, 64), interpolation=cv2.INTER_AREA).astype(np.float32)
    components = cv2.dct(small)[:16, :16].reshape(-1)
    median = float(np.median(components[1:]))
    bits = np.asarray(components > median, dtype=np.uint8)
    result = np.packbits(bits, bitorder="little").tobytes()
    assert len(result) == 32
    return result


def hamming_distance256(a: bytes, b: bytes) -> int:
    if len(a) != 32 or len(b) != 32:
        raise ValueError("PHASH256_LENGTH_MISMATCH")
    return sum((x ^ y).bit_count() for x, y in zip(a, b))


def global_sharpness(rgb: np.ndarray, gray: np.ndarray | None = None) -> float:
    if gray is None:
        gray = grayscale_900(rgb)
    if gray.size == 0:
        raise ValueError("EMPTY_IMAGE")
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def normalized_face_blur(net_o: float | None, sd16: float | None, face_width: int) -> float | None:
    """Source-derived chuan_mo_tu_so, applies only to reasonably sized detected faces."""
    if net_o is None or sd16 is None or face_width < 55:
        return None
    return float(net_o) / max(float(sd16) ** 2, 1e-9) * (float(face_width) / 100.0) ** 1.5


def blur_threshold(sensitivity: int) -> float | None:
    if sensitivity <= 0:
        return None
    anchors = ((33, 0.045), (67, 0.0516), (100, 0.059))
    if sensitivity <= 33:
        return anchors[0][1]
    for (lo, a), (hi, b) in zip(anchors, anchors[1:]):
        if sensitivity <= hi:
            return a + (b - a) * (sensitivity - lo) / (hi - lo)
    return anchors[-1][1]
