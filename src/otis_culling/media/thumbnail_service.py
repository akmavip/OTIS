"""EXIF and ICC-aware thumbnail generation; explicit failure diagnostics."""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path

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
                key = CacheKey(
                    asset_id=str(asset.asset_id),
                    source_path=str(source.resolve()),
                    size_bytes=stat.st_size,
                    mtime_ns=stat.st_mtime_ns,
                    size=size,
                    exif_orientation=orientation,
                    icc_hash=icc_hash,
                    decoder_version=decoder_version,
                )
                cached = self.cache.get(key)
                if cached is not None:
                    return ThumbnailResult(key, cached, True)
                if cancel is not None and cancel.is_cancelled():
                    return ThumbnailResult(key, None, False, "CANCELLED")
                image = ImageOps.exif_transpose(image)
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
                image.save(output, format="PNG")
                blob = output.getvalue()
            # A source replaced mid-decode must not populate a stale cache.
            after = source.stat()
            if (after.st_size, after.st_mtime_ns) != (stat.st_size, stat.st_mtime_ns):
                return ThumbnailResult(key, None, False, "SOURCE_CHANGED_DURING_DECODE")
            self.cache.put(key, blob)
            return ThumbnailResult(key, blob, False)
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
            return ThumbnailResult(None, None, False,
                                   "THUMBNAIL_UNAVAILABLE:" + type(exc).__name__)
