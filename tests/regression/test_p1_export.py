"""Compare gallery and COPY at the saved snapshot boundary, using a generated JPEG."""

from contextlib import closing
from pathlib import Path

import pytest
from PIL import Image

from otis_culling.core import PhotoAsset, PhotoDecision
from otis_culling.desktop.review_filters import indexed_photo, select_export_records
from otis_culling.engine import PhotoAnalysis
from otis_culling.sources.fingerprints import capture_source_fingerprints
from otis_culling.storage.session_catalog import SessionCatalog
from otis_culling.storage.workflow_catalog import catalog_for_workflow


def _reopen(tmp_path: Path, version: int | None, action: str | None, auto_keep: bool = True):
    root = tmp_path / "source"
    root.mkdir()
    path = root / "sample.jpg"
    Image.new("RGB", (8, 8)).save(path)
    quality = {"policy_result": {"action": action, "winning": "BLUR"}} if action else {}
    record = PhotoAnalysis(
        PhotoAsset("sample", path, root, path.name),
        PhotoDecision("sample", auto_keep=auto_keep),
        quality_evidence=quality,
        workflow_version=version,
        source_fingerprints=capture_source_fingerprints([path]),
    )
    catalog = SessionCatalog(catalog_for_workflow(tmp_path, 2))
    with closing(catalog.connection):
        entry = catalog.record_run(root, None, source_mode="JPG_PLUS_RAW", records=[record])
    imported = SessionCatalog(catalog_for_workflow(tmp_path, 3))
    with closing(imported.connection):
        _, rows, _ = imported.load_run_snapshot(entry.run_id)
    assert rows[0].source_fingerprints == record.source_fingerprints
    return rows


@pytest.mark.parametrize(
    ("action", "auto_keep"), [("review", True), ("reject", True), ("keep", False)]
)
def test_conflicting_import_cannot_enter_copy(tmp_path, action, auto_keep):
    rows = _reopen(tmp_path, 2, action, auto_keep)
    assert indexed_photo(rows[0]).category == action.upper()
    for keep in (True, False):
        with pytest.raises(ValueError, match="không khớp"):
            select_export_records(rows, keep=keep)


@pytest.mark.parametrize(
    ("version", "action", "expected"),
    [
        (2, None, "KEEP"),
        (2, "keep", "KEEP"),
        (3, "keep", "KEEP"),
        (3, "review", "REVIEW"),
        (None, "review", "REVIEW"),
        (None, "reject", "REJECT"),
    ],
)
def test_consistent_history_remains_exportable(tmp_path, version, action, expected):
    rows = _reopen(tmp_path, version, action)
    assert indexed_photo(rows[0]).category == expected
    for keep, category in ((True, "KEEP"), (False, "REJECT")):
        assert select_export_records(rows, keep=keep) == (
            list(rows) if category == expected else []
        )
