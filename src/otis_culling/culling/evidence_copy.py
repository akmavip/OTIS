"""Isolated copies of measured records for refilter and preview."""
from copy import deepcopy


_SCALARS = (str, int, float, bool, bytes, type(None))


def _clone(value, memo):
    """Copy JSON evidence without dispatching deepcopy for every numeric sample."""
    kind = type(value)
    if kind in _SCALARS:
        return value
    key = id(value)
    if key in memo:
        return memo[key]
    if kind is list:
        result = memo[key] = []
        result.extend(item if type(item) in _SCALARS else _clone(item, memo) for item in value)
        return result
    if kind is dict:
        result = memo[key] = {}
        for name, item in value.items():
            key_copy = name if type(name) is str else _clone(name, memo)
            result[key_copy] = item if type(item) in _SCALARS else _clone(item, memo)
        return result
    return deepcopy(value, memo)


def copy_records(records):
    """Preserve shared measurements inside this copy, never across snapshots."""
    memo = {}
    for row in records:
        _clone(row.quality_evidence, memo)
        _clone(getattr(row, "face_evidence", None), memo)
    return deepcopy(records, memo)
