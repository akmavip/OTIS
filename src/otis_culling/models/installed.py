"""Locate the runtime model files for each supported layout.

Every model the analysis needs at runtime lives in one ``models`` folder:

* source checkout and its dist builds: ``<repository root>/models``
* portable handoff: ``<folder containing OTIS_CULLING.exe>/models``

The location is always derived from where the program runs, never from a
recorded absolute path, so the whole folder can be copied or cloned anywhere.
``OTIS_CULLING_MODELS`` may point to another folder for development or tests.
"""
from __future__ import annotations

import os
from pathlib import Path
import sys

MODELS_ENV = "OTIS_CULLING_MODELS"


def model_directory() -> Path:
    override = os.environ.get(MODELS_ENV)
    if override:
        return Path(override).resolve()
    if getattr(sys, "frozen", False):
        executable_dir = Path(sys.executable).resolve().parent
        if (executable_dir.name.casefold() == "candidate"
                and (executable_dir.parent / "RUN_CANDIDATE_ISOLATED.cmd").is_file()):
            return executable_dir / "models"
        for directory in (executable_dir, *executable_dir.parents):
            if directory.name.casefold() == "dist":
                checkout = directory.parent
                if ((checkout / "pyproject.toml").is_file()
                        and (checkout / "src/otis_culling/models/installed.py").is_file()):
                    return checkout / "models"
        return executable_dir / "models"
    return Path(__file__).resolve().parents[3] / "models"


def file_identity(path: Path | None):
    """Canonical location and file state for worker and checkpoint reuse."""
    if path is None:
        return None
    name = os.path.normcase(str(path))
    try:
        info = path.stat()
        return name, info.st_size, info.st_mtime_ns
    except OSError:
        return name, None, None
