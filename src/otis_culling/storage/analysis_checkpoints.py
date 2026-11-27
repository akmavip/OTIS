"""Private, durable per-asset metrics for an explicitly requested analysis retry."""
from __future__ import annotations
from dataclasses import asdict
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3

from .. import __version__
from ..core import PhotoAsset, PhotoDecision
from ..engine import PhotoAnalysis

_RETRY_PREFIXES = (
    "FACE_MODEL_ERROR", "MODEL_WORKER_", "MODEL_PROVIDER_UNAVAILABLE",
    "VARIANT_MODEL_UNAVAILABLE", "VARIANT_EVIDENCE_FAILED", "MODEL_EMBEDDING_FAILED",
    "MODEL_UNAVAILABLE", "IMAGE_READ_FAILED", "METRICS_CACHE_STALE_REANALYZE",
)


def retryable_analysis(record: PhotoAnalysis) -> bool:
    return (record.status in {"FAILED", "UNREADABLE", "UNSUPPORTED"}
            or record.eye_status == "UNAVAILABLE") or any(
        message.startswith(_RETRY_PREFIXES) for message in record.diagnostics
    )


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False,
                      separators=(",", ":"))


def _encode(record):
    data = asdict(record)
    # Previews use the bounded thumbnail cache; never duplicate photo bytes here.
    data.pop("thumbnail_png")
    data["phash"] = record.phash.hex() if record.phash is not None else None
    data["asset"]["path"] = str(record.asset.path)
    data["asset"]["root"] = str(record.asset.root)
    data["asset"]["companions"] = [str(path) for path in record.asset.companions]
    data["decision"]["issues"] = sorted(record.decision.issues)
    return _json(data)


def _decode(payload):
    data = json.loads(payload)
    asset = data.pop("asset")
    asset["path"], asset["root"] = Path(asset["path"]), Path(asset["root"])
    asset["companions"] = tuple(Path(path) for path in asset["companions"])
    decision = data.pop("decision")
    decision["issues"] = set(decision["issues"])
    encoded_hash = data["phash"]
    data["phash"] = bytes.fromhex(encoded_hash) if encoded_hash is not None else None
    if data["phash"] is not None and len(data["phash"]) != 32:
        raise ValueError("PHASH256_LENGTH_MISMATCH")
    if data["color_signature"] is not None:
        data["color_signature"] = tuple(data["color_signature"])
    return PhotoAnalysis(PhotoAsset(**asset), PhotoDecision(**decision), **data)


class AnalysisCheckpointStore:
    """A connection owned by its calling worker, never a shared GUI connection."""
    def __init__(self, path: Path, source_root, raw_root, settings, provider_id: str):
        path = Path(path).resolve()
        roots = [Path(root).resolve() if root is not None else None
                 for root in (source_root, raw_root)]
        if any(root is not None and path.is_relative_to(root) for root in roots):
            raise ValueError("CHECKPOINT_INSIDE_SOURCE")
        root_key = sha256(_json([os.path.normcase(str(root)) if root else None
                                for root in roots]).encode()).hexdigest()
        analysis_settings = asdict(settings)
        for key in ("destination_root", "output_keep_template", "output_reject_template",
                    "transfer_mode", "learn_preferences"):
            analysis_settings.pop(key, None)
        # An app version alone cannot identify legacy hash preprocessing. A new
        # algorithm namespace invalidates old metrics before any grouping/retry.
        context = {"schema": "otis-v2-face-group-rank-3", "app_version": __version__, "roots": root_key,
                   "phash_algorithm": "phash256-dct64x64-16x16-little-v1",
                   "settings": analysis_settings, "provider": provider_id}
        if getattr(settings, "workflow_version", 2) >= 3:
            from ..models.body_edge_mask import VERSION as BODY_EDGE_MASK_VERSION
            from ..models.variant_landmarks import model_identity
            context["variant_model"] = model_identity()
            context["body_edge_mask_version"] = BODY_EDGE_MASK_VERSION
            from ..models.face_parsing import model_fingerprint, model_path
            from ..models.installed import file_identity
            from ..models.pilot_assets import pilot_identity
            parser_path = model_path()
            context["face_parser"] = file_identity(parser_path), model_fingerprint(parser_path)
            context["pilot_models"] = pilot_identity()
        self.key = sha256(_json(context).encode()).hexdigest()
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path, isolation_level=None, timeout=5)
        self.connection.execute("PRAGMA journal_mode=WAL")
        self.connection.execute("PRAGMA synchronous=FULL")
        self.connection.execute("PRAGMA busy_timeout=5000")
        self.connection.execute("""CREATE TABLE IF NOT EXISTS checkpoint_contexts(
            root_key TEXT PRIMARY KEY, analysis_key TEXT NOT NULL)""")
        self.connection.execute("""CREATE TABLE IF NOT EXISTS analysis_checkpoints(
            analysis_key TEXT NOT NULL, asset_id TEXT NOT NULL, payload_json TEXT NOT NULL,
            payload_sha256 TEXT NOT NULL, PRIMARY KEY(analysis_key, asset_id))""")
        self.connection.execute("""CREATE TABLE IF NOT EXISTS group_vectors(
            source_sha TEXT, model TEXT, vector BLOB NOT NULL, PRIMARY KEY(source_sha,model))""")
        self.connection.execute("BEGIN IMMEDIATE")
        try:
            old = self.connection.execute(
                "SELECT analysis_key FROM checkpoint_contexts WHERE root_key=?", (root_key,)
            ).fetchone()
            if old is not None and old[0] != self.key:
                self.connection.execute("DELETE FROM analysis_checkpoints WHERE analysis_key=?", old)
            self.connection.execute(
                "INSERT OR REPLACE INTO checkpoint_contexts VALUES (?,?)", (root_key, self.key))
            self.connection.commit()
        except Exception:
            self.connection.rollback()
            self.connection.close()
            raise

    def get(self, asset_id):
        row = self.connection.execute(
            "SELECT payload_json,payload_sha256 FROM analysis_checkpoints "
            "WHERE analysis_key=? AND asset_id=?", (self.key, asset_id)).fetchone()
        if row is None or sha256(row[0].encode()).hexdigest() != row[1]:
            return None
        try:
            result = _decode(row[0])
            return result if result.asset.asset_id == asset_id else None
        except (ValueError, TypeError, KeyError):
            return None

    def put(self, record):
        payload = _encode(record)
        self.connection.execute(
            "INSERT OR REPLACE INTO analysis_checkpoints VALUES (?,?,?,?)",
            (self.key, record.asset.asset_id, payload, sha256(payload.encode()).hexdigest()))

    def get_vector(self, digest, model):
        import numpy as np
        row = self.connection.execute("SELECT vector FROM group_vectors WHERE source_sha=? AND model=?",
                                      (digest, model)).fetchone()
        if row and len(row[0]) in (4*128, 4*512, 4*1536):
            vec = np.frombuffer(row[0], dtype="<f4")
            if np.isfinite(vec).all():
                return vec.tolist()
        return None

    def put_vector(self, digest, model, vector):
        import numpy as np
        data = np.asarray(vector, dtype="<f4").tobytes()
        self.connection.execute("INSERT OR REPLACE INTO group_vectors VALUES (?,?,?)", (digest, model, data))
        # Cap storage without counting the table or sorting every image.
        self.connection.execute("DELETE FROM group_vectors WHERE rowid <= "
                                "(SELECT MAX(rowid)-8192 FROM group_vectors)")

    def clear(self):
        self.connection.execute("DELETE FROM analysis_checkpoints WHERE analysis_key=?", (self.key,))

    def close(self):
        self.connection.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
