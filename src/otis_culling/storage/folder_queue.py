"""Opt-in workflow-3 queue. Nothing here starts a worker or opens a gallery."""
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sqlite3
from uuid import uuid4

from ..workflows.folder_queue import Snapshot, digest, encode, scan_digest
from ..workflows.folder_scope import Folder, foreground_folders, require_free
from .maintenance import expired_run
from .notification_snapshot import insert_notification, result_snapshot
from .session_catalog import SessionCatalog
from .transactions import atomic_write


_SCHEMA = (
    """CREATE TABLE IF NOT EXISTS folder_batches_v1(
        batch_id TEXT PRIMARY KEY, request_hash TEXT NOT NULL,
        started INTEGER NOT NULL DEFAULT 0, paused INTEGER NOT NULL DEFAULT 0,
        created TEXT NOT NULL, summary TEXT)""",
    # run_id is deliberately NOT a foreign key. History expiry transfers
    # learning to another run and must never resurrect a job or lose its fence.
    """CREATE TABLE IF NOT EXISTS folder_jobs_v1(
        job_id TEXT PRIMARY KEY, batch_id TEXT NOT NULL REFERENCES folder_batches_v1,
        position INTEGER NOT NULL, snapshot TEXT, checksum TEXT, manifest TEXT,
        state TEXT NOT NULL CHECK(state IN ('WAITING','RUNNING','YIELDED','INTERRUPTED',
            'CANCEL_REQUESTED','DONE','FAILED','CANCELLED','WITHDRAWN')),
        attempt INTEGER NOT NULL DEFAULT 0, phase TEXT, processed INTEGER NOT NULL DEFAULT 0,
        total INTEGER, reason TEXT, started TEXT, finished TEXT, hidden INTEGER NOT NULL DEFAULT 0,
        run_id TEXT UNIQUE, detail TEXT, UNIQUE(batch_id,position),
        CHECK((state='DONE')=(run_id IS NOT NULL)),
        CHECK((state IN ('DONE','FAILED','CANCELLED','WITHDRAWN'))=(finished IS NOT NULL)))""",
    """CREATE UNIQUE INDEX IF NOT EXISTS folder_active_v1 ON folder_jobs_v1((1))
        WHERE state='RUNNING'""",
    """CREATE TABLE IF NOT EXISTS folder_outbox_v1(
        event_key TEXT PRIMARY KEY, payload TEXT, delivered INTEGER NOT NULL DEFAULT 0)""",
    """CREATE TRIGGER IF NOT EXISTS folder_forget_v1 AFTER DELETE ON session_catalog
        BEGIN
          UPDATE folder_outbox_v1 SET payload=NULL WHERE event_key IN (
            SELECT 'job:'||job_id FROM folder_jobs_v1 WHERE run_id=OLD.run_id);
          UPDATE folder_jobs_v1 SET detail=NULL,hidden=1,phase=NULL,processed=0,total=NULL
            WHERE run_id=OLD.run_id;
        END""",
)


def _valid_digest(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) is not None


def recovery_stage(row):
    """Only durable evidence can authorize a rescan of an attempted job."""
    if row["finished"]:
        return "TERMINAL"
    if not row["attempt"]:
        return "WAITING"
    if not _valid_digest(row["scan_v1"]):
        return "SCAN"
    return "VERIFIED" if _valid_digest(row["manifest"]) else "VERIFY"


def _now():
    return datetime.now(timezone.utc).isoformat()


def _code(value):
    if not isinstance(value, str) or not re.fullmatch("[A-Z][A-Z0-9_]{0,63}", value):
        raise ValueError("QUEUE_EXPECTED_CODE")
    return value


@contextmanager
def _exclusive(path):
    """A non-stealable OS lock. Closing the handle also releases it on crash."""
    with path.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


@dataclass(frozen=True)
class Ticket:
    job_id: str
    attempt: int
    owner: str


