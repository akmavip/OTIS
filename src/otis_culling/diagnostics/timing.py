"""Opt-in timing marks. Set OTIS_CULLING_TIMING_LOG to a file path to record them."""
import json
import os
import time
from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps

_run_path = ContextVar("otis_timing_path", default=None)

@contextmanager
def run_log(path):
    token = _run_path.set(path)
    try:
        yield
    finally:
        _run_path.reset(token)

def current_log_path():
    return _run_path.get()

def measure_call(stage, fn, *args, **kwargs):
    if not (_run_path.get() or os.environ.get("OTIS_CULLING_TIMING_LOG")):
        return fn(*args, **kwargs)
    start=time.perf_counter()
    try:
        return fn(*args, **kwargs)
    finally:
        mark(stage, elapsed_ms=round((time.perf_counter()-start)*1000,3))

def timed(stage):
    def decorate(fn):
        @wraps(fn)
        def call(*args, **kwargs):
            return measure_call(stage, fn, *args, **kwargs)
        return call
    return decorate


def mark(event, **values):
    path = _run_path.get() or os.environ.get("OTIS_CULLING_TIMING_LOG")
    if not path:
        return
    try:
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps({"t": time.time(), "event": event, **values}, ensure_ascii=False) + "\n")
    except OSError:
        pass
