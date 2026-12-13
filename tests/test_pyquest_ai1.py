"""Automated tests for PyQuest AI 1 Normal & Hard quests (ai1n01-ai1n16, ai1h01-ai1h16)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pytest  # noqa: E402

from games.pyquest.src.ai1_quests import AI1_HARD_QUESTS, AI1_NORMAL_QUESTS  # noqa: E402
from games.pyquest.src.ai1_validator import validate_ai1_submission  # noqa: E402


@pytest.mark.parametrize("quest", AI1_NORMAL_QUESTS, ids=[q.id for q in AI1_NORMAL_QUESTS])
def test_ai1_normal_valid_solutions_pass(quest) -> None:
    res = validate_ai1_submission("normal", quest.id, quest.hint)
    assert res.passed is True, f"{quest.id} failed: {res.feedback}"
    assert quest.expected_output.strip()


@pytest.mark.parametrize("quest", AI1_HARD_QUESTS, ids=[q.id for q in AI1_HARD_QUESTS])
def test_ai1_hard_valid_solutions_pass(quest) -> None:
    res = validate_ai1_submission("hard", quest.id, quest.hint)
    assert res.passed is True, f"{quest.id} failed: {res.feedback}"
    assert quest.expected_output.strip()


def test_ai1_syntax_error_and_disallowed_import_rejected() -> None:
    bad_syntax = validate_ai1_submission("normal", "ai1n01", "def predict_ripe(a, b)\n    return 'Ripe'")
    assert bad_syntax.passed is False
    assert bad_syntax.error_type == "SyntaxError"

    bad_import = validate_ai1_submission("normal", "ai1n05", "import os\nprint(os.getcwd())")
    assert bad_import.passed is False
    assert bad_import.error_type == "SecurityError"


@pytest.mark.parametrize(
    ("mode", "quest_id", "cheating_code"),
    [
        ("normal", "ai1n01", "print('Ripe')"),
        ("normal", "ai1n04", "class Robot:\n    def __init__(self, n, b):\n        self.name = n\n        self.battery = b\nclass DroneBot(Robot):\n    def __init__(self, n, b, a):\n        self.name = n\n        self.battery = b\n        self.altitude = a\n    def fly(self, d):\n        self.altitude += d\nprint('Sky 90 25')"),
        ("normal", "ai1n05", "board = [[0,0,0],[0,1,0],[0,0,0]]\nprint('(3, 3) 1')"),
        ("normal", "ai1n06", "def check_row_col_win(board):\n    return 1\nprint(1)"),
        ("hard", "ai1h06", "def check_tictactoe(board):\n    return 'P2'"),
        ("hard", "ai1h08", "import cv2\ndef box_blur_3x3(gray):\n    return cv2.blur(gray, (3, 3))"),
        ("hard", "ai1h11", "def compute_iou(a, b):\n    return 0.333\ndef nms_filter(items, iou_thresh=0.5):\n    return items[:2]"),
    ],
)
def test_ai1_anti_bypass_rejects_cheating(mode: str, quest_id: str, cheating_code: str) -> None:
    res = validate_ai1_submission(mode, quest_id, cheating_code)
    assert res.passed is False, f"{quest_id} unexpectedly accepted bypass code!"
