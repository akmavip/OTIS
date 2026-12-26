"""Local, disposable OTIS data only. Protect learned data and in-progress checkpoints."""
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import shutil
import sqlite3
import time
from uuid import uuid4

MIB = 1024 ** 2
CACHE_LIMIT = 1024 * MIB
LOG_LIMIT = 100 * MIB
THUMB_LIMIT = 512 * MIB
LOG = re.compile(r"v9-(?:refilter-)?[a-f0-9]{32}(?:\.face)?(?:\.jsonl|-[a-f0-9]{8}\.log)")
CACHE = re.compile(r"analysis-(?:checkpoints|fresh-[0-9a-f]{32})\.db")
THUMB = re.compile(r"[a-f0-9]{64}\.png")
# Fixed allowlist. Session decisions, learning, settings and resume data are never targets.
DERIVED = (("raw_observations_v1", "last_access"), ("group_vectors", "rowid"),
           ("face_identity_v9_v1", "last_access"), ("v10_preview_v1", "written"))


def expired_run(created, now):
    try:
        stamp = datetime.fromisoformat(created)
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        return stamp < now - timedelta(days=30)
    except (ValueError, TypeError):
        return False


def _safe(path):
    return not path.is_symlink() and not path.is_junction()


def _files(folder, pattern):
    if folder.is_dir() and _safe(folder):
        for path in folder.iterdir():
            if pattern.fullmatch(path.name) and _safe(path) and path.is_file():
                stat = path.stat()
                if stat.st_nlink == 1:
                    yield stat.st_mtime, path, stat.st_size


def _inventory(root):
    thumbs = root / "thumbnails"
    images = list(_files(thumbs, THUMB))
    if _safe(thumbs):
        images.extend(_files(thumbs / "v11.2", THUMB))
    return images, list(_files(root / "diagnostics", LOG)), list(_files(root, CACHE))


def _size(files):
    return sum(size for _, _, size in files)


def _db_size(path):
    return sum(p.stat().st_size for p in (path, Path(str(path) + "-wal"))
               if _safe(p) and p.is_file())


def usage(root):
    if not _safe(root) or not root.is_dir():
        raise OSError("Unsafe data directory")
    images, logs, databases = _inventory(root)
    return {"Ảnh thu nhỏ": _size(images), "Cache phân tích": sum(_db_size(p) for _, p, _ in databases),
            "Nhật ký": _size(logs), "Lịch sử và dữ liệu đã lưu": _db_size(root / "sessions-v3.db")}


def _trim_files(files, limit, cutoff=0):
    remaining = _size(files)
    skipped = 0
    for stamp, path, size in sorted(files):
        if stamp >= cutoff and remaining <= limit:
            break
        try:
            if _safe(path) and path.stat().st_mtime == stamp:
                path.unlink()
                remaining -= size
            else:
                skipped += 1
        except OSError:
            skipped += 1
    return skipped


def _trim_db(path, target, manual):
    # Do not create a missing database or wait for another OTIS instance.
    if any(not _safe(Path(str(path) + suffix)) for suffix in ("", "-wal", "-shm", "-journal")):
        raise OSError("Unsafe cache path")
    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0)) as db:
        def pragma(name):
            return db.execute("PRAGMA " + name).fetchone()[0]

        page = pragma("page_size")
        def live():
            return (pragma("page_count") - pragma("freelist_count")) * page

        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not any(name in tables for name, _ in DERIVED):
            return
        if not manual and live() <= target and pragma("freelist_count") * page < 64 * MIB and _db_size(path) <= target:
            return
        with db:
            db.execute("BEGIN IMMEDIATE")
            for name, order in DERIVED:
                if name not in tables:
                    continue
                if manual:
                    db.execute(f"DELETE FROM {name}")
                else:
                    while live() > target:
                        result = db.execute(f"DELETE FROM {name} WHERE rowid IN "
                                            f"(SELECT rowid FROM {name} ORDER BY {order} LIMIT 128)")
                        if not result.rowcount:
                            break
        free = pragma("freelist_count") * page
        if free and (manual or free >= 64 * MIB or _db_size(path) > target):
            if shutil.disk_usage(path.parent).free < 2 * live() + 64 * MIB:
                raise OSError("Insufficient room to compact cache")
            db.execute("VACUUM")
        if pragma("journal_mode") == "wal":
            db.execute("PRAGMA wal_checkpoint(TRUNCATE)")


