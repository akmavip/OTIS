"""Studio presentation order. Analysis and comparison keep their own sequences."""
import re

from ..core import needs_review
from .review_order import review_order


_NUMBERS = re.compile(r"(\d+)")


def _natural(text):
    # Retain empty runs so text and numbers always occupy matching positions.
    parts = _NUMBERS.split(text.casefold())
    parts[1::2] = map(int, parts[1::2])
    return tuple(parts)


def filename_key(record):
    asset = record.asset
    return (_natural(asset.path.stem), _natural(asset.relative_path.replace("\\", "/")), asset.asset_id)


def gallery_rows(records, album, accept, *, with_context, excluded):
    """Project v9 membership onto the sorted album, without moving any records."""
    if not with_context:
        return [i for i in album if accept(records[i])], set()
    # A filtered ALL view may include direct peers, but a mask still wins.
    rows, context = review_order(records, accept)
    visible = {r.asset.asset_id for r in rows if not excluded(r)}
    return [i for i in album if records[i].asset.asset_id in visible], context & visible


def review_ids(records):
    """Use the input navigation order and the existing review eligibility rules."""
    for row in records:
        if (row.status == "OK" and needs_review(row)
                and row.quality_evidence.get("burst_v3", {}).get("state") != "PROVISIONAL"):
            yield row.asset.asset_id
