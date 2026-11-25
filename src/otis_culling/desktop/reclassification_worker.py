"""Cancellable evidence validation for the settings dialog's commit boundary."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import replace

from PySide6.QtCore import Qt, QThread, Signal, Slot

from ..sources.fingerprints import FingerprintCancelled
from ..workflows.cancel import CancelToken
from ..workflows.reclassification_evidence import build_reclassification_contexts
from ..workflows.reclassify import CachedReclassifier


def _snapshot_record(record):
    # Published measurement values are read-only. Copy their outer containers
    # here; CachedReclassifier owns its deep copy on the worker thread.
    return replace(
        record,
        asset=replace(record.asset),
        decision=replace(
            record.decision,
            issues=record.decision.issues.copy(),
            reason_codes=record.decision.reason_codes.copy(),
        ),
        face_regions=record.face_regions.copy(),
        diagnostics=record.diagnostics.copy(),
        source_fingerprints=record.source_fingerprints.copy(),
        face_evidence=record.face_evidence.copy(),
        quality_evidence=record.quality_evidence.copy(),
    )


class ReclassificationWorker(QThread):
    completed = Signal(object)
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self, records, *, settings=None, model_paths=None, parent=None):
        super().__init__(parent)
        self._records = tuple(_snapshot_record(record) for record in records)
        self._settings = deepcopy(settings)
        self._model_paths = tuple(model_paths) if model_paths is not None else None
        self.cancel_token = CancelToken()
        self.contexts = None
        self.updated_records = None
        self.error = None
        self.finished.connect(self._publish_outcome, Qt.ConnectionType.QueuedConnection)

    def cancel(self):
        self.requestInterruption()

    def requestInterruption(self):
        # Keep cancellation after Qt resets its native flag on thread exit.
        self.cancel_token.cancel()
        super().requestInterruption()

    def _should_cancel(self):
        return self.cancel_token.is_cancelled() or self.isInterruptionRequested()

    def run(self):
        try:
            if self._should_cancel():
                return
            if self._model_paths is None:
                from ..face import default_model_paths
                face_path, blink_path = default_model_paths()
            else:
                face_path, blink_path = self._model_paths
            self.contexts = build_reclassification_contexts(
                self._records, face_path=face_path, blink_path=blink_path,
                should_cancel=self._should_cancel,
            )
            if self._settings is not None and not self._should_cancel():
                self.updated_records = CachedReclassifier().reclassify(
                    self._records, self._settings, contexts=self.contexts, should_cancel=self._should_cancel
                )
        except FingerprintCancelled:
            self.cancel_token.cancel()
        except Exception as exc:
            self.error = str(exc)
        finally:
            # Some Qt callers can invoke the base method directly.
            if self.isInterruptionRequested():
                self.cancel_token.cancel()
            self._records = ()
            self._settings = None

    @Slot()
    def _publish_outcome(self):
        if self._should_cancel():
            self.contexts = None
            self.updated_records = None
            self.error = None
            self.cancelled.emit()
        elif self.error is not None:
            self.failed.emit(self.error)
        elif self.contexts is not None:
            self.completed.emit(self.contexts)
