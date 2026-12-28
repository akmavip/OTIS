"""Physical reservations shared by queue admission and foreground write guards."""
from contextlib import contextmanager
from dataclasses import dataclass
from threading import Lock
import os
from pathlib import Path, PureWindowsPath
import stat


@dataclass(frozen=True)
class Folder:
    path: str
    # From this directory to the volume root. A textual alias may have a
    # different prefix but still pass through the same physical directory.
    lineage: tuple[tuple[int, int], ...]

    @classmethod
    def inspect(cls, path):
        path = Path(path)
        if not path.is_absolute() or ".." in path.parts:
            raise ValueError("QUEUE_UNSAFE_ROOT")
        if os.name == "nt":
            import ctypes
            # Mapped/remote drives have no reliable local alias proof.
            if path.drive.startswith("\\\\") or ctypes.windll.kernel32.GetDriveTypeW(path.anchor) not in (2, 3):
                raise ValueError("QUEUE_UNVERIFIED_VOLUME")
        identity = []
        for part in (path, *path.parents):
            info = part.lstat()
            if (not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400
                    or not info.st_dev or not info.st_ino):
                raise ValueError("QUEUE_UNSAFE_ROOT")
            identity.append((info.st_dev, info.st_ino))
        final = path.resolve(strict=True)
        info = final.stat()
        if identity[0] != (info.st_dev, info.st_ino):
            raise ValueError("QUEUE_ROOT_CHANGED")
        return cls(str(final), tuple(identity))

    def check(self):
        if Folder.inspect(self.path) != self:
            raise ValueError("QUEUE_ROOT_CHANGED")

    def overlaps(self, other):
        a, b = PureWindowsPath(self.path), PureWindowsPath(other.path)
        return (a.is_relative_to(b) or b.is_relative_to(a)
                or self.lineage[0] in other.lineage or other.lineage[0] in self.lineage)


def require_free(requested, reserved):
    for folder in requested:
        if any(folder.overlaps(held) for held in reserved):
            raise ValueError("QUEUE_FOLDER_RESERVED")


@dataclass(frozen=True)
class WriteScope:
    """Capture at command time. Recheck with current reservations inside the write.

    Roots belong to the actual operation (including both roles of the open
    run), never the unrelated picker selection. Targets are directories,
    including relink roots, COPY/recovery and export parents.
    """
    roots: tuple
    targets: tuple
    run_id: str | None
    revisions: tuple

    @classmethod
    def capture(cls, roots, reserved, *, targets=(), run_id=None, revisions=None):
        source = tuple(Folder.inspect(p) if p is not None else None for p in roots)
        dest = tuple(Folder.inspect(p) for p in targets)
        if not any(source) and not dest:
            raise ValueError("QUEUE_EMPTY_SCOPE")
        require_free((*filter(None, source), *dest), reserved)
        return cls(source, dest, run_id, tuple(sorted((revisions or {}).items())))

    def check(self, roots, reserved, *, targets=(), run_id=None, revisions=None):
        if self != self.capture(roots, reserved, targets=targets, run_id=run_id, revisions=revisions):
            raise ValueError("QUEUE_STALE_SCOPE")


# Admission reads this registry under BEGIN IMMEDIATE. A long file operation
# registers under the same writer, then releases SQLite *before* doing any I/O.
_actions = {}
_lock = Lock()


def foreground_folders():
    with _lock:
        return tuple(folder for group in _actions.values() for folder in group)


def _directory(path):
    # An old relink root or a proposed COPY subdirectory can be absent.
    # Retain its projected name and physical ancestry, not its siblings.
    path = Path(path)
    missing = []
    parent = path
    while True:
        try:
            folder = Folder.inspect(parent)
            break
        except FileNotFoundError:
            if parent == parent.parent:
                raise
            missing.append(parent.name)
            parent = parent.parent
    if not missing:
        return folder
    return Folder(str(Path(folder.path).joinpath(*reversed(missing))), ((0, 0), *folder.lineage))


def guard_catalog(db, roots=(), *, run_id=None, targets=(), reserve=False):
    from .folder_queue import Snapshot

    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='folder_jobs_v1'").fetchone():
        return ()
    roots = tuple(roots)
    if run_id:
        row = db.execute("SELECT source_root,raw_root FROM session_catalog WHERE run_id=?", (run_id,)).fetchone()
        if not row or (roots and tuple(Path(p) if p else None for p in row) != roots):
            raise ValueError("Nguồn phiên đã thay đổi. Hãy mở lại lịch sử.")
        roots = tuple(row)
    held = tuple(Snapshot(*row).folder() for row in db.execute(
        "SELECT snapshot,checksum FROM folder_jobs_v1 WHERE finished IS NULL"))
    if not held and not reserve:
        return ()
    requested = tuple(_directory(p) for p in (*roots, *targets) if p is not None)
    if any(a.overlaps(b) for a in requested for b in held):
        raise ValueError("Thư mục đang được giữ trong hàng đợi. Chỉ có thể xem.")
    return requested


@contextmanager
def reserve_action(db, roots=(), *, run_id=None, targets=()):
    from ..storage.transactions import atomic_write
    key = object()
    try:
        with atomic_write(db):
            folders = guard_catalog(db, roots, run_id=run_id, targets=targets, reserve=True)
            with _lock:
                _actions[key] = folders
        yield
    finally:
        with _lock:
            _actions.pop(key, None)


def guard_window(window, *, targets=()):
    guard_catalog(window.session_catalog.connection, (window.source_folder, window.raw_folder),
                  run_id=window._active_catalog_run_id, targets=targets)


@contextmanager
def review_write(window):
    from ..storage.transactions import atomic_write
    with atomic_write(window.session_catalog.connection):
        guard_window(window)
        yield
