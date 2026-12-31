"""Metadata evidence for ordinary photo operations, never for destructive transfers."""
from contextlib import contextmanager, ExitStack
import json
from hashlib import sha256
import os
from pathlib import Path

VERIFY_KEY = "verification/verify_images"
FAST = "fast-v1"
UNSUPPORTED = "Không xác minh được mã tệp hoặc ổ đĩa. Hãy bật Xác thực ảnh rồi phân tích lại."
CHANGED = "Ảnh nguồn hoặc tệp đi kèm đã thay đổi. Hãy phân tích lại."


def enabled(value):
    return not (value is False or type(value) is int and value == 0
                or isinstance(value, str) and value.strip().lower() in ("0", "false"))


def require_same_mode(settings, requested):
    if settings.verify_images != requested:
        raise ValueError("Chế độ Xác thực ảnh đã đổi. Hãy chọn Phân tích để tạo phiên mới. "
                         "Phiên cũ vẫn còn trong lịch sử.")


class MissingSourceEvidence(ValueError):
    """Allow the existing owner-confirmed analysis prompt for absent evidence."""


def require_evidence_mode(records, verify_images):
    """Reject mixed or mismatched saved evidence before reading photo bytes."""
    for row in records:
        saved = row.source_fingerprints
        if not saved:
            raise MissingSourceEvidence("Thiếu dữ liệu xác thực ảnh nguồn. Hãy phân tích mới.")
        roots = saved_roots(saved)
        if bool(roots) == verify_images or roots != tuple(row.asset.fast_roots) or row.asset.preview_roots:
            raise ValueError("Dữ liệu nguồn khác chế độ Xác thực ảnh. Hãy phân tích mới.")


def is_fast(fp):
    return isinstance(fp, dict) and fp.get("kind") == FAST


def fast_key(value):
    return (isinstance(value, str) and value.startswith(FAST + ":")
            and len(value) == len(FAST) + 65
            and all(c in "0123456789abcdef" for c in value[len(FAST)+1:]))


def member_key(fp):
    if not is_fast(fp):
        return (fp or {}).get("sha256")
    key = fp.get("cache_key")
    return key if fast_key(key) else None


def primary_key(row):
    key = member_key(row.source_fingerprints.get(str(row.asset.path)))
    if fast_key(key) and row.asset.companions:
        companions = [member_key(row.source_fingerprints.get(str(p))) for p in row.asset.companions]
        if not all(fast_key(k) for k in companions):
            return None
        return FAST + ":" + sha256("".join([key, *sorted(companions)]).encode()).hexdigest()
    return key


def saved_roots(saved):
    if saved and any(not isinstance(fp, dict) or
                     (("kind" in fp or "cache_key" in fp) and not is_fast(fp))
                     for fp in saved.values()):
        raise OSError(UNSUPPORTED)
    if not saved or not any(is_fast(fp) for fp in saved.values()):
        return ()
    roots = tuple(next(iter(saved.values())).get("roots") or ())
    if len(roots) != 2 or any(not is_fast(fp) or tuple(fp.get("roots") or ()) != roots
                              or "sha256" in fp or not member_key(fp) for fp in saved.values()):
        raise OSError(UNSUPPORTED)
    return roots


def _check_volume(path):
    if os.name != "nt":
        return
    import ctypes
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    volume = ctypes.create_unicode_buffer(32768)
    fs = ctypes.create_unicode_buffer(64)
    if (not kernel.GetVolumePathNameW(str(path), volume, len(volume))
            or kernel.GetDriveTypeW(volume.value) != 3
            or not kernel.GetVolumeInformationW(volume.value, None, 0, None, None,
                                                 None, fs, len(fs))
            or fs.value.upper() not in ("NTFS", "REFS")):
        raise OSError(UNSUPPORTED)


def capture_fast(paths, roots, cancel=None, saved=None):
    from .fingerprints import _identity, _safe_stat, FingerprintCancelled
    result = {}
    for i, path in enumerate(map(Path, paths)):
        if cancel and cancel():
            raise FingerprintCancelled()
        matches = [(role, Path(root)) for role, root in zip(("JPG", "RAW"), roots, strict=True)
                   if root and path.is_relative_to(root)]
        if not matches or not path.is_absolute() or ".." in path.parts:
            raise OSError(UNSUPPORTED)
        role, root = max(matches, key=lambda match: len(match[1].parts))
        _check_volume(root)
        directory = root.stat()
        before = _safe_stat(path)
        if (not all((directory.st_dev, directory.st_ino, before.st_dev, before.st_ino,
                     before.st_mtime_ns)) or str(path.resolve(strict=True)) != str(path)):
            raise OSError(UNSUPPORTED)
        with path.open("rb") as file:
            after = root.stat()
            if not (_identity(before) == _identity(os.fstat(file.fileno()))
                    == _identity(_safe_stat(path))) or (directory.st_dev, directory.st_ino) != (after.st_dev, after.st_ino):
                raise OSError(CHANGED)
        result[str(path)] = dict(kind=FAST, roots=list(roots), role=role,
            root_id=[directory.st_dev, directory.st_ino], path=str(path),
            relative=path.relative_to(root).as_posix(), name=path.name,
            primary=(saved or {}).get(str(path), {}).get("primary", i == 0), size_bytes=before.st_size, mtime_ns=before.st_mtime_ns,
            volume=before.st_dev, file_id=before.st_ino)
        # Digest only the metadata object, never image data.
        fp = result[str(path)]
        meta = json.dumps(fp, sort_keys=True, separators=(",", ":"))
        fp["cache_key"] = FAST + ":" + sha256(meta.encode()).hexdigest()
    return result


