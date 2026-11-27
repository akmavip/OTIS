"""Worker-owned read-only history snapshot and bounded viewport preview batches."""
from copy import deepcopy
from dataclasses import replace
from io import BytesIO
from pathlib import Path
from time import perf_counter

from PIL import Image
from PySide6.QtCore import QThread

from ..analysis import load_rgb
from ..media.thumbnail_service import ThumbnailService
from ..sources.fingerprints import FingerprintCancelled
from ..storage.session_catalog import SessionCatalog
from ..workflows.reclassification_evidence import verified_source_preview


class HistoryLoadWorker(QThread):
    def __init__(self, run_id, catalog_path, generation, parent=None):
        super().__init__(parent)
        self.setObjectName("historyMetadataLoad")
        self.run_id = run_id
        self.catalog_path = Path(catalog_path)
        self.generation = generation
        self.snapshot = None
        self.error = None
        self.elapsed_ms = None

    def run(self):
        start = perf_counter()
        try:
            self.snapshot = SessionCatalog.load_run_snapshot_readonly(
                self.catalog_path, self.run_id, should_cancel=self.isInterruptionRequested)
        except FingerprintCancelled:
            return
        except Exception as exc:
            self.error = f"{type(exc).__name__}:{exc}"
        finally:
            self.elapsed_ms = (perf_counter() - start) * 1000


class HistoryThumbnailWorker(QThread):
    MAX_BATCH = 16

    def __init__(self, run_id, generation, records, parent=None):
        super().__init__(parent)
        self.setObjectName("historyViewportThumbnails")
        self.run_id = run_id
        self.generation = generation
        if len(records) > self.MAX_BATCH:
            raise ValueError("HISTORY_BATCH_TOO_LARGE")
        self.records = tuple(replace(row, asset=replace(row.asset),
                                     source_fingerprints=deepcopy(row.source_fingerprints))
                             for row in records)
        self.results = []

    def is_cancelled(self):
        return self.isInterruptionRequested()

    def run(self):
        service = ThumbnailService()
        for row in self.records:
            if self.is_cancelled():
                return
            def decode(digest):
                if row.asset.media_type == "RAW":
                    frame = load_rgb(row.asset.path, max_side=256)
                    stream = BytesIO()
                    Image.fromarray(frame, "RGB").save(stream, format="PNG")
                    return stream.getvalue()
                return service.get(row.asset, size=256,
                                   decoder_version="history-verified-v1:" + digest, cancel=self).png
            try:
                fresh, png = verified_source_preview(row, decode, should_cancel=self.is_cancelled)
                status = "READY" if fresh and png else "UNAVAILABLE" if fresh else "STALE"
            except FingerprintCancelled:
                return
            except (OSError, ValueError, Image.DecompressionBombError):
                status, png = "STALE", None
            except Exception:
                status, png = "UNAVAILABLE", None
            if self.is_cancelled():
                return
            self.results.append((row.asset.asset_id, status, png if status == "READY" else None))
        service.cache.clear_memory()
