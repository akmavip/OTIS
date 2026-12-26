"""Central ONNX runtime session construction; CPU is the safe production baseline.

A GPU candidate is explicitly scoped by verification. No process-global GPU flag,
no mixed provider cache or silent session fallback. All current critical model
callers use CPU until model/decision equivalence is established.
"""
from __future__ import annotations
import os

_worker_threads=None

def set_worker_thread_limit(threads):
    global _worker_threads
    _worker_threads=int(threads)

def make_session(path, model_key, options=None, *, provider="CPUExecutionProvider",
                 adapter_index=0, profile_prefix=None):
    import onnxruntime as ort
    options=options if options is not None else ort.SessionOptions()
    if _worker_threads is not None:
        options.intra_op_num_threads=_worker_threads
        options.inter_op_num_threads=_worker_threads
        # v11.20 T6: in a lane the CPU arena only retains memory between
        # photos (~85-90 MB measured); speed is unchanged with it off.
        options.enable_cpu_mem_arena=False
    if os.environ.get("OTIS_ONNX_SPIN_OFF")=="1":
        # Round2 đợt 3: many sessions x lanes may spin-wait; env experiment.
        options.add_session_config_entry("session.intra_op.allow_spinning","0")
        options.add_session_config_entry("session.inter_op.allow_spinning","0")
    if provider=="DmlExecutionProvider":
        options.enable_mem_pattern=False
        options.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
    if profile_prefix is not None:
        options.enable_profiling=True
        options.profile_file_prefix=str(profile_prefix)
    if provider not in ort.get_available_providers():
        raise RuntimeError("PROVIDER_UNAVAILABLE:"+provider)
    providers=["CPUExecutionProvider"]
    if provider!="CPUExecutionProvider":
        providers.insert(0,(provider,{"device_id":int(adapter_index)}))
    session=ort.InferenceSession(path,options,providers=providers)
    if provider!="CPUExecutionProvider" and provider not in session.get_providers():
        raise RuntimeError("PROVIDER_SESSION_FALLBACK:"+provider)
    return session
