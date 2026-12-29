"""Immutable inputs and evidence boundaries for one ordinary workflow-3 job."""
from dataclasses import asdict, dataclass
from hashlib import sha256
import json
from pathlib import Path

from ..domain.settings import CullingSettings, serialize_settings, validate_settings
from ..sources.fingerprints import _safe_stat
from ..sources.verification import FAST, saved_roots
from .reclassification_evidence import SourceFamilyScope, source_stat_matches_saved
from .folder_scope import Folder


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return sha256(encode(value).encode()).hexdigest()


def scan_digest(assets):
    """Ordered families, independent of mutable analysis fields and photo bytes."""
    return digest([(a.asset_id, str(a.root), a.media_type, str(a.path),
                    sorted(map(str, a.companions)), a.pair_conflict) for a in assets])


@dataclass(frozen=True)
class Runtime:
    app: str
    build: str
    models: str
    provider: str

    @classmethod
    def from_health(cls, entries):
        """Same identity for probed and hash-only reports, no raw model paths in J."""
        from .. import __version__
        from ..diagnostics.timing import build_identity
        from ..models import bundled
        from ..models.pilot_assets import configured_group_mode
        import sys

        build = build_identity()["build_commit"]
        if build == "UNKNOWN" or not entries:
            raise ValueError("QUEUE_RUNTIME_REQUIRED")
        # Hash-only reports omit providers. Reject a probed production
        # adapter that no longer uses the approved CPU execution path.
        for entry in entries:
            provider = entry.get("provider")
            expected = {"face": "CPU", "yunet": "OpenCV CPU", "pose": "MediaPipe CPU",
                        "hand": "MediaPipe CPU", "pca": "NumPy CPU"}.get(entry["name"], "CPUExecutionProvider")
            if provider and provider != expected:
                raise ValueError("QUEUE_RUNTIME_REQUIRED")
        def model_identity(entry):
            path = entry["path"]
            # One-file extraction changes directories on every launch. Only
            # the pinned embedded asset has a build-relative identity.
            if (hasattr(sys, "_MEIPASS") and entry["name"] == "face"
                    and entry["sha256"] == bundled.FACE_SHA256
                    and Path(path) == bundled.bundled_face_candidate()):
                path = "bundled://assets/models/face_landmarker.task"
            return entry["name"], path, entry["sha256"]

        models = sorted(map(model_identity, entries))
        return cls(__version__, build, digest((configured_group_mode(), models)), "CPUExecutionProvider")

    def __post_init__(self):
        if not all(isinstance(v, str) and v.strip() for v in asdict(self).values()):
            raise ValueError("QUEUE_RUNTIME_REQUIRED")


@dataclass(frozen=True)
class Snapshot:
    """Only canonical JSON crosses a thread/attempt. Each read returns a fresh Gu."""
    payload: str
    checksum: str

    @classmethod
    def freeze(cls, root, settings, runtime, *, auto, max_resources):
        values = serialize_settings(validate_settings(asdict(settings)))
        spec = dict(version=1, root=asdict(Folder.inspect(root)), settings=values,
                    evidence="sha256" if settings.verify_images else FAST,
                    runtime=asdict(runtime), auto=auto, max_resources=max_resources)
        snapshot = cls(encode(spec), digest(spec))
        snapshot.open(runtime)
        return snapshot

    def open(self, runtime):
        spec = json.loads(self.payload)
        if (set(spec) != {"version", "root", "settings", "evidence", "runtime", "auto", "max_resources"}
                or type(spec["version"]) is not int or spec["version"] != 1
                or type(spec["auto"]) is not bool or type(spec["max_resources"]) is not bool
                or digest(spec) != self.checksum or encode(spec) != self.payload
                or spec["runtime"] != asdict(runtime)):
            raise ValueError("QUEUE_INCOMPATIBLE_SNAPSHOT")
        settings = validate_settings(spec["settings"])
        if (settings.workflow_version != 3 or not settings.decision_policy
                or encode(serialize_settings(settings)) != encode(spec["settings"])
                or spec["evidence"] != ("sha256" if settings.verify_images else FAST)):
            raise ValueError("QUEUE_INVALID_SETTINGS")
        root = self._folder(spec)
        root.check()
        return JobInputs(root, settings, spec["auto"], spec["max_resources"])

    def folder(self):
        spec = json.loads(self.payload)
        if digest(spec) != self.checksum:
            raise ValueError("QUEUE_CORRUPT_SNAPSHOT")
        return self._folder(spec)

    @staticmethod
    def _folder(spec):
        root = spec["root"]
        folder = Folder(root["path"], tuple(map(tuple, root["lineage"])))
        if encode(asdict(folder)) != encode(root) or not folder.lineage:
            raise ValueError("QUEUE_INVALID_ROOT")
        return folder


