"""One short-lived source proof per fast preview. No Qt or DB access in hash threads."""
from ..sources.verification import member_key, saved_roots
from concurrent.futures import ThreadPoolExecutor
import os
from threading import Event, Lock, Thread, Timer
from time import perf_counter

from ..sources.fingerprints import (
    FingerprintCancelled, _identity, _safe_stat, capture_source_fingerprints,
)


def _pin(path):
    # CPython's normal file handles permit writing. Use native handles here
    # (not CRT descriptors, which have a much lower per-process limit).
    import ctypes
    from ctypes import wintypes
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    open_file = kernel.CreateFileW
    open_file.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                          ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    open_file.restype = wintypes.HANDLE
    close_file = kernel.CloseHandle
    close_file.argtypes = [wintypes.HANDLE]
    # GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING. No writes or renames
    # between the first hashed byte and the end of the database transaction.
    handle = open_file(str(path), 0x80000000, 1, None, 3, 0, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    return lambda: close_file(handle)


def _family(row):
    return (row.asset.path, *row.asset.companions)


class SourceProof:
    def __init__(self, rows, pin=_pin, lifetime=30):
        self.files = {}
        self.changed = False
        for row in rows:
            if row.asset.preview_roots or bool(row.asset.fast_roots) != bool(saved_roots(row.source_fingerprints)):
                raise ValueError("incompatible source proof")
            if set(map(str, _family(row))) != set(row.source_fingerprints):
                raise ValueError("missing source")
            for path in _family(row):
                fp = row.source_fingerprints[str(path)]
                if not member_key(fp) or self.files.setdefault(path, dict(fp)) != fp:
                    raise ValueError("ambiguous source")
        if not self.files or len(self.files) > 8192:
            raise ValueError("source count")
        self.pin = pin
        self.lifetime = lifetime
        self.workers = min(4, max(1, (os.cpu_count() or 2) // 2), len(self.files))
        self.guard = Lock()
        self.done = Event()
        self.stop = Event()
        self.handles = {}
        self.claimed = False
        self.timer = None
        self.elapsed = 0
        self.state = "pending"

    def start(self):
        Thread(target=self._run, name="otis-source-proof", daemon=True).start()

    def _verify(self, path):
        if self.stop.is_set():
            raise FingerprintCancelled()
        before = _identity(_safe_stat(path))
        release = self.pin(path)
        try:
            actual = capture_source_fingerprints([path], should_cancel=self.stop.is_set,
                                                 saved={str(path): self.files[path]})
            if actual[str(path)] != self.files[path] or before != _identity(_safe_stat(path)):
                self.changed = True
                raise ValueError("source changed")
            with self.guard:
                if self.stop.is_set():
                    raise FingerprintCancelled()
                self.handles[path] = (before, release)
                release = None
        finally:
            if release:
                release()

    def _run(self):
        start = perf_counter()
        try:
            with ThreadPoolExecutor(max_workers=self.workers, thread_name_prefix="otis-verify") as pool:
                try:
                    for _ in pool.map(self._verify, self.files):
                        pass
                finally:
                    if len(self.handles) != len(self.files):
                        self.stop.set()
            with self.guard:
                if not self.stop.is_set():
                    self.state = "ready"
                    if not self.claimed:
                        self.timer = Timer(self.lifetime, self.close, kwargs={"expired": True})
                        self.timer.daemon = True
                        self.timer.start()
        except Exception:
            # Contended files, cancellation or I/O failures never authorize a save.
            self.close()
        finally:
            self.elapsed = round((perf_counter() - start) * 1000, 2)
            self.done.set()

    def close(self, expired=False):
        with self.guard:
            if expired and self.claimed:
                return
            self.stop.set()
            if self.timer:
                self.timer.cancel()
            self.state = "expired" if expired else "closed"
            held, self.handles = self.handles, {}
        for _, release in held.values():
            release()

    def claim(self, cancel, metrics):
        start = perf_counter()
        with self.guard:
            self.claimed = True
            metrics["background_ready"] = self.state == "ready"
            if self.timer:
                self.timer.cancel()
        while not self.done.wait(.05):
            if cancel():
                self.close()
                raise FingerprintCancelled()
        strong = sum("sha256" in fp for fp in self.files.values())
        if not strong:
            metrics.update(metadata_files=len(self.files), metadata_ms=self.elapsed)
        metrics.update(hash_workers=self.workers if strong else 0, hash_files=strong,
                       background_hash_ms=self.elapsed if strong else 0,
                       hash_wait_ms=round((perf_counter() - start) * 1000, 2))
        if self.changed:
            raise ValueError("Nội dung ảnh nguồn đã thay đổi. Chưa lưu kết quả.")
        return self.state == "ready" and len(self.handles) == len(self.files)

    def covers(self, row):
        paths = _family(row)
        return (self.state == "ready" and len(paths) == len(row.source_fingerprints)
                and all(path in self.handles and self.files[path] == row.source_fingerprints.get(str(path))
                        and self.handles[path][0] == _identity(_safe_stat(path)) for path in paths))


def unchanged_measurements(inputs, results):
    # Only ignore values that are cleared/rebuilt before cap selection.
    # Preserve manual overrides, merge protections and measured scene inputs.
    generated = {"policy_result", "burst_v3", "delivery_v9", "delivery_summary_v9",
                 "delivery_roster_v9", "keep_budget_v6", "keep_budget_summary_v6"}

    def comparable(r):
        q = {k: v for k, v in r.quality_evidence.items() if k not in generated}
        return dict(vars(r), thumbnail_png=None, quality_evidence=q,
                    decision=dict(vars(r.decision), revision=0))

    try:
        return len(inputs) == len(results) and all(
            comparable(a) == comparable(b) for a, b in zip(inputs, results))
    except (TypeError, ValueError):
        return False


def start_proof(cache, settings, rows):
    from ..culling.quantity_preview import config_key
    if (os.name != "nt" or cache is None or not cache.binding or not cache.evidence_stamp
            or not cache.validated_contexts or config_key(settings) not in cache.quantity.recent):
        return None
    try:
        proof = SourceProof(rows)
        proof.start()
        return proof
    except (OSError, ValueError, RuntimeError):
        return None
