"""Exercise progress on synthetic jobs with the real queue schema and transitions."""

import json
import sqlite3
from contextlib import closing
from types import SimpleNamespace

from otis_culling.storage.folder_queue import FolderQueue


def _batch(queue, batch, states):
    queue.db.execute(
        "INSERT INTO folder_batches_v1(batch_id,request_hash,created,started) VALUES(?,?,?,1)",
        (batch, batch, "synthetic"),
    )
    for index, state in enumerate(states):
        job = f"{batch}-{index}"
        snapshot = json.dumps(
            {
                "root": {"path": job},
                "settings": {
                    "decision_policy": {"name": "Test", "version": 1},
                    "source_mode": "JPG_PLUS_RAW",
                    "verify_images": True,
                },
            }
        )
        queue.db.execute(
            """INSERT INTO folder_jobs_v1(job_id,batch_id,position,state,snapshot,attempt)
               VALUES(?,?,?,?,?,?)""",
            (job, batch, index, state, snapshot, int(state != "WAITING")),
        )
    return queue.tickets(batch)


def _progress(queue):
    return [(card.ticket.job_id, card.state) for card in queue.cards(active_batches_only=True)]


def test_batch_scope_keeps_current_completions_and_excludes_old_errors():
    with closing(sqlite3.connect(":memory:", isolation_level=None)) as db:
        db.row_factory = sqlite3.Row
        db.execute(
            "CREATE TABLE session_catalog(run_id TEXT, source_root TEXT, raw_root TEXT,total INT)"
        )
        db.execute("CREATE TABLE run_photo_snapshots(run_id TEXT)")
        queue = FolderQueue(SimpleNamespace(check=lambda: None, epoch="test"), db)
        queue._recover()
        (old,) = _batch(queue, "old", ["WAITING"])
        queue.fail(old, "OLD_ERROR")
        current, remaining = _batch(queue, "now", ["RUNNING", "WAITING"])
        assert _progress(queue) == [("now-0", "RUNNING"), ("now-1", "WAITING")]
        queue.fail(current, "CURRENT_ERROR")
        paused, withdrawn, last = _batch(queue, "next", ["YIELDED", "WAITING", "WAITING"])
        queue.cancel(withdrawn)
        assert _progress(queue) == [
            ("now-0", "FAILED"),
            ("now-1", "WAITING"),
            ("next-0", "YIELDED"),
            ("next-2", "WAITING"),
        ]
        queue.cancel(remaining)
        queue._recover()
        assert _progress(queue) == [("next-0", "INTERRUPTED"), ("next-2", "WAITING")]
        queue.cancel(paused)
        assert _progress(queue) == [("next-0", "CANCELLED"), ("next-2", "WAITING")]
        queue.cancel(last)
        assert not _progress(queue)
        assert [card.state for card in queue.cards()] == ["FAILED", "FAILED", "CANCELLED"]
        summaries = dict(db.execute("SELECT batch_id, summary FROM folder_batches_v1"))
        assert json.loads(summaries["now"]) == {"FAILED": 1, "WITHDRAWN": 1}
        assert json.loads(summaries["next"]) == {"CANCELLED": 1, "WITHDRAWN": 2}
        assert (
            db.execute("SELECT count(*) FROM folder_outbox_v1 WHERE delivered=0").fetchone()[0] == 6
        )


def test_done_counts_only_while_its_batch_has_work():
    with closing(sqlite3.connect(":memory:", isolation_level=None)) as db:
        db.row_factory = sqlite3.Row
        db.execute(
            "CREATE TABLE session_catalog(run_id TEXT, source_root TEXT, raw_root TEXT,total INT)"
        )
        db.execute("CREATE TABLE run_photo_snapshots(run_id TEXT)")
        queue = FolderQueue(SimpleNamespace(check=lambda: None, epoch="test"), db)
        queue._recover()
        _, waiting = _batch(queue, "mixed", ["RUNNING", "WAITING"])
        db.execute("""UPDATE folder_jobs_v1 SET state='DONE', finished='done', run_id='saved'
                      WHERE job_id='mixed-0'""")
        assert _progress(queue) == [("mixed-0", "DONE"), ("mixed-1", "WAITING")]
        queue.cancel(waiting)
        assert not _progress(queue)
        assert next(queue.cards()).run_id == "saved"