@dataclass(frozen=True)
class JobInputs:
    folder: Folder
    settings: CullingSettings
    auto: bool
    max_resources: bool

    def worker_settings(self):
        # The direct worker uses core.CullingSettings. Extra domain defaults
        # would change AnalysisCheckpointStore's asdict-based settings key.
        from ..core import CullingSettings as WorkerSettings
        values = serialize_settings(self.settings)
        values["destination_root"] = self.settings.destination_root
        return WorkerSettings(**{key: values[key] for key in WorkerSettings.__dataclass_fields__})

    @property
    def roots(self):
        path = Path(self.folder.path)
        return (None, path) if self.settings.source_mode == "RAW_ONLY" else (path, None)

    def manifest(self, records):
        """Bind the ordered final scan to its measured families, never to decisions."""
        if not records or all(r.status == "UNREADABLE" or not r.asset.is_readable for r in records):
            raise ValueError("QUEUE_NO_READABLE_PHOTOS")
        expected = () if self.settings.verify_images else tuple(str(p) if p else None for p in self.roots)
        ids, names, families = set(), set(), []
        root = Path(self.folder.path)
        for row in records:
            asset = row.asset
            paths = [str(asset.path), *sorted(map(str, asset.companions))]
            fingerprints = row.source_fingerprints
            if (not asset.asset_id or asset.asset_id in ids or asset.asset_id != row.decision.asset_id
                    or row.workflow_version not in (None, 3) or asset.preview_roots
                    or tuple(asset.fast_roots) != expected or saved_roots(fingerprints) != expected
                    or set(paths) != fingerprints.keys() or len(set(paths)) != len(paths)
                    or names.intersection(paths) or asset.root != root
                    or any(not Path(p).is_relative_to(root) or ".." in Path(p).parts for p in paths)):
                raise ValueError("QUEUE_INVALID_FAMILY")
            identities = []
            if expected:
                # Fast fingerprints already bind volume, file and root IDs.
                if not source_stat_matches_saved(row):
                    raise ValueError("QUEUE_SOURCE_CHANGED")
            else:
                # Keep the stream's SHA schedule, but fence a replacement
                # retaining both size and timestamp across queue attempts.
                for path in paths:
                    fp = fingerprints[path]
                    info = _safe_stat(Path(path))
                    sha = fp.get("sha256")
                    if (not info.st_dev or not info.st_ino or not isinstance(sha, str)
                            or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha)
                            or (info.st_size, info.st_mtime_ns) != (fp.get("size_bytes"), fp.get("mtime_ns"))):
                        raise ValueError("QUEUE_SOURCE_CHANGED")
                    identities.append((info.st_dev, info.st_ino))
            ids.add(asset.asset_id)
            names.update(paths)
            families.append((asset.asset_id, asset.pair_conflict, paths, fingerprints, identities))
        return digest(families)

    def verify(self, records, manifest, cancel):
        # Reuse the stream's final evidence. Do not add an extra content hash
        # pass for ON or treat fast metadata as a content comparison.
        scope = SourceFamilyScope(*self.roots, self.settings.source_mode, self.settings.recursive_scan)
        if not scope.matches_all(records, cancel=cancel) or self.manifest(records) != manifest:
            raise ValueError("QUEUE_SOURCE_CHANGED")
