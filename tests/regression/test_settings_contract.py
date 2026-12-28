"""Check the saved settings boundary using synthetic inputs only."""

import json
import unittest
from dataclasses import asdict
from pathlib import Path

from otis_culling.core import CullingSettings as WorkerSettings
from otis_culling.domain.settings import (
    SettingsValidationError,
    serialize_settings,
    validate_settings,
)
from otis_culling.workflows.folder_queue import JobInputs
from otis_culling.workflows.folder_scope import Folder

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "settings_legacy.json"


class SettingsContractTests(unittest.TestCase):
    """Exercise older inputs and the queue-to-worker settings projection."""

    def test_old_snapshot_is_readable(self) -> None:
        raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
        saved = validate_settings(raw)
        self.assertIs(saved.verify_images, True)
        encoded = serialize_settings(saved)
        self.assertEqual({key: encoded[key] for key in raw}, raw)
        self.assertEqual(validate_settings(encoded), saved)

    def test_worker_settings_keep_the_same_fields_and_values(self) -> None:
        for verify in (True, False):
            with self.subTest(verify=verify):
                settings = validate_settings(
                    {
                        "workflow_version": 3,
                        "verify_images": verify,
                        "source_mode": "RAW_ONLY",
                        "keep_percent": 40,
                        "recursive_scan": False,
                    }
                )
                job = JobInputs(Folder("synthetic", ()), settings, auto=True, max_resources=False)
                expected = WorkerSettings(
                    workflow_version=3,
                    verify_images=verify,
                    source_mode="RAW_ONLY",
                    keep_percent=40,
                    recursive_scan=False,
                )
                self.assertEqual(asdict(job.worker_settings()), asdict(expected))

    def test_invalid_settings_fail_closed(self) -> None:
        for raw in ({"verify_images": "false"}, {"schema_version": 999}, {"unknown": True}):
            with self.subTest(raw=raw), self.assertRaises(SettingsValidationError):
                validate_settings(raw)

    def test_shared_projection_preserves_worker_key_and_paths(self) -> None:
        from otis_culling.workflows.settings_projection import worker_settings

        for verify in (True, False):
            settings = validate_settings(
                {
                    "workflow_version": 3,
                    "verify_images": verify,
                    "source_mode": "RAW_ONLY",
                    "keep_percent": 70,
                    "worker_count": 8,
                    "destination_root": FIXTURE.parent,
                    "recursive_scan": False,
                    "learn_preferences": False,
                }
            )
            direct = worker_settings(settings)
            job = JobInputs(Folder("sample", ()), settings, auto=False, max_resources=False)
            self.assertEqual(asdict(direct), asdict(job.worker_settings()))
            self.assertEqual(direct.destination_root, FIXTURE.parent)
            self.assertEqual(direct.keep_percent, 70)
            self.assertEqual(direct.verify_images, verify)
            self.assertNotIn("worker_count", asdict(direct))
            self.assertIs(type(job.worker_settings().source_mode), str)
            self.assertIs(direct.source_mode, settings.source_mode)
