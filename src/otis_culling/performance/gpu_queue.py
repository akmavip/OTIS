"""One-session DirectML parser queue with fail-closed CPU recovery."""
from __future__ import annotations

from collections import deque
import json
from pathlib import Path
from queue import Empty
from threading import Lock
import os
from time import monotonic

import numpy as np


class GpuQueueFallback(RuntimeError):
    """The shared GPU service is unavailable for this and later requests."""


def _adapter(index):
    try:
        from .perf_probe import dxgi_adapters
        return next((a for a in dxgi_adapters() if a["index"] == index), {})
    except Exception:
        return {}


def _serve(requests, replies, ready, stop, model_path, adapter_index, thread_limit,
           stats_path=None, peak=None):
    session = None
    disabled = False
    gpu_calls = 0
    fallback_count = 0
    max_queue_depth = 0
    try:
        from .session_factory import make_session, set_worker_thread_limit
        from ..models.face_parsing import MODEL_SHA256, MODEL_SIZE
        from hashlib import sha256

        data = open(os.fspath(model_path), "rb").read(MODEL_SIZE + 1)
        if len(data) != MODEL_SIZE or sha256(data).hexdigest() != MODEL_SHA256:
            raise RuntimeError("MODEL_DIGEST_MISMATCH")
        set_worker_thread_limit(thread_limit)
        session = make_session(data, "parser", provider="DmlExecutionProvider",
                               adapter_index=adapter_index)
        session.disable_fallback()
        input_name = session.get_inputs()[0].name
        output_name = session.get_outputs()[0].name
        ready.put(("ready", _adapter(adapter_index).get("name")))
        next_sample = 0.
        while not stop.is_set():
            try:
                slot, raw = requests.get(timeout=.1)
            except Empty:
                continue
            try:
                max_queue_depth = max(max_queue_depth, int(requests.qsize()))
            except Exception:
                pass
            if disabled:
                replies[slot].put(("fallback", "GPU_LATCHED"))
                continue
            try:
                array = np.frombuffer(raw, dtype=np.float32).reshape(1, 256, 256, 3)
                values = np.asarray(session.run([output_name], {input_name: array})[0])
                if (values.shape != (1, 256, 256, 6)
                        or values.dtype != np.float32 or not np.isfinite(values).all()):
                    raise RuntimeError("GPU_OUTPUT_SCHEMA")
                replies[slot].put(("ok", values.tobytes()))
                gpu_calls += 1
            except Exception as exc:
                disabled = True
                fallback_count += 1
                replies[slot].put(("fallback", f"{type(exc).__name__}:{exc}"[:400]))
            # DXGI returns usage for the calling process. Sample here, never
            # from the desktop or calibration worker.
            if peak is not None and monotonic() >= next_sample:
                next_sample = monotonic() + 1
                usage = (_adapter(adapter_index).get("local_memory") or {}).get("current_usage")
                if isinstance(usage, int) and usage > peak.value:
                    peak.value = usage
    except Exception as exc:
        try:
            ready.put(("failed", f"{type(exc).__name__}:{exc}"[:400]))
        except Exception:
            pass
    finally:
        if stats_path:
            try:
                Path(stats_path).write_text(json.dumps({
                    "gpu_calls": gpu_calls,
                    "fallbacks": fallback_count,
                    "max_queue_depth": max_queue_depth,
                    "disabled": disabled,
                }, sort_keys=True), encoding="utf-8")
            except Exception:
                pass


class GpuParserQueueClient:
    """Pickleable client owned by one analysis lane."""

    def __init__(self, requests, reply, slot, timeout=30.0, failed=None):
        self.requests = requests
        self.reply = reply
        self.slot = slot
        self.timeout = float(timeout)
        self.disabled = False
        self.failed = failed

    def _disable(self):
        self.disabled = True
        if self.failed is not None:
            self.failed.value = True

    def run(self, inputs):
        if self.disabled or (self.failed is not None and self.failed.value):
            raise GpuQueueFallback("GPU_LATCHED")
        try:
            array = np.asarray(inputs["input_29"], dtype=np.float32)
            if array.shape != (1, 256, 256, 3):
                raise ValueError("GPU_INPUT_SCHEMA")
            self.requests.put((self.slot, array.tobytes()), timeout=self.timeout)
            kind, payload = self.reply.get(timeout=self.timeout)
            if kind != "ok":
                self._disable()
                raise GpuQueueFallback(str(payload))
            values = np.frombuffer(payload, dtype=np.float32).reshape(1, 256, 256, 6)
            return [values]
        except GpuQueueFallback:
            raise
        except Exception as exc:
            self._disable()
            raise GpuQueueFallback(f"GPU_TRANSPORT:{type(exc).__name__}") from exc


class GpuParserQueue:
    """Parent-side owner for one DirectML session and bounded request queue."""

    def __init__(self, ctx, model_path, *, adapter_index=0, queue_size=8,
                 max_slots=16, thread_limit=2):
        self.ctx = ctx
        self.requests = ctx.Queue(maxsize=int(queue_size))
        self.replies = [ctx.Queue(maxsize=1) for _ in range(int(max_slots))]
        self.ready = ctx.Queue(maxsize=1)
        self.peak_vram = ctx.RawValue("q", -1)
        # Prevent a replacement lane consuming a late reply after a timeout.
        self.failed = ctx.RawValue("b", False)
        self.stop = ctx.Event()
        self._slots = deque(range(int(max_slots)))
        self._lock = Lock()
        self.process = ctx.Process(
            target=_serve,
            args=(self.requests, self.replies, self.ready, self.stop,
                  str(model_path), int(adapter_index), int(thread_limit),
                  os.environ.get("OTIS_GPU_QUEUE_STATS"), self.peak_vram),
            name="OTIS DirectML parser queue", daemon=True,
        )
        self.process.start()
        try:
            kind, detail = self.ready.get(timeout=45)
        except Exception:
            self.close()
            raise RuntimeError("GPU_QUEUE_START_TIMEOUT")
        if kind != "ready":
            self.close()
            raise RuntimeError(f"GPU_QUEUE_START_FAILED:{detail}")
        self.adapter_name = detail

    def acquire(self):
        with self._lock:
            if not self._slots:
                return None
            slot = self._slots.popleft()
        return GpuParserQueueClient(self.requests, self.replies[slot], slot, failed=self.failed)

    def release(self, client):
        if client is None:
            return
        with self._lock:
            if client.slot not in self._slots:
                self._slots.append(client.slot)

    def close(self):
        if getattr(self, "stop", None) is not None:
            self.stop.set()
        process = getattr(self, "process", None)
        if process is not None:
            process.join(3)
            if process.is_alive():
                process.terminate()
                process.join(2)
            if process.is_alive():
                process.kill()
                process.join(2)
            process.close()
        for queue in [self.ready, self.requests, *self.replies]:
            try:
                queue.close()
                queue.join_thread()
            except Exception:
                pass
