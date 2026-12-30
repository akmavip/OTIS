"""Shared locked-dependency inspection for OTIS Windows builds."""
from __future__ import annotations
from importlib import metadata
import json
from pathlib import Path
import platform
import sys

def read_lock(path: Path) -> dict[str, str]:
    pins = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#") and "==" in line:
            name, version = line.split("==", 1)
            pins[name.strip()] = version.strip()
    return pins

def inspect_environment(lock_path: Path) -> dict:
    pins = read_lock(lock_path)
    missing, mismatched, installed = [], [], {}
    for name, expected in pins.items():
        try:
            actual = metadata.version(name)
        except metadata.PackageNotFoundError:
            missing.append(name)
            continue
        installed[name] = actual
        if actual != expected:
            mismatched.append({"package": name, "expected": expected, "actual": actual})
    cv2_error = None
    try:
        import cv2
        expected_cv2 = ".".join(pins["opencv-contrib-python"].split(".")[:3])
        if cv2.__version__ != expected_cv2:
            cv2_error = {"expected": expected_cv2, "actual": cv2.__version__, "path": str(Path(cv2.__file__).resolve())}
    except (ImportError, KeyError) as exc:
        cv2_error = {"error": str(exc)}
    return {
        "python": platform.python_version(),
        "python_executable": str(Path(sys.executable).resolve()),
        "platform": platform.platform(), "machine": platform.machine(),
        "lock": str(lock_path.resolve()), "required_python": "3.12.10",
        "installed": installed, "missing": missing, "mismatched": mismatched,
        "cv2": cv2_error,
        "ok": (platform.system() == "Windows" and platform.machine().upper() == "AMD64"
               and platform.python_version() == "3.12.10" and not missing
               and not mismatched and cv2_error is None),
    }

def require_environment(lock_path: Path) -> tuple[dict[str, str], dict]:
    report = inspect_environment(lock_path)
    if not report["ok"]:
        raise RuntimeError(json.dumps(report, ensure_ascii=False, indent=2))
    return read_lock(lock_path), report
