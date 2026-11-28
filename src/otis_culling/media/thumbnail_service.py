"""EXIF and ICC-aware thumbnail generation; explicit failure diagnostics."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from time import perf_counter

from PIL import Image, ImageCms, ImageOps

from .thumbnail_cache import CacheKey, ThumbnailCache


@dataclass(frozen=True)
class ThumbnailResult:
    key: CacheKey | None
    png: bytes | None
    cache_hit: bool
    diagnostic: str | None = None


class ThumbnailService:
    SIZES = (256, 512, 1600)

    def __init__(self, cache: ThumbnailCache | None = None):
        self.cache = cache or ThumbnailCache()

    def get(self, asset, size: int = 256, decoder_version: str = "cm04-v1",
            cancel=None) -> ThumbnailResult:
        if size not in self.SIZES:
            return ThumbnailResult(None, None, False, "INVALID_THUMBNAIL_SIZE")
        if cancel is not None and cancel.is_cancelled():
            return ThumbnailResult(None, None, False, "CANCELLED")
        source = Path(getattr(asset, "source_path", getattr(asset, "path", "")))
        try:
            stat = source.stat()
            with Image.open(source) as image:
                orientation = int(image.getexif().get(274, 1))
                icc = image.info.get("icc_profile") or b""
                icc_hash = sha256(icc).hexdigest() if icc else ""
                scaled_decode = image.format in ("JPEG", "MPO") and max(image.size) > size
                # MPO's primary JPEG frame now uses draft decoding too. A
                # version change keeps its old full-decode previews distinct.
                decode_version = ("preview-decode-v3" if scaled_decode and image.format == "MPO"
                                  else "preview-decode-v2")
                key = CacheKey(
                    asset_id=str(asset.asset_id),
                    source_path=str(source.resolve()),
                    size_bytes=stat.st_size,
                    mtime_ns=stat.st_mtime_ns,
                    size=size,
                    exif_orientation=orientation,
                    icc_hash=icc_hash,
                    decoder_version=f"{decoder_version}:{decode_version}",
                )
                cached = self.cache.get(key)
                if cached is not None:
                    return ThumbnailResult(key, cached, True)
                if cancel is not None and cancel.is_cancelled():
                    return ThumbnailResult(key, None, False, "CANCELLED")
                # Scale at the JPEG decoder, not after allocating the entire
                # original. This path is display-only; scoring and source ROI
                # refinement still use their original pixel contract.
                started = perf_counter()
                if scaled_decode:
                    scale = size / max(image.size)
                    image.draft(image.mode, tuple(max(1, round(v * scale)) for v in image.size))
                decoded_pixels = image.width * image.height
                image = ImageOps.exif_transpose(image)
                if cancel is not None and cancel.is_cancelled():
                    return ThumbnailResult(key, None, False, "CANCELLED")
                if icc:
                    try:
                        origin = ImageCms.ImageCmsProfile(BytesIO(icc))
                        target = ImageCms.createProfile("sRGB")
                        image = ImageCms.profileToProfile(image, origin, target, outputMode="RGB")
                    except (OSError, ValueError):
                        image = image.convert("RGB")
                else:
                    image = image.convert("RGB")
                image.thumbnail((size, size), Image.Resampling.LANCZOS)
                output = BytesIO()
                if size == 1600:
                    # Keep detail pixels lossless while shortening cold opens.
                    image.save(output, format="PNG", compress_level=3)
                else:
                    image.save(output, format="PNG")
                blob = output.getvalue()
                from ..diagnostics import timing
                timing.mark("THUMBNAIL_DECODE", elapsed_ms=(perf_counter()-started)*1000,
                            decoded_pixels=decoded_pixels, output_bytes=len(blob))
            if cancel is not None and cancel.is_cancelled():
                return ThumbnailResult(key, None, False, "CANCELLED")
            # A source replaced mid-decode must not populate a stale cache.
            after = source.stat()
            if (after.st_size, after.st_mtime_ns) != (stat.st_size, stat.st_mtime_ns):
                return ThumbnailResult(key, None, False, "SOURCE_CHANGED_DURING_DECODE")
            if not self.cache.put(key, blob, cancel=cancel):
                return ThumbnailResult(key, None, False, 'CANCELLED')
            return ThumbnailResult(key, blob, False)
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
            return ThumbnailResult(None, None, False,
                                   "THUMBNAIL_UNAVAILABLE:" + type(exc).__name__)
