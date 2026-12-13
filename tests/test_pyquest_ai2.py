"""Automated tests for PyQuest AI 2 Normal & Hard quests (ai2n01-ai2n16, ai2h01-ai2h16)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest  # noqa: E402

from games.pyquest.src.ai2_quests import AI2_HARD_QUESTS, AI2_NORMAL_QUESTS  # noqa: E402
from games.pyquest.src.ai2_validator import validate_ai2_submission  # noqa: E402


@pytest.mark.parametrize("quest", AI2_NORMAL_QUESTS, ids=[q.id for q in AI2_NORMAL_QUESTS])
def test_ai2_normal_valid_solutions_pass(quest) -> None:
    res = validate_ai2_submission("normal", quest.id, quest.hint)
    assert res.passed is True, f"{quest.id} failed: {res.feedback}"
    assert quest.expected_output.strip()


@pytest.mark.parametrize("quest", AI2_HARD_QUESTS, ids=[q.id for q in AI2_HARD_QUESTS])
def test_ai2_hard_valid_solutions_pass(quest) -> None:
    res = validate_ai2_submission("hard", quest.id, quest.hint)
    assert res.passed is True, f"{quest.id} failed: {res.feedback}"
    assert quest.expected_output.strip()


def test_ai2_syntax_error_and_disallowed_import_rejected() -> None:
    bad_syntax = validate_ai2_submission("normal", "ai2n01", "def extract_boxes(m)\n    return []")
    assert bad_syntax.passed is False
    assert bad_syntax.error_type == "SyntaxError"

    bad_import = validate_ai2_submission("normal", "ai2n05", "import subprocess\nprint(1)")
    assert bad_import.passed is False
    assert bad_import.error_type == "SecurityError"


@pytest.mark.parametrize(
    ("mode", "quest_id", "cheating_code"),
    [
        ("normal", "ai2n03", "class EuclideanDistTracker:\n    def update(self, rects):\n        return [[r[0], r[1], r[2], r[3], 0] for r in rects]\nprint([[10, 10, 20, 20, 0]])\nprint([[22, 15, 20, 20, 0]])"),
        ("normal", "ai2n06", "import ai_vision\ndef find_positions(hand_lms, w, h):\n    lms = hand_lms.landmark\n    return [[4, int(lms[4].x*w), int(lms[4].y*h)], [8, int(lms[8].x*w), int(lms[8].y*h)], [12, int(lms[12].x*w), int(lms[12].y*h)]]\nh = ai_vision.make_hand_landmarks([False, True, False, False, False], tip_x=0.6, tip_y=0.2)\nprint(find_positions(h, 100, 100))"),
        ("normal", "ai2n14", "import cv2\nimport numpy as np\ndef apply_dragon_fire(frame, fire_sprite, mouth_status, cx, cy):\n    out = frame.copy()\n    if mouth_status == 'OPEN':\n        out[6:10, 6:10] = fire_sprite\n    return out\nf = np.full((16, 16, 3), [100, 100, 100], dtype=np.uint8)\nfire = np.zeros((4, 4, 3), dtype=np.uint8)\nfire[:, :] = [20, 140, 255]\nprint(apply_dragon_fire(f, fire, 'OPEN', 8, 8)[8, 8].tolist(), apply_dragon_fire(f, fire, 'CLOSE', 8, 8)[8, 8].tolist())"),
        ("hard", "ai2h04", "class TrafficCounter:\n    def __init__(self, line_y):\n        self.n = 0\n    def process(self, boxes_ids):\n        self.n += len(boxes_ids)\n        return self.n"),
        ("hard", "ai2h06", "def fingers_up(hand_lms, w, h, handedness='Right'):\n    return [1, 1, 0, 0, 0]"),
        ("hard", "ai2h07", "class VirtualPainter:\n    def __init__(self):\n        self.xp = 0\n        self.yp = 0\n        self.color = (255,0,255)\n        self.strokes = []\n    def step(self, fingers, x1, y1):\n        if fingers[1]:\n            if self.xp == 0:\n                self.xp, self.yp = x1, y1\n            else:\n                self.strokes.append(((self.xp, self.yp), (x1, y1), self.color))\n                self.xp, self.yp = x1, y1"),
        ("hard", "ai2h13", "def check_face_parts(face_lms, w, h, mouth_thresh=15.0, eye_thresh=4.5):\n    return {'mouth': 'OPEN', 'left_eye': 'CLOSE', 'right_eye': 'OPEN'}"),
    ],
)
def test_ai2_anti_bypass_rejects_cheating(mode: str, quest_id: str, cheating_code: str) -> None:
    res = validate_ai2_submission(mode, quest_id, cheating_code)
    assert res.passed is False, f"{quest_id} unexpectedly accepted bypass code!"