@contextmanager
def lock_catalog(path, runtime=None):
    """Acquire before opening a writable window. Hold through shutdown maintenance."""
    path = Path(path).resolve(strict=True)
    Folder.inspect(path.parent)
    if path.stat().st_nlink != 1:
        raise ValueError("QUEUE_CATALOG_ALIAS")
    with _exclusive(path.with_suffix(path.suffix + ".queue-lock")):
        owner = _Owner(path, runtime)
        try:
            yield owner
        finally:
            owner.live = False


@contextmanager
def own_queue(path, runtime):
    with lock_catalog(path, runtime) as owner:
        owner.initialize()
        yield owner


class _Owner:
    def __init__(self, path, runtime):
        self.path, self.runtime = path, runtime
        self.identity = path.stat()
        self.epoch = uuid4().hex
        self.live = True
        self.blocked = False

    def initialize(self):
        with self.connect() as queue:
            queue._recover()

    def check(self):
        info = self.path.stat()
        if not self.live or self.blocked or info.st_nlink != 1 or not os.path.samestat(self.identity, info):
            raise RuntimeError("QUEUE_OWNER_UNAVAILABLE")

    @contextmanager
    def connect(self):
        self.check()
        with closing(sqlite3.connect(self.path.as_uri() + "?mode=rw", uri=True,
                                     isolation_level=None, timeout=5)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA synchronous=FULL")
            if db.execute("PRAGMA journal_mode").fetchone()[0] != "wal":
                raise ValueError("QUEUE_REQUIRES_WAL_CATALOG")
            yield FolderQueue(self, db)


class FolderQueue:
    def __init__(self, owner, db):
        self.owner, self.db = owner, db

    @contextmanager
    def _write(self):
        if self.db.in_transaction:
            raise RuntimeError("QUEUE_NESTED_WRITE")
        try:
            with atomic_write(self.db):
                self.owner.check()
                yield
                self.owner.check()
        except sqlite3.Error:
            # No retry on this owner, even if COMMIT acknowledgement is lost.
            self.owner.blocked = True
            raise

    def _recover(self):
        with self._write():
            for sql in _SCHEMA:
                self.db.execute(sql)
            if not any(col[1] == "scan_v1" for col in self.db.execute("PRAGMA table_info(folder_jobs_v1)")):
                self.db.execute("ALTER TABLE folder_jobs_v1 ADD COLUMN scan_v1 TEXT")
            self.db.execute("""UPDATE folder_batches_v1 SET paused=1
                WHERE batch_id IN (SELECT batch_id FROM folder_jobs_v1 WHERE finished IS NULL)""")
            self.db.execute("""UPDATE folder_jobs_v1 SET state='INTERRUPTED',reason='RESTART'
                WHERE state IN ('RUNNING','YIELDED')""")
            # A vanished R must have been redacted by the delete trigger.
            inconsistent = self.db.execute("""SELECT 1 FROM folder_jobs_v1 j
                LEFT JOIN session_catalog r USING(run_id)
                WHERE j.state='DONE' AND (
                    (r.run_id IS NULL AND j.detail IS NOT NULL) OR
                    (r.run_id IS NOT NULL AND (j.detail IS NULL OR r.total!=j.total OR
                        r.total!=(SELECT count(*) FROM run_photo_snapshots p WHERE p.run_id=j.run_id))))
                LIMIT 1""").fetchone()
            if inconsistent:
                raise ValueError("QUEUE_INCONSISTENT_RUN")
            self._expire_details(datetime.now(timezone.utc))

    def _expire_details(self, now):
        with atomic_write(self.db):
            for job, finished in self.db.execute("""SELECT job_id,finished FROM folder_jobs_v1
                    WHERE state IN ('FAILED','CANCELLED') AND detail IS NOT NULL""").fetchall():
                if expired_run(finished, now):
                    self.db.execute("""UPDATE folder_jobs_v1 SET detail=NULL,hidden=1,reason=NULL,
                        processed=0,total=NULL,phase=NULL WHERE job_id=?""", (job,))
                    self.db.execute("UPDATE folder_outbox_v1 SET payload=NULL WHERE event_key=?", ("job:" + job,))

    def job(self, job_id):
        row = self.db.execute("SELECT * FROM folder_jobs_v1 WHERE job_id=?", (job_id,)).fetchone()
        if row is None:
            raise KeyError(job_id)
        return row

    def tickets(self, batch_id):
        return tuple(Ticket(job, attempt, self.owner.epoch) for job, attempt in self.db.execute(
            "SELECT job_id,attempt FROM folder_jobs_v1 WHERE batch_id=? ORDER BY position", (batch_id,)))

    def next_ticket(self):
        """Return a candidate only. claim() repeats the FIFO check under the writer."""
        row = self.db.execute("""SELECT j.job_id,j.attempt,j.finished,j.scan_v1,j.manifest FROM folder_jobs_v1 j
            JOIN folder_batches_v1 b USING(batch_id)
            WHERE j.finished IS NULL AND b.started=1 AND b.paused=0
            ORDER BY b.rowid,j.position LIMIT 1""").fetchone()
        if row and recovery_stage(row) in ("WAITING", "VERIFIED"):
            return Ticket(row["job_id"], row["attempt"], self.owner.epoch)
        return None

    def _ticket_row(self, ticket):
        row = self.job(ticket.job_id)
        if ticket.owner != self.owner.epoch or row["attempt"] != ticket.attempt:
            raise ValueError("QUEUE_STALE_ATTEMPT")
        return row

    def _current(self, ticket, *states):
        row = self._ticket_row(ticket)
        if row["state"] not in states:
            raise ValueError("QUEUE_STALE_ATTEMPT")
        return row

    def reservations(self):
        return tuple(Snapshot(payload, checksum).folder() for payload, checksum in self.db.execute(
            "SELECT snapshot,checksum FROM folder_jobs_v1 WHERE finished IS NULL"))

    @contextmanager
    def guarded_write(self, scope, roots, **current):
        """Recheck the dialog's scope under the same writer as admission."""
        with self._write():
            scope.check(roots, self.reservations(), **current)
            if scope.run_id:
                row = self.db.execute("SELECT source_root,raw_root FROM session_catalog WHERE run_id=?",
                                      (scope.run_id,)).fetchone()
                if not row or tuple(row) != tuple(p.path if p else None for p in scope.roots):
                    raise ValueError("QUEUE_STALE_RUN")
                for key, revision in scope.revisions:
                    saved = self.db.execute("""SELECT json_extract(payload_json,'$.decision.revision')
                        FROM run_photo_snapshots WHERE run_id=? AND asset_id=?""",
                        (scope.run_id, key)).fetchone()
                    if not saved or saved[0] != revision:
                        raise ValueError("QUEUE_STALE_REVISION")
            yield self.db

    def enqueue(self, batch_id, snapshots, *, occupied=(), start=False):
        """Caller retains batch_id across acknowledgement loss. Return accepted jobs in order."""
        snapshots = tuple(snapshots)
        if not batch_id or not snapshots:
            raise ValueError("QUEUE_EMPTY_BATCH")
        request = digest([s.checksum for s in snapshots])
        with self._write():
            prior = self.db.execute("SELECT request_hash FROM folder_batches_v1 WHERE batch_id=?",
                                    (batch_id,)).fetchone()
            if prior:
                if prior[0] != request:
                    raise ValueError("QUEUE_BATCH_REUSED")
                return self.tickets(batch_id)
            reserved = [*self.reservations(), *occupied, *foreground_folders()]
            self.db.execute("INSERT INTO folder_batches_v1(batch_id,request_hash,created,started) VALUES(?,?,?,?)",
                            (batch_id, request, _now(), int(start)))
            for position, snapshot in enumerate(snapshots):
                root = snapshot.open(self.owner.runtime).folder
                if self.owner.path.is_relative_to(root.path) or any(root.overlaps(other) for other in reserved):
                    continue
                self.db.execute("""INSERT INTO folder_jobs_v1
                    (job_id,batch_id,position,snapshot,checksum,state) VALUES(?,?,?,?,?,'WAITING')""",
                    (uuid4().hex, batch_id, position, snapshot.payload, snapshot.checksum))
                reserved.append(root)
            accepted = self.tickets(batch_id)
            if not accepted:
                raise ValueError("QUEUE_FOLDER_RESERVED")
            return accepted

    def pending_restart(self):
        """Only the new OS owner may finish an abandoned cancellation."""
        with self._write():
            for row in self.db.execute("""SELECT j.* FROM folder_jobs_v1 j
                    JOIN folder_batches_v1 b USING(batch_id)
                    WHERE b.paused AND j.state='CANCEL_REQUESTED'""").fetchall():
                self._finish(row, "CANCELLED", reason="USER")
            return tuple((batch, self.tickets(batch)) for batch, in self.db.execute(
                "SELECT batch_id FROM folder_batches_v1 WHERE paused AND summary IS NULL ORDER BY rowid"))

    def _require_resumable(self, batch):
        for row in self.db.execute("""SELECT attempt,finished,scan_v1,manifest FROM folder_jobs_v1
                WHERE batch_id=? AND finished IS NULL""", (batch,)):
            if recovery_stage(row) not in ("WAITING", "VERIFIED"):
                raise ValueError("QUEUE_INCOMPLETE_MANIFEST")

    def decide_restart(self, prompt, *, resume):
        batch, tickets = prompt
        with self._write():
            if (not tickets or tickets != self.tickets(batch) or not self.db.execute(
                    """UPDATE folder_batches_v1 SET paused=0
                    WHERE batch_id=? AND paused AND summary IS NULL""", (batch,)).rowcount):
                raise ValueError("QUEUE_STALE_PROMPT")
            if resume:
                self._require_resumable(batch)
            for ticket in tickets:
                row = self.job(ticket.job_id)
                if row["finished"]:
                    continue
                if row["state"] == "CANCEL_REQUESTED" or not resume:
                    self._finish(row, "CANCELLED" if row["attempt"] else "WITHDRAWN",
                                 reason="USER" if row["attempt"] else None)
                elif row["state"] == "INTERRUPTED":
                    self.db.execute("UPDATE folder_jobs_v1 SET state='YIELDED' WHERE job_id=?",
                                    (ticket.job_id,))

    def start(self, batch_id, *, resume=False):
        with self._write():
            if resume:
                self._require_resumable(batch_id)
                self.db.execute("""UPDATE folder_jobs_v1 SET state='YIELDED'
                    WHERE batch_id=? AND state='INTERRUPTED'""", (batch_id,))
            if not self.db.execute("""UPDATE folder_batches_v1 SET started=1,paused=0
                    WHERE batch_id=? AND summary IS NULL AND (paused=0 OR ?)""",
                    (batch_id, resume)).rowcount:
                raise ValueError("QUEUE_REQUIRES_RESUME")

    def claim(self, expected, *, occupied=()):
        with self._write():
            if self.db.execute("""SELECT 1 FROM folder_jobs_v1
                    WHERE state IN ('RUNNING','CANCEL_REQUESTED')""").fetchone():
                return None
            if expected is None or expected != self.next_ticket():
                return None
            job = self._inputs(self.job(expected.job_id))
            require_free([job.folder], occupied)
            changed = self.db.execute("""UPDATE folder_jobs_v1 SET state='RUNNING',attempt=attempt+1,
                started=coalesce(started,?),phase='SCAN',reason=NULL,processed=0,detail=NULL
                WHERE job_id=? AND attempt=? AND state IN ('WAITING','YIELDED')""",
                (_now(), expected.job_id, expected.attempt))
            if changed.rowcount:
                return Ticket(expected.job_id, expected.attempt + 1, self.owner.epoch)
            return None

    def _inputs(self, row):
        return Snapshot(row["snapshot"], row["checksum"]).open(self.owner.runtime)

    def inputs(self, ticket):
        return self._inputs(self._current(ticket, "RUNNING"))

    def progress(self, ticket, phase, processed, total=None):
        if processed < 0 or total is not None and total < processed:
            raise ValueError("QUEUE_INVALID_PROGRESS")
        with self._write():
            self._current(ticket, "RUNNING")
            self.db.execute("UPDATE folder_jobs_v1 SET phase=?,processed=?,total=? WHERE job_id=?",
                            (_code(phase), processed, total, ticket.job_id))

    def record_scan(self, ticket, assets, check):
        mark = scan_digest(assets)
        with self._write():
            row = self._current(ticket, "RUNNING")
            check()
            if row["scan_v1"] is not None and row["scan_v1"] != mark:
                raise ValueError("QUEUE_SOURCE_CHANGED")
            if not assets:
                raise ValueError("QUEUE_EMPTY_SOURCE")
            if row["scan_v1"] is None:
                self.db.execute("UPDATE folder_jobs_v1 SET scan_v1=? WHERE job_id=?", (mark, ticket.job_id))

    @staticmethod
    def _check_scan(row, records):
        if row["scan_v1"] != scan_digest(r.asset for r in records):
            raise ValueError("QUEUE_SOURCE_CHANGED")

    def checkpoint(self, ticket, records, *, scan_codes=(), check=None):
        """First complete manifest wins, including across retries and restarts."""
        codes = sorted({_code(code) for code in scan_codes})
        if {"SOURCE_SCAN_IO", "SOURCE_ENTRY_IO"}.intersection(codes):
            raise ValueError("QUEUE_INCOMPLETE_SCAN")
        before = self._current(ticket, "RUNNING")
        self._check_scan(before, records)
        mark = self._inputs(before).manifest(records)
        with self._write():
            row = self._current(ticket, "RUNNING")
            if check is not None:
                check()
            if row["scan_v1"] != before["scan_v1"] or row["manifest"] not in (None, mark):
                raise ValueError("QUEUE_SOURCE_CHANGED")
            self.db.execute("""UPDATE folder_jobs_v1 SET manifest=coalesce(manifest,?),total=?,detail=?
                            WHERE job_id=?""",
                            (mark, len(records), encode({"scan_codes": codes}), ticket.job_id))

    def check_manifest(self, ticket, records):
        row = self._current(ticket, "RUNNING")
        self._check_scan(row, records)
        if self._inputs(row).manifest(records) != row["manifest"]:
            raise ValueError("QUEUE_SOURCE_CHANGED")

    def stop(self, ticket, reason, *, interrupted=False):
        """Call only after teardown. Neither yield nor close is a cancellation."""
        with self._write():
            row = self._current(ticket, "RUNNING")
            self._stop(row, reason, interrupted)

    def _stop(self, row, reason, interrupted):
        if interrupted:
            self.db.execute("UPDATE folder_batches_v1 SET paused=1 WHERE batch_id=?", (row["batch_id"],))
        self.db.execute("UPDATE folder_jobs_v1 SET state=?,reason=? WHERE job_id=?",
                        ("INTERRUPTED" if interrupted else "YIELDED", _code(reason), row["job_id"]))

    def cancel(self, ticket, *, intent=None):
        with self._write():
            row = self._ticket_row(ticket)
            if intent is not None and intent != (row["state"], card_action(row["state"])):
                raise ValueError("QUEUE_STALE_ACTION")
            if row["finished"]:
                self.db.execute("UPDATE folder_jobs_v1 SET hidden=1 WHERE job_id=?", (ticket.job_id,))
            elif not ticket.attempt:
                self._finish(row, "WITHDRAWN")
            elif row["state"] in ("YIELDED", "INTERRUPTED"):
                # These states certify teardown. No active worker will ACK X.
                self._finish(row, "CANCELLED", reason="USER")
            else:
                self.db.execute("UPDATE folder_jobs_v1 SET state='CANCEL_REQUESTED' WHERE job_id=?",
                                (ticket.job_id,))

    def cancelled(self, ticket):
        with self._write():
            self._finish(self._current(ticket, "CANCEL_REQUESTED"), "CANCELLED", reason="USER")

    def fail(self, ticket, code):
        with self._write():
            self._finish(self._current(ticket, "RUNNING", "WAITING", "YIELDED"), "FAILED", reason=_code(code))

    def settle(self, ticket, problem, *, stop=None):
        """After confirmed teardown, reconcile a last-moment X with failure or DONE."""
        with self._write():
            row = self._current(ticket, "RUNNING", "CANCEL_REQUESTED", "DONE")
            if row["state"] == "CANCEL_REQUESTED":
                self._finish(row, "CANCELLED", reason="USER")
            elif row["state"] == "RUNNING":
                if stop:
                    self._stop(row, stop, interrupted=stop == "CLOSING")
                    return ticket.job_id, row["processed"]
                self._finish(row, "FAILED", reason=_code(problem))

    def ledger(self, ticket, records):
        """Read immediately before restoring manual choices, then fence publication."""
        job = self.inputs(ticket)
        ids = [r.asset.asset_id for r in records]
        return self._ledger(job, ids)

    def _ledger(self, job, ids):
        # Include withdrawn choices and fallback IDs from older, relinked runs.
        # Unrelated projects must not invalidate a job during foreground edits.
        tables = {r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        root = job.folder.path
        runs = [tuple(r) for r in self.db.execute("""SELECT run_id,source_root,raw_root,created_at_utc
            FROM session_catalog WHERE source_root=? OR raw_root=? ORDER BY run_id""", (root, root))]
        # Scene/merge edits can advance a revision without a manual click.
        # Read only decisions for these roots, including historical asset IDs.
        revisions = [tuple(r) for r in self.db.execute("""SELECT p.run_id,p.asset_id,
                json_extract(p.payload_json,'$.decision.revision','$.decision.override')
            FROM run_photo_snapshots p WHERE p.run_id IN (SELECT value FROM json_each(?))
            ORDER BY p.run_id,p.asset_id""", (encode([r[0] for r in runs]),))]
        keys = set(ids)
        keys.update(r[1] for r in revisions)
        history = []
        if "ui_review_history" in tables:
            history = [tuple(r) for r in self.db.execute("""SELECT h.id,h.run_id,h.asset_id,h.applied,h.after_json
                FROM ui_review_history h JOIN session_catalog s USING(run_id)
                WHERE s.source_root=? OR s.raw_root=? ORDER BY h.id""", (root, root))]
            keys.update(r[2] for r in history)
        current, locks = [], []
        if "ui_review_current" in tables:
            current = [tuple(r) for r in self.db.execute("""SELECT asset_id,override_json FROM ui_review_current
                WHERE asset_id IN (SELECT value FROM json_each(?)) ORDER BY asset_id""", (encode(sorted(keys)),))]
        if "v3_verified_review_locks" in tables:
            prefix = "" if job.settings.verify_images else "fast-v1:"
            locks = [tuple(r) for r in self.db.execute("""SELECT asset_id,family_json,choice
                FROM v3_verified_review_locks WHERE asset_id IN (SELECT value FROM json_each(?))
                ORDER BY asset_id""", (encode([prefix + key for key in ids]),))]
        return digest((runs, revisions, history, current, locks))

    def commit(self, ticket, records, *, settings, ledger, cancel, elapsed_s=None):
        """Publish only a complete, finalized ordinary run for the claimed inputs."""
        row = self._current(ticket, "RUNNING")
        job = self._inputs(row)
        if (not row["manifest"] or settings.source_mode != job.settings.source_mode
                or json.loads(SessionCatalog._encode_settings(settings, settings.source_mode))
                != json.loads(row["snapshot"])["settings"]):
            raise ValueError("QUEUE_INPUT_MISMATCH")
        prepared = SessionCatalog._prepare_run(*job.roots, source_mode=job.settings.source_mode,
                                               records=records, settings=job.settings)
        ids = [asset_id for _, asset_id, _ in prepared.photos]
        version = self.db.execute("PRAGMA data_version").fetchone()[0]
        if self._ledger(job, ids) != ledger:
            raise ValueError("QUEUE_LEDGER_CHANGED")
        self._check_scan(row, records)
        job.verify(records, row["manifest"], cancel)
        with self._write():
            latest = self._current(ticket, "RUNNING")
            if (latest["manifest"] != row["manifest"] or latest["scan_v1"] != row["scan_v1"]
                    or latest["checksum"] != row["checksum"]
                    or latest["snapshot"] != row["snapshot"] or cancel.is_cancelled()):
                raise ValueError("QUEUE_STALE_ATTEMPT")
            job.folder.check()
            # Same connection, no intervening local writes. Reconcile a
            # concurrent writer only if SQLite saw another commit in the gap.
            if (self.db.execute("PRAGMA data_version").fetchone()[0] != version
                    and self._ledger(job, ids) != ledger):
                raise ValueError("QUEUE_LEDGER_CHANGED")
            SessionCatalog._insert_run(self.db, prepared)
            result = result_snapshot(prepared.entry, job.settings, elapsed_s=elapsed_s,
                                     folder=Path(job.folder.path).name)
            self._finish(latest, "DONE", entry=prepared.entry, result=result)
        return prepared.entry

    def _finish(self, row, state, *, entry=None, result=None, reason=None):
        job, batch, stamp = row["job_id"], row["batch_id"], _now()
        detail = None
        if state != "WITHDRAWN":
            spec = json.loads(row["snapshot"])
            policy = spec["settings"]["decision_policy"]
            folder = Path(spec["root"]["path"]).name
            detail = encode(dict(json.loads(row["detail"] or "{}"), folder=folder,
                                 gu=policy["name"], version=policy["version"],
                                 mode=spec["settings"]["source_mode"], verify=spec["settings"]["verify_images"]))
        rid = entry.run_id if entry else None
        changed = self.db.execute("""UPDATE folder_jobs_v1 SET state=?,reason=?,finished=?,run_id=?,
            snapshot=NULL,checksum=NULL,manifest=NULL,scan_v1=NULL,detail=?,hidden=?,
            processed=coalesce(?,processed),total=coalesce(?,total)
            WHERE job_id=? AND attempt=? AND state=? AND finished IS NULL""",
            (state, reason, stamp, rid, detail, state == "WITHDRAWN",
             entry.total if entry else None, entry.total if entry else None, job, row["attempt"], row["state"]))
        if changed.rowcount != 1:
            raise ValueError("QUEUE_STALE_ATTEMPT")
        if state != "WITHDRAWN":
            diagnostic = None if entry else encode(dict(
                folder=folder, reason=reason, processed=row["processed"], total=row["total"]))
            self._event("job:" + job, job, "analysis", "COMMITTED" if entry else state,
                        stamp, rid, diagnostic, result)
        counts = dict(self.db.execute("""SELECT state,count(*) FROM folder_jobs_v1
            WHERE batch_id=? GROUP BY state""", (batch,)))
        if counts.keys() <= {"DONE", "FAILED", "CANCELLED", "WITHDRAWN"}:
            summary = encode(counts)
            self.db.execute("UPDATE folder_batches_v1 SET summary=? WHERE batch_id=?", (summary, batch))
            if self.db.execute("SELECT started FROM folder_batches_v1 WHERE batch_id=?", (batch,)).fetchone()[0]:
                self._event("batch:" + batch, batch, "queue", "SUMMARY", stamp, None, summary, None)

    def _event(self, key, job, kind, status, stamp, rid, diagnostic, result):
        event = dict(job_id=job, kind=kind, status=status, dest=None, run_id=rid,
                     diagnostic=diagnostic, copied=0, created_utc=stamp, result=result)
        self.db.execute("INSERT INTO folder_outbox_v1(event_key,payload) VALUES(?,?)", (key, encode(event)))

    def cards(self, *, active_batches_only: bool = False):
        """Optionally include only visible jobs from batches with unfinished work."""
        rows = self.db.execute("""SELECT j.job_id,j.attempt,j.state,j.phase,j.processed,j.total,j.run_id,
                j.reason,j.detail,b.paused,j.finished,j.scan_v1,j.manifest,
                coalesce(json_extract(j.snapshot,'$.root.path'),r.source_root,r.raw_root) AS path,
                json_extract(j.snapshot,'$.settings.decision_policy.name') AS gu,
                json_extract(j.snapshot,'$.settings.source_mode') AS mode,
                json_extract(j.snapshot,'$.settings.verify_images') AS verify
            FROM folder_jobs_v1 j JOIN folder_batches_v1 b USING(batch_id)
            LEFT JOIN session_catalog r ON r.run_id=j.run_id
            WHERE j.hidden=0 AND (?=0 OR j.batch_id IN (
                SELECT batch_id FROM folder_jobs_v1 WHERE finished IS NULL
            )) ORDER BY b.rowid,j.position""", (active_batches_only,))
        for row in rows:
            detail = json.loads(row["detail"] or "{}")
            ticket = Ticket(row["job_id"], row["attempt"], self.owner.epoch)
            yield Card(ticket, row["state"], row["phase"], row["processed"], row["total"],
                       row["run_id"], row["reason"], bool(row["paused"]),
                       detail.get("folder") or Path(row["path"] or "").name, row["path"],
                       detail.get("gu", row["gu"]), detail.get("mode", row["mode"]),
                       detail.get("verify", row["verify"]), tuple(detail.get("scan_codes", ())), recovery_stage(row))

    def deliver_next(self):
        """A notice transaction never changes the outcome or poisons the analysis writer."""
        self.owner.check()
        if self.db.in_transaction:
            raise RuntimeError("QUEUE_NESTED_WRITE")
        with atomic_write(self.db):
            row = self.db.execute("""SELECT event_key,payload FROM folder_outbox_v1
                WHERE delivered=0 AND payload IS NOT NULL ORDER BY rowid LIMIT 1""").fetchone()
            if row is None:
                return None
            event = json.loads(row["payload"])
            event["id"] = insert_notification(self.db, event)
            self.db.execute("UPDATE folder_outbox_v1 SET delivered=1,payload=NULL WHERE event_key=?", (row[0],))
            return event


def card_action(state):
    if state == "WAITING":
        return "withdraw"
    if state in ("RUNNING", "YIELDED", "INTERRUPTED"):
        return "cancel"
    if state in ("DONE", "FAILED", "CANCELLED"):
        return "hide"
    return None


@dataclass(frozen=True)
class Card:
    ticket: Ticket
    state: str
    phase: str | None
    processed: int
    total: int | None
    run_id: str | None
    reason: str | None
    paused: bool
    folder: str
    path: str | None
    gu: str
    mode: str | None
    verify: bool | None
    scan_codes: tuple
    recovery: str

    @property
    def intent(self):
        return self.state, card_action(self.state)

    @property
    def percent(self):
        if self.state == "DONE":
            return 100
        if self.total:
            return min(99, 100 * self.processed // self.total)
        return None


def cancelled_history(db):
    if not db.execute("SELECT 1 FROM sqlite_master WHERE name='folder_jobs_v1'").fetchone():
        return
    for stamp, detail, count, total in db.execute("""SELECT finished,detail,processed,total
            FROM folder_jobs_v1 WHERE state='CANCELLED' AND detail IS NOT NULL ORDER BY finished DESC"""):
        yield stamp, json.loads(detail), count, total
