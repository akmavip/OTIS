from types import SimpleNamespace
import math

import numpy as np

from otis_culling.core import CullingSettings
from otis_culling.face import LocalFaceAnalyzer


def _ring():
    return [SimpleNamespace(x=.5 + .15 * math.cos(t), y=.5 + .15 * math.sin(t))
            for t in np.linspace(0, 2 * math.pi, 478, endpoint=False)]


class FakeDetector:
    def __init__(self, answers):
        self.answers = list(answers)
        self.calls = 0

    def detect(self, image):
        found = self.answers[self.calls]
        self.calls += 1
        cats = [SimpleNamespace(category_name="jawOpen", score=.6),
                SimpleNamespace(category_name="eyeBlinkLeft", score=.7),
                SimpleNamespace(category_name="eyeBlinkRight", score=.8)]
        return SimpleNamespace(face_landmarks=[_ring()] if found else [],
                               face_blendshapes=[cats] if found else [],
                               facial_transformation_matrixes=[np.eye(4)] if found else [])


def _analyzer(boxes, answers):
    analyzer = LocalFaceAnalyzer(None, None, CullingSettings(workflow_version=3))
    analyzer.available = True
    analyzer._detector = FakeDetector(answers)
    analyzer._locator = SimpleNamespace(locate=lambda data: boxes)
    return analyzer


def test_each_located_face_measured_on_its_crop_and_mapped_back():
    boxes = [[.10, .10, .05, .07], [.70, .50, .06, .08]]
    result = _analyzer(boxes, [True, False]).analyze(np.full((1067, 1600, 3), 120, np.uint8))
    first, second = result["face_observations"]
    x, y, w, h = first["face_region"]
    assert abs((x + w / 2) - .125) < .01 and abs((y + h / 2) - .135) < .01
    assert first["jaw_open"] == .6 and first["eye_blink_left"] == .7 and first["eye_blink_right"] == .8
    assert second["measurement"] == "DETECTION_ONLY" and second["face_region"] == boxes[1]
    assert result["face_count"] == 2 and "FACES_LOCATED_WITHOUT_EYE_LANDMARKS" in result["diagnostics"]


def test_tiny_boxes_skipped_and_no_box_falls_back_to_full_frame():
    tiny = [[.1, .1, .01, .01]]  # 16 px wide in a 1600 px frame
    result = _analyzer(tiny, [True]).analyze(np.full((1067, 1600, 3), 120, np.uint8))
    assert len(result["face_observations"]) == 1  # full-frame fallback answered once
    assert result["face_observations"][0].get("measurement") != "DETECTION_ONLY"
