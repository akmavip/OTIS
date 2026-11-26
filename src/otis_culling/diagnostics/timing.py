"""Opt-in timing marks. Set OTIS_CULLING_TIMING_LOG to a file path to record them."""
import json
import os
import time


def mark(event, **values):
    path = os.environ.get("OTIS_CULLING_TIMING_LOG")
    if not path:
        return
    try:
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps({"t": time.time(), "event": event, **values}, ensure_ascii=False) + "\n")
    except OSError:
        pass
