from __future__ import annotations

from queue import Queue
import threading

import numpy as np
import pytest

from otis_culling.models.face_parsing import FaceParser
from otis_culling.performance.gpu_queue import (
    GpuParserQueueClient,
    GpuQueueFallback,
)


def _tensor():
    return {"input_29": np.zeros((1, 256, 256, 3), dtype=np.float32)}


def test_gpu_default_and_saved_cpu_override_reach_queue_worker():
    from otis_culling.core import CullingSettings
    from otis_culling.domain.settings import validate_settings
    from otis_culling.workflows.folder_queue import Folder, JobInputs

    assert CullingSettings().use_gpu is True
    for payload, expected in (({}, True), ({"use_gpu": False}, False)):
        settings = validate_settings(payload)
        job = JobInputs(Folder("fixture", ()), settings, auto=True, max_resources=True)
        assert job.worker_settings().use_gpu is expected


def test_gpu_client_roundtrip_preserves_schema():
    requests, replies = Queue(), Queue()
    client = GpuParserQueueClient(requests, replies, slot=2, timeout=1)
    expected = np.ones((1, 256, 256, 6), dtype=np.float32)

    def serve():
        slot, raw = requests.get(timeout=1)
        assert slot == 2
        assert len(raw) == 1 * 256 * 256 * 3 * 4
        replies.put(("ok", expected.tobytes()))

    thread = threading.Thread(target=serve)
    thread.start()
    got = client.run(_tensor())
    thread.join(timeout=1)
    assert len(got) == 1
    assert got[0].shape == expected.shape
    assert np.array_equal(got[0], expected)
    assert not client.disabled


def test_gpu_client_latches_after_service_fallback():
    requests, replies = Queue(), Queue()
    client = GpuParserQueueClient(requests, replies, slot=0, timeout=.1)
    replies.put(("fallback", "DML_FAILURE"))
    with pytest.raises(GpuQueueFallback):
        client.run(_tensor())
    assert client.disabled
    requests.get_nowait()
    with pytest.raises(GpuQueueFallback):
        client.run(_tensor())


def test_face_parser_switches_to_cpu_after_gpu_latch():
    class FailingClient:
        def run(self, inputs):
            raise GpuQueueFallback("DML_FAILURE")

    class CpuSession:
        def run(self, names, inputs):
            return [np.zeros((1, 256, 256, 6), dtype=np.float32)]

    parser = FaceParser(gpu_client=FailingClient())
    parser._ensure_cpu_session = lambda: CpuSession()
    output = parser._run(_tensor())
    assert output[0].shape == (1, 256, 256, 6)
    assert parser.gpu_disabled
