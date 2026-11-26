"""Directional streak detector for camera shake and subject motion."""
from __future__ import annotations

import cv2
import numpy as np

MOTION_RATIO = 1.18
MOTION_MAX_LAPLACIAN = 100.0


def measure_motion_blur(rgb):
    gray = cv2.cvtColor(np.ascontiguousarray(rgb, dtype=np.uint8), cv2.COLOR_RGB2GRAY)
    h, w = gray.shape
    scale = 1024 / max(h, w)
    if scale < 1:
        gray = cv2.resize(gray, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA)
    laplacian = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    g = gray.astype(np.float32) - float(gray.mean())
    h, w = g.shape
    n = min(h, w)
    y0, x0 = (h - n) // 2, (w - n) // 2
    g = g[y0:y0 + n, x0:x0 + n]
    window = np.outer(np.hanning(n), np.hanning(n))
    power = np.log1p(np.fft.fftshift(np.abs(np.fft.fft2(g * window))))
    yy, xx = np.mgrid[0:n, 0:n] - n // 2
    radius = np.hypot(xx, yy) / n
    angle = np.degrees(np.arctan2(yy, xx)) % 180
    ring = (radius >= .05) & (radius <= .35)
    bins = np.nan_to_num(np.array([power[ring & (angle >= a) & (angle < a + 10)].mean()
                                   if (ring & (angle >= a) & (angle < a + 10)).any() else 0.0
                                   for a in range(0, 180, 10)]))
    top = int(bins.argmax())
    opposite = bins[(top + 9) % 18]
    ratio = float(bins[top] / opposite) if opposite > 0 else 1.0  # flat frames have no direction
    return {"laplacian": round(laplacian, 3), "ratio": round(ratio, 4), "angle": top * 10}


def is_motion_blur(measure):
    return bool(measure) and measure.get("ratio", 0) >= MOTION_RATIO and measure.get("laplacian", 1e9) < MOTION_MAX_LAPLACIAN
