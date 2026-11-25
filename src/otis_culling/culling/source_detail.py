"""Verify localized differences before collapsing non-portrait frames."""
from contextlib import ExitStack
from functools import lru_cache
from hashlib import file_digest
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps


def check_source_detail(first, second):
    keys = []
    for record in (first, second):
        path = record.asset.path
        expected = record.source_fingerprints.get(str(path), {}).get('sha256')
        if record.asset.media_type == 'RAW' or not expected:
            return None
        try:
            stat = path.stat()
        except OSError:
            return None
        keys.append((path, expected, stat.st_size, stat.st_mtime_ns))
    return _check(*sorted(keys))


@lru_cache(maxsize=256)
def _check(left: tuple, right: tuple):
    try:
        with ExitStack() as stack:
            images = []
            for path, digest, _, _ in (left, right):
                fh = stack.enter_context(Path(path).open('rb'))
                if file_digest(fh, 'sha256').hexdigest() != digest:
                    return None
                fh.seek(0)
                image = stack.enter_context(Image.open(fh))
                if image.width * image.height > 40_000_000:
                    return None
                upright = stack.enter_context(ImageOps.exif_transpose(image))
                images.append(upright)
            a,b = images
            if a.size != b.size:
                return False
            for y in range(0, a.height, 96):
                box = (0, y, a.width, min(a.height, y + 96))
                rows = [np.asarray(img.crop(box).convert('RGB'), dtype=np.int16) for img in images]
                diff = np.abs(rows[0] - rows[1]).max(axis=2)
                # A localized mark or altered text can occupy very few pixels.
                if np.count_nonzero(diff >= 30) >= 3 or np.max(diff) >= 64:
                    return False
            return True
    except (OSError, ValueError, MemoryError, Image.DecompressionBombError):
        return None
