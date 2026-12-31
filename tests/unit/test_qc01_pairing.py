from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

from otis_culling.domain.contracts import PhotoAsset, SourceFingerprint
from otis_culling.sources.exif import ExifObservation, inspect_jpeg
from otis_culling.sources.pairing import RawPairer


def _asset(tmp_path, asset_id, root_id, relative_path, media_type, *, when=None, clock=None):
    path = tmp_path / root_id / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(asset_id.encode())
    return PhotoAsset(
        asset_id=asset_id,
        root_id=root_id,
        source_path=path,
        relative_path=relative_path,
        media_type=media_type,
        fingerprint=SourceFingerprint(size_bytes=path.stat().st_size, mtime_ns=1),
        captured_at_utc=when,
        timestamp_confidence="EXIF" if clock else "FALLBACK_MTIME",
        capture_clock=clock,
    )


def _utc_clock(seconds):
    return {"version": 1, "stream": "a" * 64, "kind": "UTC", "seconds": seconds}


def test_qc01_missing_capture_evidence_does_not_create_mtime_conflict(tmp_path):
    jpg = _asset(tmp_path, "jpg", "jpg-root", "event/DSC0001.JPG", "JPG",
                 when=datetime.fromtimestamp(2_000_000_000, timezone.utc))
    raw = _asset(tmp_path, "raw", "raw-root", "event/DSC0001.ARW", "RAW",
                 when=datetime.fromtimestamp(1_000_000_000, timezone.utc))

    report = RawPairer().pair([jpg, raw])

    assert report.conflicts == ()
    assert len(report.families) == 1
    assert report.families[0].status == "PAIRED"


def test_qc01_trusted_utc_mismatch_requires_confirmation_and_never_auto_pairs(tmp_path):
    jpg = _asset(tmp_path, "jpg", "jpg-root", "event/DSC0002.JPG", "JPG",
                 when=datetime.fromtimestamp(1_000_000_000, timezone.utc),
                 clock=_utc_clock(1_000_000_000))
    raw = _asset(tmp_path, "raw", "raw-root", "event/DSC0002.ARW", "RAW",
                 when=datetime.fromtimestamp(1_000_001_000, timezone.utc),
                 clock=_utc_clock(1_000_001_000))

    report = RawPairer().pair([jpg, raw])

    assert any(message.startswith("PAIR_CONFIRMATION_REQUIRED:") for message in report.conflicts)
    assert not any(message.startswith("PAIR_TIME_CONFLICT:") for message in report.conflicts)
    assert len(report.families) == 2
    assert all(family.status == "PAIR_CONFLICT" for family in report.families)


def test_qc01_trusted_utc_close_pair_remains_paired(tmp_path):
    jpg = _asset(tmp_path, "jpg", "jpg-root", "event/DSC0003.JPG", "JPG",
                 when=datetime.fromtimestamp(1_000_000_000, timezone.utc),
                 clock=_utc_clock(1_000_000_000))
    raw = _asset(tmp_path, "raw", "raw-root", "event/DSC0003.ARW", "RAW",
                 when=datetime.fromtimestamp(1_000_000_100, timezone.utc),
                 clock=_utc_clock(1_000_000_100))

    report = RawPairer().pair([jpg, raw])

    assert report.conflicts == ()
    assert len(report.families) == 1
    assert report.families[0].status == "PAIRED"


def test_qc01_jpeg_edit_datetime_is_not_capture_evidence(tmp_path):
    path = tmp_path / "edited.jpg"
    image = Image.new("RGB", (12, 8), "white")
    exif = Image.Exif()
    exif[306] = "2026:10:11 13:45:00"       # DateTime, edit time
    exif[36880] = "+07:00"                  # OffsetTime, also edit time
    image.save(path, exif=exif)

    observation = inspect_jpeg(path, 1_000_000_000)

    assert observation.timestamp_confidence == "FALLBACK_MTIME"
    assert observation.captured_at_utc == datetime.fromtimestamp(1_000_000_000, timezone.utc)
    assert observation.capture_clock is None


def test_qc01_production_pairing_reads_raw_header_only_for_trusted_unique_candidate(
    tmp_path, monkeypatch
):
    from otis_culling.sources import scanner
    from otis_culling.domain.contracts import SourceMode

    jpg = _asset(tmp_path, "jpg", "jpg-root", "event/DSC0004.JPG", "JPG",
                 when=datetime.fromtimestamp(1_000_000_000, timezone.utc),
                 clock=_utc_clock(1_000_000_000))
    raw = _asset(tmp_path, "raw", "raw-root", "event/DSC0004.ARW", "RAW",
                 when=datetime.fromtimestamp(1_000_000_000, timezone.utc))
    calls = []

    def fake_reader(path, fallback_mtime):
        calls.append(path)
        return ExifObservation(
            0, 0, None, datetime.fromtimestamp(1_000_001_000, timezone.utc),
            "EXIF", _utc_clock(1_000_001_000)
        )

    monkeypatch.setattr(scanner, "inspect_raw_capture", fake_reader)
    report = scanner.pair_physical([jpg, raw], SourceMode.JPG_PLUS_RAW)

    assert calls == [raw.source_path]
    assert any(message.startswith("PAIR_CONFIRMATION_REQUIRED:")
               for message in report.pairing.conflicts)
    assert len(report.pairing.families) == 2


def test_qc01_edit_only_jpeg_does_not_trigger_raw_header_read(tmp_path, monkeypatch):
    from otis_culling.sources import scanner
    from otis_culling.domain.contracts import SourceMode

    jpg = _asset(tmp_path, "jpg", "jpg-root", "event/DSC0005.JPG", "JPG",
                 when=datetime.fromtimestamp(1_000_000_000, timezone.utc))
    raw = _asset(tmp_path, "raw", "raw-root", "event/DSC0005.ARW", "RAW",
                 when=datetime.fromtimestamp(1_000_001_000, timezone.utc))
    calls = []
    monkeypatch.setattr(scanner, "inspect_raw_capture",
                        lambda *args: calls.append(args) or (_ for _ in ()).throw(AssertionError()))

    report = scanner.pair_physical([jpg, raw], SourceMode.JPG_PLUS_RAW)

    assert calls == []
    assert len(report.pairing.families) == 1
    assert report.pairing.conflicts == ()

