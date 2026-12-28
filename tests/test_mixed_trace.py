"""Exercise both writers against a single run log."""
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from otis_culling.diagnostics import timing
from otis_culling.diagnostics.shoot_trace_v3 import RunTraceV3


def test_mixed_jsonl(tmp_path):
    path = tmp_path / "mixed.jsonl"
    trace = RunTraceV3("mixed", 1, path)
    start = Barrier(2, timeout=10)

    def write(stage):
        with timing.run_log(path):
            start.wait()
            for i in range(400):
                if stage:
                    assert trace.emit("ASSET_STAGE_TIMING", ordinal=i, analysis_pass="initial")
                else:
                    timing.mark("PLAN", ordinal=i, payload="x" * 1000)

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(write, (True, False)))
    lines = path.read_bytes().splitlines()
    assert len(lines) == 800
    assert {(e["event"], e["ordinal"]) for e in map(json.loads, lines)} == {
        (event, i) for event in ("PLAN", "ASSET_STAGE_TIMING") for i in range(400)
    }