def _expire_history(db, now):
    """Remove expired runs atomically, reparenting learned evidence before CASCADE."""
    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if not {"session_catalog", "run_photo_snapshots"} <= tables:
        return
    evidence = ("local_preference_votes", "studio_members", "studio_reviews", "studio_pairs",
                "studio_genres", "studio_eye_corrections", "studio_ignored_events")
    allowed = {*evidence, "run_photo_snapshots", "merge_history_v3", "ui_review_merge"}
    db.execute("PRAGMA foreign_keys=ON")
    with db:
        db.execute("BEGIN IMMEDIATE")
        expired = [rid for rid, stamp in db.execute(
            "SELECT run_id,created_at_utc FROM session_catalog WHERE source_mode!='LEARNING_ONLY'")
            if expired_run(stamp, now)]
        if not expired:
            return
        # A newer schema may introduce additional learned data. Fail closed.
        for name, in db.execute("""SELECT m.name FROM sqlite_master m, pragma_foreign_key_list(m.name) f
                                  WHERE m.type='table' AND f."table"='session_catalog'"""):
            if name not in allowed:
                raise sqlite3.IntegrityError("Unknown session dependency")
        for rid in expired:
            linked = [name for name in evidence if name in tables and db.execute(
                f"SELECT 1 FROM {name} WHERE run_id=? LIMIT 1", (rid,)).fetchone()]
            if linked:
                # Only the project/roots mapping is needed for future learning.
                # A new FK parent carries no session settings, date, counters or photos.
                key = "learning:" + uuid4().hex
                db.execute("""INSERT INTO session_catalog
                    (run_id,project_id,source_root,raw_root,source_mode,created_at_utc,total,kept,rejected)
                    SELECT ?,project_id,source_root,raw_root,'LEARNING_ONLY','',0,0,0
                    FROM session_catalog WHERE run_id=?""", (key, rid))
                if "studio_pairs" in linked or "studio_reviews" in linked:
                    # Studio excludes merge donors. Preserve that bit, never a snapshot.
                    db.execute("""INSERT INTO studio_learning_flags(run_id,asset_id,protected)
                        SELECT ?,asset_id,COALESCE(json_extract(payload_json,
                            '$.quality_evidence.merge_protected'),0)
                        FROM run_photo_snapshots WHERE run_id=? AND asset_id IN (
                            SELECT asset_id FROM studio_reviews WHERE run_id=?
                            UNION SELECT left_id FROM studio_pairs WHERE run_id=?
                            UNION SELECT right_id FROM studio_pairs WHERE run_id=?)""",
                        (key, rid, rid, rid, rid))
                for name in linked:
                    db.execute(f"UPDATE {name} SET run_id=? WHERE run_id=?", (key, rid))
            if "ui_review_history" in tables:
                db.execute("DELETE FROM ui_review_history WHERE run_id=?", (rid,))
            db.execute("DELETE FROM session_catalog WHERE run_id=?", (rid,))
            if db.execute("SELECT 1 FROM run_photo_snapshots WHERE run_id=?", (rid,)).fetchone():
                raise sqlite3.IntegrityError("Session cleanup incomplete")


def _compact_history(root):
    """Expire old history after normal shutdown and reclaim large amounts of free space."""
    path = root / "sessions-v3.db"
    if not path.is_file() or path.stat().st_nlink != 1:
        return
    if any(not _safe(Path(str(path) + suffix)) for suffix in ("", "-wal", "-shm", "-journal")):
        return
    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0)) as db:
        _expire_history(db, datetime.now(timezone.utc))
        free = db.execute("PRAGMA freelist_count").fetchone()[0]
        pages = db.execute("PRAGMA page_count").fetchone()[0]
        size = db.execute("PRAGMA page_size").fetchone()[0]
        if (free * size >= 64 * MIB and free * 4 >= pages
                and shutil.disk_usage(root).free > 2 * pages * size + 64 * MIB
                and db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='session_catalog'").fetchone()):
            db.execute("VACUUM")


def maintain(root, *, manual=False):
    """Called after the event loop exits, or explicitly from the idle modal dialog."""
    if not _safe(root) or not root.is_dir():
        raise OSError("Unsafe data directory")
    images, logs, databases = _inventory(root)
    skipped = _trim_files(logs, LOG_LIMIT, time.time() - 14 * 86400)
    skipped += _trim_files(images, 0 if manual else THUMB_LIMIT)
    total = sum(_db_size(path) for _, path, _ in databases)
    for _, path, _ in sorted(databases):
        before = _db_size(path)
        if not manual and total <= CACHE_LIMIT and before < 64 * MIB:
            continue
        target = max(0, CACHE_LIMIT - (total - before))
        try:
            _trim_db(path, target, manual)
        except (OSError, sqlite3.Error):
            skipped += 1
        total += _db_size(path) - before
    if not manual:
        try:
            _compact_history(root)
        except (OSError, sqlite3.Error):
            skipped += 1
    return skipped
