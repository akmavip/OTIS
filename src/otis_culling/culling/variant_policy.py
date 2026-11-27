"""Versioned thresholds for comparing measurements in their original units."""
from __future__ import annotations


_UPPER = {
    "strict": dict(body=.26, hand=.34, smile=.25, squint=.30, ear=.075, pitch=10, yaw=13),
    "balanced": dict(body=.32, hand=.40, smile=.32, squint=.38, ear=.09, pitch=12, yaw=16),
    "compact": dict(body=.40, hand=.45, smile=.40, squint=.45, ear=.10, pitch=15, yaw=20),
}
_NEAR_RATIO = dict(body=.11 / .26, hand=.15 / .34, smile=.10 / .25, squint=.12 / .30,
                   ear=.035 / .075, pitch=4 / 10, yaw=5 / 13)


def variant_thresholds(style: str, version: int = 1) -> dict[str, float]:
    """Return a fresh upper-limit mapping; legacy/off uses its existing path."""
    if type(version) is not int or version not in (0, 1):
        raise ValueError("Unsupported variant policy version")
    if style == "off":
        return {}
    if style not in _UPPER:
        raise ValueError("Unknown moment style")
    return dict(_UPPER[style]) if version == 1 else {}


def variant_near_thresholds(style: str, version: int = 1) -> dict[str, float]:
    """Scale the former near/upper ratios using the selected preset."""
    return {name: value * _NEAR_RATIO[name]
            for name, value in variant_thresholds(style, version).items()}
