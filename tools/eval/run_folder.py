"""Headless run of the app on one folder; records the outcome of every photo.

Usage: python tools/eval/run_folder.py <image_folder> <result.json>
"""
import json
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

OUTCOMES = {"keep": "KEEP", "review": "REVIEW", "reject": "REJECT"}


def row_for(record) -> dict:
    from otis_culling.core import disposition
    from otis_culling.desktop.review_filters import primary_reason

    rel = record.quality_evidence.get("burst_v3", {})
    observations = record.face_evidence.get("face_observations", []) if record.face_evidence else []
    return dict(
        file=record.asset.relative_path,
        outcome=OUTCOMES.get(disposition(record), "TECH"),
        reason=primary_reason(record),
        issues=sorted(record.decision.issues),
        set_id=rel.get("set_id"),
        representative=rel.get("representative_name") or "",
        state=rel.get("state") or "",
        captured_at=record.asset.captured_at,
        faces=len(observations),
        faces_no_eyes=sum(1 for f in observations if f.get("measurement") == "DETECTION_ONLY"),
    )


def main(argv=None) -> None:
    from PySide6.QtWidgets import QApplication
    from otis_culling.app import MainWindow

    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 2:
        raise SystemExit("usage: run_folder.py <image_folder> <result.json>")
    folder, output = Path(args[0]), Path(args[1])
    if output.resolve().is_relative_to(folder.resolve()):
        raise SystemExit("Refusing to write the result inside the image folder")
    import os
    os.environ["OTIS_CULLING_TIMING_LOG"] = str(output.with_suffix(".timing.log"))
    application = QApplication([])
    with tempfile.TemporaryDirectory(prefix="otis-eval-") as tmp:
        window = MainWindow(Path(tmp), workflow_version=3)
        window.show()
        start = time.perf_counter()
        window.set_source_folder(folder)
        window.start_analysis()
        while not window.analysis_finished:
            application.processEvents()
            if window.last_error or time.perf_counter() - start > 2400:
                raise RuntimeError(window.last_error or "Folder analysis timed out")
            time.sleep(0.012)
        seconds = time.perf_counter() - start
        rows = [row_for(item) for item in window.model.analyses]
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(dict(folder=str(folder), seconds=seconds, rows=rows),
                                     ensure_ascii=False, indent=1), encoding="utf-8")
        window.close()
        application.processEvents()
    print(f"{len(rows)} rows in {seconds:.1f}s -> {output}")


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    main()
