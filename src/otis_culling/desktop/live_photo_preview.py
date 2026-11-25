"""One bounded, source-verified live preview job; no source work runs on Qt."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from io import BytesIO
from threading import Event

from PIL import Image
from PySide6.QtCore import QThread

from ..analysis import load_rgb
from ..engine import PhotoAnalysis
from ..media.thumbnail_service import ThumbnailService
from ..sources.fingerprints import FingerprintCancelled
from ..workflows.reclassification_evidence import verified_source_preview


class LivePhotoPreviewWorker(QThread):
    """Publish immutable result fields only after the native thread has exited."""

    def __init__(self, record: PhotoAnalysis, request_id: int, scope: tuple, parent=None):
        super().__init__(parent)
        self.record = replace(
            record, asset=replace(record.asset),
            source_fingerprints=deepcopy(record.source_fingerprints),
        )
        self.request_id = request_id
        self.scope = scope
        self.fresh: bool | None = None
        self.png: bytes | None = None
        self.diagnostic: str | None = None
        self._cancelled = Event()

    def cancel(self):
        self._cancelled.set()
        self.requestInterruption()

    def is_cancelled(self) -> bool:
        return self._cancelled.is_set() or self.isInterruptionRequested()

    def run(self):
        if self.is_cancelled():
            return
        thumbnails = ThumbnailService()

        def decode(digest):
            if self.is_cancelled():
                raise FingerprintCancelled()
            if self.record.asset.media_type == "RAW":
                frame = load_rgb(self.record.asset.path, max_side=512)
                if self.is_cancelled():
                    raise FingerprintCancelled()
                with Image.fromarray(frame, "RGB") as image:
                    stream = BytesIO()
                    image.save(stream, format="PNG")
                    return stream.getvalue()
            result = thumbnails.get(
                self.record.asset, size=512, cancel=self,
                decoder_version="live-verified-v1:" + digest,
            )
            self.diagnostic = result.diagnostic
            return result.png

        try:
            fresh, png = verified_source_preview(
                self.record, decode, should_cancel=self.is_cancelled,
            )
            if not self.is_cancelled():
                self.fresh = fresh
                self.png = png if fresh else None
        except FingerprintCancelled:
            self._cancelled.set()
        except (OSError, ValueError, Image.DecompressionBombError) as exc:
            self.diagnostic = "LIVE_PREVIEW_UNAVAILABLE:" + type(exc).__name__
