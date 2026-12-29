"""Presentation rules for pending album opens, queue batches and resume."""
from contextlib import closing
from hashlib import sha256
import sqlite3


class PendingOpen:
    """A single replaceable request. Becoming idle never starts a load."""

    def __init__(self):
        self.run_id = None

    def request(self, run_id):
        self.run_id = run_id

    def clear(self):
        self.run_id = None

    def take(self, *, busy):
        if busy:
            return None
        run_id = self.run_id
        self.clear()
        return run_id


def active_cards(db, cards):
    """Keep completed siblings of unfinished jobs, never earlier finished batches."""
    ids = {row[0] for row in db.execute(
        "SELECT job_id FROM folder_jobs_v1 WHERE batch_id IN "
        "(SELECT batch_id FROM folder_jobs_v1 WHERE finished IS NULL)"
    )}
    if not ids:
        return ()
    return tuple(card for card in cards if card.ticket.job_id in ids)


def queue_counts(cards):
    terminal = sum(card.state in ("DONE", "FAILED", "CANCELLED") for card in cards)
    total = len(cards)
    percent = round(100 * terminal / total) if total else 0
    return terminal, total, min(99, percent) if terminal < total else percent


def show_strip(*, running, scanning, resume, complete, summary):
    return not complete and not summary and (running or scanning or resume)


def has_checkpoint(path, key):
    """Bounded read-only UI probe. Full source validation stays in the retry path."""
    if not path or not key:
        return False
    from ..storage.analysis_checkpoints import _decode
    try:
        with closing(sqlite3.connect(path.absolute().as_uri() + "?mode=ro", uri=True, timeout=0)) as db:
            rows = db.execute(
                "SELECT asset_id, payload_json, payload_sha256 FROM analysis_checkpoints "
                "WHERE analysis_key=? LIMIT 3", (key,))
            for asset_id, payload, digest in rows:
                try:
                    if (sha256(payload.encode()).hexdigest() == digest
                            and _decode(payload).asset.asset_id == asset_id):
                        return True
                except (AttributeError, KeyError, TypeError, ValueError):
                    continue
    except (sqlite3.Error, OSError, ValueError):
        return False
    return False
