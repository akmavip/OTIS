"""Physical reservations shared by queue admission and foreground write guards."""
from dataclasses import dataclass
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