@contextmanager
def pinned(paths, roots, saved=None, cancel=None):
    """Keep Windows readers stable even if a decoder reopens by path."""
    with ExitStack() as stack:
        if roots:
            if os.name == "nt":
                from ..workflows.verified_apply import _pin
                for path in paths:
                    stack.callback(_pin(path))
            before = capture_fast(paths, roots, cancel)
            if saved is not None and before != saved:
                raise OSError(CHANGED)
        yield before if roots else None
        if roots and before != capture_fast(paths, roots, cancel):
            raise OSError(CHANGED)


def stream_matches(stream, key):
    if isinstance(key, tuple):
        cache_key, identity = key
        from .fingerprints import _identity
        return fast_key(cache_key) and _identity(os.fstat(stream.fileno())) == identity
    if not fast_key(key):
        from hashlib import file_digest
        return file_digest(stream, "sha256").hexdigest() == key
    # Fast callers pass the saved primary metadata along with the key.
    raise ValueError("Missing fast source metadata")


def stream_key(record):
    fp = record.source_fingerprints.get(str(record.asset.path))
    if is_fast(fp):
        return member_key(fp), (fp["volume"], fp["file_id"], fp["size_bytes"], fp["mtime_ns"])
    return member_key(fp)


def _bucket(row):
    paths = (row.asset.path, *row.asset.companions)
    keys = [(p.suffix.lower(), row.source_fingerprints[str(p)]["size_bytes"]) for p in paths]
    return (keys[0], *sorted(keys[1:]))


def _compare_files(a, b):
    from time import perf_counter
    from ..diagnostics import timing
    start = perf_counter()
    total = 0
    try:
        with a.open("rb") as left, b.open("rb") as right:
            while True:
                x, y = left.read(1 << 20), right.read(1 << 20)
                total += len(x) + len(y)
                if x != y:
                    return -1 if x < y else 1
                if not x:
                    return 0
    finally:
        timing.perf_count("exact_compare_bytes", total)
        timing.perf_count("exact_compare_us", int((perf_counter() - start) * 1e6))


def _ordered_companions(row):
    from functools import cmp_to_key

    def compare(x, y):
        left = (x.suffix.lower(), x.stat().st_size)
        right = (y.suffix.lower(), y.stat().st_size)
        if left == right:
            return _compare_files(x, y)
        return -1 if left < right else 1

    return sorted(row.asset.companions, key=cmp_to_key(compare))


def _compare_family(a, b):
    left, right = _bucket(a), _bucket(b)
    with ExitStack() as stack:
        for row in (a, b):
            saved = row.source_fingerprints
            roots = saved_roots(saved)
            if not roots:
                raise OSError(UNSUPPORTED)
            stack.enter_context(pinned((row.asset.path, *row.asset.companions), roots, saved))
        if a is b:
            return 0, "EXACT"
        if left[0][1] != right[0][1]:
            return (-1 if left < right else 1), "MATCHABLE"
        order = _compare_files(a.asset.path, b.asset.path)
        if order:
            return order, "MATCHABLE"
        if left[1:] != right[1:]:
            return (-1 if left < right else 1), "SOURCE_CONFLICT"
        for x, y in zip(_ordered_companions(a), _ordered_companions(b), strict=True):
            order = _compare_files(x, y)
            if order:
                return order, "SOURCE_CONFLICT"
        return 0, "EXACT" if left == right else "UNVERIFIED"


def compare_fast(a, b):
    """A cache key is never evidence of equality."""
    try:
        return _compare_family(a, b)[1]
    except (OSError, KeyError, ValueError):
        return "UNVERIFIED"


class ExactFamilies:
    """Scene-local representatives, bounded even for fixed-size camera output."""
    def __init__(self):
        self.buckets = {}

    def key(self, row):
        from ..culling.variants import family_digest
        if not is_fast(row.source_fingerprints.get(str(row.asset.path))):
            return family_digest(row)
        try:
            bucket = self.buckets.setdefault(_bucket(row), [])
            # Binary search by actual bytes. Never truncate a same-size bucket.
            low, high = 0, len(bucket)
            while low < high:
                mid = (low + high) // 2
                candidate = bucket[mid]
                order, status = _compare_family(row, candidate)
                if status == "EXACT":
                    return (FAST, candidate.asset.asset_id)
                if order < 0:
                    high = mid
                else:
                    low = mid + 1
            bucket.insert(low, row)
            return (FAST, row.asset.asset_id)
        except (KeyError, ValueError, OSError):
            return None


def preview_record(row, cancel):
    """Ephemeral, view-only evidence when browsing a strong session with hashing off."""
    from dataclasses import replace
    roots = row.asset.preview_roots
    if not roots:
        return row
    paths = (row.asset.path, *row.asset.companions)
    current = capture_fast(paths, roots, cancel)
    saved = row.source_fingerprints
    if (saved.keys() != current.keys() or any(
            not saved[name].get("sha256") or saved[name].get("size_bytes") != fp["size_bytes"]
            or saved[name].get("mtime_ns") != fp["mtime_ns"] for name, fp in current.items())):
        raise OSError(CHANGED)
    return replace(row, asset=replace(row.asset, fast_roots=roots, preview_roots=()),
                   source_fingerprints=current)
