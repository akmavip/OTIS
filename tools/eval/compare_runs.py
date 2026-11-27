"""Compare V5 result.json files and their adjacent actual-exit receipts."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from collections.abc import Mapping
import csv
from hashlib import sha256
import json
import ntpath
from pathlib import Path, PureWindowsPath
import re


OUTCOMES = ("KEEP", "REVIEW", "REJECT", "TECH", "SOURCE")
IDENTITY_FIELDS = ("git_head", "source_digest", "model_digest", "manifest_digest")


class MissingReceipt(ValueError):
    """A V5 result cannot prove process exit on its own."""


def _read_result(value):
    if isinstance(value, Mapping):
        return value, None, None
    path = Path(value)
    payload = path.read_bytes()
    receipt_path = path.with_name("receipt.json")
    receipt = json.loads(receipt_path.read_bytes()) if receipt_path.is_file() else None
    return json.loads(payload), receipt, sha256(payload).hexdigest()


def _path_key(folder, file):
    if not isinstance(folder, str) or not PureWindowsPath(folder).is_absolute():
        raise ValueError("result folder must be an absolute Windows path")
    if not isinstance(file, str) or not file.strip():
        raise ValueError("photo filename is missing")
    relative = PureWindowsPath(file)
    if relative.anchor or not relative.parts or ".." in relative.parts:
        raise ValueError(f"invalid relative photo path: {file}")
    return ntpath.normcase(ntpath.normpath(ntpath.join(folder, file)))


def _outcome(row):
    # The current V5 exporter collapses disposition 'source' to TECH.
    if row["outcome"] == "TECH" and row.get("status") == "OK" and row.get("reason") == "PAIR_CONFLICT":
        return "SOURCE"
    return row["outcome"]


def _rows(data):
    indexed = {}
    for row in data["rows"]:
        key = _path_key(data["folder"], row["file"])
        if key in indexed:
            raise ValueError(f"duplicate photo: {row['file']}")
        if _outcome(row) not in OUTCOMES:
            raise ValueError(f"unknown disposition: {row['outcome']}")
        indexed[key] = row
    if not indexed or len(indexed) != data.get("count", len(data["rows"])):
        raise ValueError("missing result rows")
    return indexed


def _is_historical(data):
    return ("seconds" in data and not any(
        key in data for key in ("schema_version", "completion_status", "identity", "membership_digest")
    ))


def _validate_v5(data, receipt, digest, name):
    if (data["schema_version"] != 1 or data["completion_status"] != "COMPLETE"
            or data["clean_close"] is not True or not data["catalog_run_id"]
            or not isinstance(data["settings"], dict)
            or data["mode"] not in {"standard", "cautious"}
            or data["run_kind"] not in {"cold", "warm", "reclassify"}
            or data["runtime_model_problems"] != []
            or not all(data["identity"].get(key) for key in IDENTITY_FIELDS)
            or not re.fullmatch("[a-f0-9]{64}", data["membership_digest"])):
        raise ValueError(f"{name} does not have a complete V5 result")
    if (data["run_kind"] == "warm" and data["mode"] != "standard"
            or data["run_kind"] == "reclassify" and (
                data["mode"] != "cautious" or data.get("inference_calls") != 0)):
        raise ValueError(f"{name} has an invalid run mode or reclassification inference")
    if receipt is None:
        raise MissingReceipt(f"{name} is missing the actual-exit receipt")
    if (receipt.get("status") != "PASS" or receipt.get("pass") is not True
            or type(receipt.get("exit_code")) is not int or receipt["exit_code"] != 0
            or receipt.get("remaining_owned_pids") != []
            or receipt.get("result_status") != "COMPLETE"
            or receipt.get("catalog_run_id") != data["catalog_run_id"]
            or receipt.get("identity") != data["identity"]
            or receipt.get("result_sha256") != digest):
        raise ValueError(f"{name} receipt does not attest to this complete result and actual exit")


def _source_family(row):
    status = row["status"]
    if not isinstance(status, str) or not status:
        raise ValueError("analysis status is missing")
    fingerprints = row["source_fingerprints"]
    if not fingerprints and status == "OK":
        raise ValueError(f"source fingerprint missing: {row['file']}")
    result = {}
    for path, member in fingerprints.items():
        key = ntpath.normcase(ntpath.normpath(path))
        if key in result or not re.fullmatch("[a-f0-9]{64}", member["sha256"]):
            raise ValueError(f"invalid source fingerprint: {row['file']}")
        result[key] = (member["sha256"], member["size_bytes"], member["mtime_ns"])
    return result


def _groups(rows, field):
    by_group = defaultdict(list)
    for key, row in rows.items():
        group = (row.get("quality_evidence", {}).get("burst_v3", {}).get("scene_id")
                 if field == "scene_id" else row.get(field))
        if group:
            by_group[group].append(key)
    return {key: sorted(members) for members in by_group.values() for key in members}


def _decision(row, group, scene):
    return dict(
        outcome=_outcome(row),
        group=group,
        representative=(row.get("representative") or "").replace("\\", "/").casefold(),
        override=row.get("override"),
        merge_protected=bool(row.get("quality_evidence", {}).get("merge_protected")),
        state=row.get("state") or "",
        reason=row.get("final_reason") or row.get("reason") or "",
        scene=scene,
        quota_band=row.get("quota_band"),
    )


def _changes(left, right, *, historical):
    left_groups, right_groups = _groups(left, "set_id"), _groups(right, "set_id")
    left_scenes, right_scenes = _groups(left, "scene_id"), _groups(right, "scene_id")
    changes, losses = [], []
    for key in sorted(left):
        a = _decision(left[key], left_groups.get(key, []), left_scenes.get(key, []))
        b = _decision(right[key], right_groups.get(key, []), right_scenes.get(key, []))
        # The historical format saved no scene, quota or manual/merge metadata.
        unknown = {"scene", "quota_band", "override", "merge_protected"} if historical else set()
        fields = [field for field in a if field not in unknown and a[field] != b[field]]
        if fields:
            change = {"file": left[key]["file"], "fields": fields, "candidate": a, "reference": b}
            changes.append(change)
        if b["outcome"] == "KEEP" and a["outcome"] == "REJECT":
            losses.append(left[key]["file"])
    return changes, losses


def _summary(data, rows, receipt, *, historical=False):
    counts = Counter(_outcome(row) for row in rows.values())
    ok = [row for row in rows.values() if row.get("status") == "OK"]
    quota = None
    if data.get("mode") == "standard":
        limit = len(ok) // 10
        review_count = sum(_outcome(row) == "REVIEW" for row in ok)
        protected_values = {row.get("quality_evidence", {}).get("quota_report", {}).get("protected_review")
                            for row in ok} - {None}
        quota = dict(limit=limit, review_count=review_count,
                     protected_review=next(iter(protected_values)) if len(protected_values) == 1 else None,
                     status="QUOTA_CONFLICT" if review_count > limit else "OK")
    return dict(
        mode=data.get("mode"), run_kind=data.get("run_kind"), identity=data.get("identity"),
        counts={key: counts[key] for key in OUTCOMES},
        n_ok=None if historical else len(ok), quota=quota,
        analysis_seconds=data.get("analysis_seconds", data.get("seconds")),
        actual_duration_seconds=receipt.get("duration_s") if receipt else None,
        cache_hits=data.get("cache_hits"), cache_misses=data.get("cache_misses"),
        inference_calls=data.get("inference_calls"),
    )


def _score_labels(labels, left, left_folder, right_folder):
    if isinstance(labels, (str, Path)):
        with Path(labels).open(encoding="utf-8-sig", newline="") as stream:
            labels = list(csv.DictReader(stream))
    scopes = {ntpath.normcase(ntpath.normpath(folder)) for folder in (left_folder, right_folder)}
    eligible = {}
    for label in labels:
        verdict = label.get("verdict", "")
        folder = label.get("folder") or left_folder
        if verdict not in {"KEEP", "REJECT"} or ntpath.normcase(ntpath.normpath(folder)) not in scopes:
            continue
        key = _path_key(folder, label["file"])
        if key in eligible and eligible[key] != verdict:
            raise ValueError(f"conflicting photo labels: {label['file']}")
        eligible[key] = verdict
    covered = sorted(left.keys() & eligible.keys())
    return dict(
        covered=len(covered), total=len(eligible),
        false_keep=[left[k]["file"] for k in covered if eligible[k] == "REJECT" and _outcome(left[k]) == "KEEP"],
        false_reject=[left[k]["file"] for k in covered if eligible[k] == "KEEP" and _outcome(left[k]) == "REJECT"],
    )


def compare_runs(candidate, reference, labels=None) -> dict:
    """Compare two result paths. In-memory V5 rows lack receipt provenance."""
    try:
        current, candidate_receipt, digest = _read_result(candidate)
        previous, reference_receipt, previous_digest = _read_result(reference)
        _validate_v5(current, candidate_receipt, digest, "candidate")
        historical = _is_historical(previous)
        if not historical:
            _validate_v5(previous, reference_receipt, previous_digest, "reference")
            if (current["membership_digest"] != previous["membership_digest"]
                    or current["identity"]["manifest_digest"] != previous["identity"]["manifest_digest"]):
                raise ValueError("different dataset or campaign manifest")
        left, right = _rows(current), _rows(previous)
        if left.keys() != right.keys():
            raise ValueError("different photo path membership")
        for key in left:
            family = _source_family(left[key])
            if not historical and family != _source_family(right[key]):
                raise ValueError(f"different source fingerprint: {left[key]['file']}")
        changes, losses = _changes(left, right, historical=historical)
        same_conditions = (
            not historical and current["mode"] == previous["mode"]
            and current["identity"] == previous["identity"]
            and current["settings"] == previous["settings"]
        )
        if historical:
            status = "LIMITED"
        elif same_conditions:
            status = "MISMATCH" if changes else "PASS"
        else:
            status = "COMPARED"
        return dict(
            status=status, paths_matched=len(left), changes=changes, keep_to_reject=losses,
            review_old_keep_losses=len(losses) > 4,
            candidate=_summary(current, left, candidate_receipt),
            reference=_summary(previous, right, reference_receipt, historical=historical),
            labels=_score_labels(labels, left, current["folder"], previous["folder"]) if labels is not None else None,
        )
    except MissingReceipt as exc:
        return dict(status="NOT_VERIFIED", paths_matched=0, changes=[], diagnostic=str(exc))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return dict(status="INVALID", paths_matched=0, changes=[], diagnostic=str(exc))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--labels", type=Path)
    args = parser.parse_args(argv)
    result = compare_runs(args.candidate, args.reference, args.labels)
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return {"PASS": 0, "COMPARED": 0, "MISMATCH": 1}.get(result["status"], 2)


if __name__ == "__main__":
    raise SystemExit(main())
