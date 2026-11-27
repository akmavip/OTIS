"""Versioned, source-independent, bounded thumbnail cache (CM04)."""
from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile
from threading import RLock

_DISK_LOCK = RLock()

from PIL import Image
from io import BytesIO


@dataclass(frozen=True)
class CacheKey:
    asset_id: str
    source_path: str
    size_bytes: int
    mtime_ns: int
    size: int
    exif_orientation: int = 1
    icc_hash: str = ""
    decoder_version: str = "cm04-v1"

    @property
    def digest(self) -> str:
        data = json.dumps(vars(self), ensure_ascii=False, sort_keys=True)
        return sha256(data.encode("utf-8")).hexdigest()


class ThumbnailCache:
    """LRU memory and disk cache; never places files inside photo source roots."""

    def __init__(self, root: Path | None = None, *,
                 max_memory_bytes: int = 32 * 1024 * 1024,
                 max_disk_bytes: int = 512 * 1024 * 1024):
        if root is None:
            root = Path(os.getenv("LOCALAPPDATA", tempfile.gettempdir())) / "OTIS_CULLING" / "thumbnails"
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.max_memory_bytes = max(0, int(max_memory_bytes))
        self.max_disk_bytes = max(0, int(max_disk_bytes))
        self._ram_lock = RLock()
        self._ram: OrderedDict[str, bytes] = OrderedDict()
        self.memory_bytes = 0

    def file_for(self, key: CacheKey) -> Path:
        return self.root / (key.digest + ".png")

    @staticmethod
    def _valid(data: bytes) -> bool:
        try:
            with Image.open(BytesIO(data)) as image:
                if image.format != "PNG":
                    return False
                image.verify()
            return True
        except (OSError, ValueError, SyntaxError):
            return False

    def clear_memory(self):
        with self._ram_lock:
            self._ram.clear()
            self.memory_bytes = 0

    def _remember(self, token: str, data: bytes):
        old = self._ram.pop(token, None)
        if old is not None:
            self.memory_bytes -= len(old)
        if len(data) > self.max_memory_bytes:
            return
        self._ram[token] = data
        self.memory_bytes += len(data)
        while self.memory_bytes > self.max_memory_bytes and self._ram:
            _, evicted = self._ram.popitem(last=False)
            self.memory_bytes -= len(evicted)

    def get(self, key: CacheKey) -> bytes | None:
        token = key.digest
        with self._ram_lock:
            cached = self._ram.get(token)
            if cached is not None:
                self._ram.move_to_end(token)
                return cached
        path = self.file_for(key)
        with _DISK_LOCK:
            try:
                if path.stat().st_size > self.max_disk_bytes:
                    return None
                data = path.read_bytes()
            except OSError:
                return None
            if not self._valid(data):
                path.unlink(missing_ok=True)
                return None
        with self._ram_lock:
            self._remember(token, data)
        return data

    def put(self, key: CacheKey, data: bytes, *, cancel=None):
        if not self._valid(data):
            raise ValueError("INVALID_THUMBNAIL")
        if cancel is not None and cancel.is_cancelled():
            return False
        if self.max_disk_bytes and len(data) <= self.max_disk_bytes:
            path = self.file_for(key)
            fd, temp_name = tempfile.mkstemp(prefix=".thumb-", suffix=".tmp", dir=self.root)
            try:
                with os.fdopen(fd, "wb") as output:
                    output.write(data)
                    output.flush()
                    os.fsync(output.fileno())
                with _DISK_LOCK:
                    if cancel is not None and cancel.is_cancelled():
                        return False
                    os.replace(temp_name, path)
                    self._trim_disk()
            finally:
                if os.path.exists(temp_name):
                    os.unlink(temp_name)
        with self._ram_lock:
            if cancel is not None and cancel.is_cancelled():
                return False
            self._remember(key.digest, data)
        return True

    def _trim_disk(self):
        files = sorted(self.root.glob("*.png"), key=lambda p: p.stat().st_mtime_ns)
        used = sum(p.stat().st_size for p in files)
        for path in files:
            if used <= self.max_disk_bytes:
                break
            try:
                length = path.stat().st_size
                path.unlink()
                used -= length
            except OSError:
                pass
