"""Run-local counters for face crops. Calibration and frame masks are excluded."""
from __future__ import annotations

from threading import Lock


class ParserActivity:
    def __init__(self, requested):
        self.requested = requested
        self.adapter = None
        self.failure = None
        self._peak = None
        self._workers = []
        self._lock = Lock()

    def new_counters(self, ctx):
        # One writer per child, even when a lane is replaced. Never make a
        # cancelled native process responsible for releasing a shared lock.
        counters = ctx.RawArray("Q", 3)  # DirectML, CPU, CPU after GPU failure
        with self._lock:
            self._workers.append(counters)
        return counters

    def ready(self, adapter, peak):
        self._peak = peak
        self.adapter = adapter or "GPU"

    def snapshot(self):
        with self._lock:
            rows = [worker[:] for worker in self._workers]
        gpu, cpu, fallback = (sum(r[i] for r in rows) for i in range(3))
        peak = self._peak.value if self._peak is not None else -1
        if self.failure == "STARTUP":
            fallback = cpu
        status = "IDLE"
        if fallback or self.failure:
            status = "FALLBACK"
        elif gpu:
            status = "MIXED" if cpu else "GPU"
        elif cpu:
            status = "CPU"
        return dict(status=status, requested_gpu=self.requested, adapter=self.adapter,
                    gpu_calls=gpu, cpu_calls=cpu, fallback_calls=fallback,
                    failure=self.failure or ("INFERENCE" if fallback else None),
                    peak_vram_bytes=peak if peak >= 0 else None)

    def label(self, row=None):
        row = row or self.snapshot()
        if row["status"] == "FALLBACK":
            if row["failure"] == "POOL":
                return "CPU · Chuyển sang xử lý tuần tự"
            if row["failure"] == "STARTUP":
                return "CPU · Không khởi động được GPU"
            return "GPU lỗi · Đã chuyển sang CPU"
        if row["gpu_calls"]:
            prefix = "GPU + CPU" if row["cpu_calls"] else "GPU"
            name = "" if self.adapter == "GPU" else f" · {self.adapter}"
            return f"{prefix}{name} · DirectML"
        if row["cpu_calls"]:
            return "CPU"
        if not self.requested:
            return "Chế độ CPU"
        return "Chưa có lượt phân vùng mặt"
