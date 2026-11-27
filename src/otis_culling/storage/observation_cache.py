"""Content identity for reusable raw observations."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from hashlib import sha256
import json
from pathlib import Path
import re


_SIGNATURE_FIELDS = ("raw_schema", "provider", "models", "preprocess", "settings")
_SHA256 = re.compile("[0-9A-Fa-f]{64}")


def observation_key(
    fingerprints: Mapping[str, Mapping[str, object]],
    measurement_signature: Mapping[str, object],
    *,
    family: Sequence[str | Path],
) -> str:
    """Hash the verified primary, complete companion family and measurement identity.

    Pass the expected family as (asset.path, *asset.companions). Its first
    member is the primary source. Paths identify the supplied fingerprints
    but do not participate in the key. The caller supplies a JSON-compatible
    signature of the raw schema, providers, model digests, preprocessing and
    settings that affect measurement.
    """
    if isinstance(family, (str, bytes)):
        raise ValueError("Expected an explicit primary and companion family")
    members = tuple(str(path) for path in family)
    expected = set(members)
    if not members or len(expected) != len(members) or expected != fingerprints.keys():
        raise ValueError("Source fingerprints do not match the complete family")
    if any(measurement_signature.get(field) is None for field in _SIGNATURE_FIELDS):
        raise ValueError("Incomplete measurement signature")

    digests = []
    for path in members:
        digest = fingerprints[path].get("sha256")
        if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
            raise ValueError(f"Invalid SHA-256 for source family member: {path}")
        digests.append(digest.lower())

    payload = {
        "key_schema": "otis-raw-observation-key-v1",
        "primary": digests[0],
        "companions": sorted(digests[1:]),
        "measurement": dict(measurement_signature),
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(canonical.encode("utf-8")).hexdigest()
