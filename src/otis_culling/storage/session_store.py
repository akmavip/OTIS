"""Persist global preferences and the optional legacy review mirror without Qt."""

from __future__ import annotations

import json
import os
import sqlite3
from contextlib import suppress
from pathlib import Path

from ..core import CullingSettings
from ..domain.settings import CullingSettings as DomainSettings
from ..domain.settings import serialize_settings, validate_settings
from ..workflows.settings_projection import worker_settings
from .transactions import atomic_write
from .workflow_catalog import manual_mirror_for_workflow


def default_data_dir() -> Path:
    """Locate the per-user OTIS data folder without creating it."""
    return Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "OTIS_CULLING"


class SessionStore:
    """Local manual decision history; never writes inside the customer image tree."""

    def __init__(self, data_dir: Path | None = None, *, workflow_version: int = 2) -> None:
        if data_dir is None:
            data_dir = default_data_dir()
        self.root = Path(data_dir)
        self.root.mkdir(parents=True, exist_ok=True)

        self.path = manual_mirror_for_workflow(self.root, workflow_version)
        self.settings_path = self.root / "settings.json"
        self.connection: sqlite3.Connection | None = None
        self.data: dict[str, bool] = {}
        if self.path.exists():
            try:
                obj = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(obj, dict):
                    self.data = {str(k): bool(v) for k, v in obj.items()}
            except (ValueError, OSError):
                self.data = {}  # warn in diagnostics, never erase source photos

    def bind_settings(self, db: sqlite3.Connection) -> None:
        """Use the caller’s catalog and import readable legacy preferences once."""
        db.execute(
            "CREATE TABLE IF NOT EXISTS ui_settings (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL)"
        )
        self.connection = db
        # Preserve old JSON as a migration source, never overwrite it on failed migration.
        with atomic_write(db):
            if not db.execute("SELECT 1 FROM ui_settings WHERE id=1").fetchone():
                try:
                    payload = serialize_settings(self._validated_settings())
                except ValueError:
                    # Leave the legacy file authoritative until a compatible reader can migrate it.
                    return
                db.execute(
                    "INSERT INTO ui_settings(id,payload) VALUES(1,?)",
                    (json.dumps(payload, ensure_ascii=False),),
                )

    def _settings_payload(self):
        row = (
            self.connection.execute("SELECT payload FROM ui_settings WHERE id=1").fetchone()
            if self.connection is not None
            else None
        )
        if row is not None:
            return json.loads(row[0])
        try:
            return json.loads(self.settings_path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return {}

    def _validated_settings(self) -> DomainSettings:
        try:
            return validate_settings(self._settings_payload())
        except (OSError, ValueError, TypeError, KeyError, OverflowError) as exc:
            raise ValueError(
                "Không đọc được cài đặt đã lưu hoặc phiên bản không tương thích. "
                "Dữ liệu cũ được giữ nguyên. Hãy kiểm tra trước khi lưu lại."
            ) from exc

    def load_settings(self, *, strict: bool = False) -> CullingSettings:
        """Allow temporary display defaults only when a validated read is optional."""
        try:
            normalized = self._validated_settings()
        except ValueError:
            if strict:
                raise
            return CullingSettings()
        return worker_settings(normalized)

    def save_settings(self, settings: CullingSettings) -> bool:
        """Merge worker fields into a valid payload or reject the write."""

        # A failed read must abort the caller's transaction before any UPSERT.
        raw = serialize_settings(self._validated_settings())
        for name in CullingSettings.__dataclass_fields__:
            value = getattr(settings, name)
            raw[name] = str(value) if isinstance(value, Path) else value
        normalized = validate_settings(raw)
        payload = serialize_settings(normalized)
        if self.connection is not None:
            try:
                self.connection.execute(
                    "INSERT INTO ui_settings(id,payload) VALUES(1,?) "
                    "ON CONFLICT(id) DO UPDATE SET payload=excluded.payload",
                    (json.dumps(payload, ensure_ascii=False),),
                )
            except sqlite3.Error:
                return False
            return True
        temp = self.settings_path.with_suffix(".tmp")
        try:
            with temp.open("w", encoding="utf-8") as stream:
                json.dump(payload, stream, indent=2, ensure_ascii=False)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, self.settings_path)
            return True
        except OSError:
            return False
        finally:
            with suppress(OSError):
                temp.unlink(missing_ok=True)

    def load_override(self, asset_id: str) -> bool | None:
        """Prefer the active review history over the legacy mirror."""
        history = getattr(self, "review_history", None)
        if history is not None:
            return history.current_override(asset_id)
        return self.data.get(asset_id)

    def save_override(self, asset_id: str, value: bool | None) -> None:
        """Update a single mirrored choice."""
        self.save_overrides({asset_id: value})

    def save_overrides(self, changes: dict[str, bool | None]) -> bool:
        """Mirror committed choices without rolling back the authoritative SQLite write."""
        updated = dict(self.data)
        for asset_id, value in changes.items():
            if value is None:
                updated.pop(asset_id, None)
            else:
                updated[asset_id] = bool(value)
        self.data = updated
        self.mirror_warning = None
        temp = self.path.with_suffix(".tmp")
        try:
            with temp.open("w", encoding="utf-8") as stream:
                json.dump(updated, stream, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, self.path)
        except OSError as exc:
            # SQLite review events are committed before the optional legacy
            # JSON mirror; never roll back a user's durable decision for this.
            # record a visible diagnostic and reconstruct the mirror later.
            self.mirror_warning = f"LEGACY_JSON_MIRROR_FAILED:{type(exc).__name__}"
            return False
        finally:
            with suppress(OSError):
                temp.unlink(missing_ok=True)
        return True
