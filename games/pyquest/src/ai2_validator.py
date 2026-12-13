"""AST + runtime anti-bypass validator for AI 2 Normal & Hard quests (ai2n01-ai2n16, ai2h01-ai2h16)."""

from __future__ import annotations

import ast
from typing import Any, Callable

import numpy as np

from games.pyquest.src import ai_vision
from games.pyquest.src.validator import ValidationResult, _fail, _has_call, _pass
from games.shared.sandbox import ExecutionResult, execute_user_code, run_oop_probe

AI2_ALLOWED_IMPORTS = {"math", "random", "itertools", "numpy", "cv2", "mediapipe", "ai_vision"}
_MAX_STEPS = 5000


def _has_attr_call(tree: ast.AST, attr_name: str) -> bool:
    return any(
        isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == attr_name
        for n in ast.walk(tree)
    )


def _find_classes(tree: ast.Module) -> list[ast.ClassDef]:
    return [stmt for stmt in tree.body if isinstance(stmt, ast.ClassDef)]


def _probe(code: str, fn: Callable[[dict[str, Any]], Any]) -> ExecutionResult:
    return run_oop_probe(code, fn, allowed_imports=AI2_ALLOWED_IMPORTS, max_steps=_MAX_STEPS)


# =========================================================================
# AI 2 NORMAL VALIDATORS (ai2n01 .. ai2n16)
# =========================================================================

def _val_ai2n01(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    for fn_name in ("threshold", "findContours", "contourArea", "boundingRect"):
        if not _has_attr_call(res.tree, fn_name):
            return _fail("ai2n01", res, f"Call cv2.{fn_name}(...) inside extract_boxes.")
    if "[[4, 4, 12, 12]]" not in res.stdout:
        return _fail("ai2n01", res, "Filter out the 3x3 speck and print [[4, 4, 12, 12]].")
    m = np.zeros((24, 24), dtype=np.uint8)
    m[2:14, 10:22] = 255
    m[20:23, 0:4] = 255
    probe = _probe(code, lambda ns: ns["extract_boxes"](m, min_area=100))
    if not probe.ok or probe.return_value != [[10, 2, 12, 12]]:
        return _fail("ai2n01", res, "Use min_area threshold dynamically and return [[x, y, w, h], ...].")
    return _pass(
        "ai2n01",
        res,
        "Contours separated target object from noise!",
        boxes=[{"x1": 4, "y1": 4, "x2": 16, "y2": 16, "label": "contour 144px"}],
        frame_w=24,
        frame_h=24,
    )


def _val_ai2n02(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_attr_call(res.tree, "hypot") and not _has_attr_call(res.tree, "sqrt"):
        return _fail("ai2n02", res, "Use math.hypot or math.sqrt inside euclidean_dist.")
    if "(25, 40) 5.0" not in res.stdout:
        return _fail("ai2n02", res, "Print (25, 40) 5.0.")
    probe = _probe(
        code,
        lambda ns: (ns["box_center"](0, 10, 20, 40), round(ns["euclidean_dist"]((1, 2), (4, 6)), 1)),
    )
    if not probe.ok or probe.return_value != ((10, 30), 5.0):
        return _fail("ai2n02", res, "Check box_center((x+x+w)//2, (y+y+h)//2) and euclidean_dist.")
    return _pass("ai2n02", res, "Centroid & Euclidean distance math verified!")


def _val_ai2n03(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai2n03", res, "Define class EuclideanDistTracker.")
    if "[[10, 10, 20, 20, 0]]" not in res.stdout or "[[22, 15, 20, 20, 0]]" not in res.stdout:
        return _fail("ai2n03", res, "Ensure moving object keeps ID 0 across both frames.")
    probe = _probe(
        code,
        lambda ns: (
            lambda t: [
                t.update([[10, 10, 20, 20], [200, 200, 20, 20]]),  # IDs 0, 1
                t.update([[25, 18, 20, 20]]),  # ID 0 persists, ID 1 pruned
                t.update([[205, 202, 20, 20]]),  # Old ID 1 was pruned -> gets new ID 2!
            ]
        )(ns["EuclideanDistTracker"]()),
    )
    if not probe.ok:
        return _fail("ai2n03", res, "EuclideanDistTracker failed on hidden multi-frame sequence.")
    f1, f2, f3 = probe.return_value
    if [b[4] for b in f1] != [0, 1] or [b[4] for b in f2] != [0] or [b[4] for b in f3] != [2]:
        return _fail("ai2n03", res, "Tracker must keep IDs while distance < 50 and prune disappeared IDs after each frame.")
    return _pass(
        "ai2n03",
        res,
        "EuclideanDistTracker assigned & pruned IDs cleanly!",
        tracks=[
            {"id": 0, "trail": [[20, 20], [32, 25], [46, 30]], "box": [36, 20, 20, 20]},
            {"id": 1, "trail": [[120, 80], [105, 84]], "box": [95, 74, 20, 20]},
        ],
        frame_w=160,
        frame_h=120,
        world_patch={"ai_tracker_online": True},
    )


def _val_ai2n04(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_attr_call(res.tree, "rectangle") or not _has_attr_call(res.tree, "putText"):
        return _fail("ai2n04", res, "Call cv2.rectangle and cv2.putText inside annotate_tracks.")
    if "[0, 2]" not in res.stdout:
        return _fail("ai2n04", res, "Print [0, 2].")
    roi = np.zeros((50, 50, 3), dtype=np.uint8)
    probe = _probe(code, lambda ns: ns["annotate_tracks"](roi, [[2, 10, 8, 8, 5], [20, 15, 8, 8, 5], [30, 15, 8, 8, 1]]))
    if not probe.ok or probe.return_value != [1, 5]:
        return _fail("ai2n04", res, "Return sorted unique obj_ids from boxes_ids.")
    return _pass(
        "ai2n04",
        res,
        "Tracking markers & ID labels rendered!",
        tracks=[{"id": 0, "trail": [[9, 13]], "box": [4, 8, 10, 10]}, {"id": 2, "trail": [[25, 17]], "box": [20, 12, 10, 10]}],
        frame_w=40,
        frame_h=40,
    )


def _val_ai2n05(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if "(320, 120)" not in res.stdout:
        return _fail("ai2n05", res, "Scale landmark[8] to (640, 480) -> (320, 120).")
    return _pass("ai2n05", res, "MediaPipe Hand landmark 8 scaled to (320, 120)!", ar_mode="hand", fingers=[0, 1, 1, 0, 0])


def _val_ai2n06(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_call(res.tree, "enumerate"):
        return _fail("ai2n06", res, "Use enumerate(hand_lms.landmark) as taught in Meeting 12.")
    if "[[4, 24, 54], [8, 60, 20], [12, 50, 68]]" not in res.stdout:
        return _fail("ai2n06", res, "Print tips [4, 8, 12] scaled to (100, 100).")
    h = ai_vision.make_hand_landmarks([True, True, False, False, False], tip_x=0.8, tip_y=0.1)
    probe = _probe(code, lambda ns: ns["find_positions"](h, 200, 200))
    if not probe.ok or probe.return_value != [[4, 80, 108], [8, 160, 20], [12, 100, 136]]:
        return _fail("ai2n06", res, "Scale every landmark (id, int(lm.x*w), int(lm.y*h)) dynamically for any (w, h).")
    return _pass("ai2n06", res, "enumerate() mapped all 21 hand landmarks!", ar_mode="hand", fingers=[0, 1, 0, 0, 0])


def _val_ai2n07(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if "('SELECTION', 'blue') ('DRAWING', 'brush')" not in res.stdout:
        return _fail("ai2n07", res, "Print ('SELECTION', 'blue') ('DRAWING', 'brush').")
    probe = _probe(
        code,
        lambda ns: [
            ns["painter_mode"]([0, 1, 1, 0, 0], 200),
            ns["painter_mode"]([0, 1, 1, 0, 0], 950),
            ns["painter_mode"]([0, 1, 0, 0, 0], 950),
            ns["painter_mode"]([0, 0, 0, 0, 0], 100),
        ],
    )
    if not probe.ok or probe.return_value != [("SELECTION", "pink"), ("SELECTION", "green"), ("DRAWING", "brush"), ("IDLE", "none")]:
        return _fail("ai2n07", res, "Handle SELECTION (pink/blue/green by x1), DRAWING, and IDLE states.")
    return _pass("ai2n07", res, "Virtual Painter Selection & Drawing modes verified!", ar_mode="painter", fingers=[0, 1, 0, 0, 0])


def _val_ai2n08(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    for fn_name in ("cvtColor", "threshold", "bitwise_and", "bitwise_or"):
        if not _has_attr_call(res.tree, fn_name):
            return _fail("ai2n08", res, f"Use cv2.{fn_name}(...) for Meeting 12 canvas masking.")
    if "[0, 255, 0]" not in res.stdout:
        return _fail("ai2n08", res, "Print composite_canvas(frame, canvas)[4, 4].tolist() -> [0, 255, 0].")
    frame = np.full((8, 8, 3), [10, 20, 30], dtype=np.uint8)
    canvas = np.zeros((8, 8, 3), dtype=np.uint8)
    canvas[2, 3] = [255, 0, 128]
    probe = _probe(code, lambda ns: ns["composite_canvas"](frame, canvas))
    if not probe.ok or not isinstance(probe.return_value, np.ndarray):
        return _fail("ai2n08", res, "composite_canvas must return the blended BGR NumPy array.")
    out = probe.return_value
    if out[2, 3].tolist() != [255, 0, 128] or out[0, 0].tolist() != [10, 20, 30]:
        return _fail("ai2n08", res, "Canvas pixels must overwrite frame where drawn while keeping frame untouched elsewhere.")
    return _pass(
        "ai2n08",
        res,
        "Video Frame Masking composited Virtual Painter strokes!",
        before_frame=ai_vision.serialize_vision_frame(frame),
        after_frame=ai_vision.serialize_vision_frame(out),
    )


def _val_ai2n09(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_attr_call(res.tree, "hypot"):
        return _fail("ai2n09", res, "Use math.hypot(...) to measure nose width between landmarks 49 and 279.")
    if "((100, 98), 17.0)" not in res.stdout:
        return _fail("ai2n09", res, "Print measure_nose(f, 200, 200) -> ((100, 98), 17.0).")
    f2 = ai_vision.make_face_mesh_landmarks(scale=2.0)
    probe = _probe(code, lambda ns: ns["measure_nose"](f2, 200, 200))
    if not probe.ok or probe.return_value != ((100, 96), 33.0):
        return _fail("ai2n09", res, "Scale landmarks 49, 279, and 5 dynamically from face_lms, w, and h.")
    return _pass("ai2n09", res, "Face Mesh nose landmarks 49, 279, 5 locked!", ar_mode="pig")


def _val_ai2n10(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    for fn_name in ("cvtColor", "threshold", "bitwise_and", "add"):
        if not _has_attr_call(res.tree, fn_name):
            return _fail("ai2n10", res, f"Use cv2.{fn_name}(...) to mask and blend the sprite.")
    if "[180, 105, 255]" not in res.stdout:
        return _fail("ai2n10", res, "Print out[8, 8].tolist() -> [180, 105, 255].")
    f = np.full((12, 12, 3), [50, 60, 70], dtype=np.uint8)
    s = np.zeros((4, 4, 3), dtype=np.uint8)
    s[1:3, 1:3] = [10, 200, 250]
    probe = _probe(code, lambda ns: ns["paste_filter"](f, s, 6, 6))
    if not probe.ok or not isinstance(probe.return_value, np.ndarray):
        return _fail("ai2n10", res, "Return modified BGR array.")
    out = probe.return_value
    if out[6, 6].tolist() != [10, 200, 250] or out[4, 4].tolist() != [50, 60, 70]:
        return _fail("ai2n10", res, "Mask black sprite pixels (<25) so background remains visible around the sprite.")
    return _pass("ai2n10", res, "Pig Nose filter blended without black box!", ar_mode="pig")


def _val_ai2n11(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree) or not _has_attr_call(res.tree, "chain") or not _has_attr_call(res.tree, "boundingRect"):
        return _fail("ai2n11", res, "Define FaceMeshDetector using itertools.chain(*indexes) and cv2.boundingRect.")
    if "(70, 60, 61, 81)" not in res.stdout:
        return _fail("ai2n11", res, "Print FaceMeshDetector().get_size(img, f, FACEMESH_FACE_OVAL) -> (70, 60, 61, 81).")
    return _pass("ai2n11", res, "FaceMeshDetector.get_size() verified!", ar_mode="face_mesh")


def _val_ai2n12(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if "((100, 116), 42)" not in res.stdout:
        return _fail("ai2n12", res, "Print ((100, 116), 42).")
    f2 = ai_vision.make_face_mesh_landmarks(mouth_open_pct=20.0, scale=2.0)
    probe = _probe(code, lambda ns: ns["dragon_anchor"](f2, ai_vision.mp.solutions.face_mesh.FACEMESH_LIPS if hasattr(ai_vision, "mp") else ((61, 13), (13, 291), (291, 14), (14, 61)), 200, 200))
    if not probe.ok or probe.return_value[1] < 80:
        return _fail("ai2n12", res, "Scale anchor center and int(part_h * 2.5) dynamically.")
    return _pass("ai2n12", res, "Dragon Mask anchor & 2.5x filter scaling calibrated!", ar_mode="dragon", mouth_open=True)


def _val_ai2n13(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if "OPEN CLOSE" not in res.stdout:
        return _fail("ai2n13", res, "Print 'OPEN CLOSE'.")
    probe = _probe(
        code,
        lambda ns: [
            ns["is_open"](100, 16, 15),
            ns["is_open"](100, 15, 15),  # strictly > threshold -> CLOSE
            ns["is_open"](200, 10, 4.5),
            ns["is_open"](200, 8, 4.5),
        ],
    )
    if not probe.ok or probe.return_value != ["OPEN", "CLOSE", "OPEN", "CLOSE"]:
        return _fail("ai2n13", res, "Return 'OPEN' only when (part_height / face_height) * 100 > threshold.")
    return _pass("ai2n13", res, "Mouth & Eye openness ratios verified!", ar_mode="dragon", mouth_open=True)


def _val_ai2n14(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if "[20, 140, 255] [100, 100, 100]" not in res.stdout:
        return _fail("ai2n14", res, "Print [20, 140, 255] [100, 100, 100].")
    f = np.full((12, 12, 3), [80, 90, 100], dtype=np.uint8)
    fire = np.zeros((4, 4, 3), dtype=np.uint8)
    fire[1:3, 1:3] = [10, 120, 255]
    probe = _probe(
        code,
        lambda ns: (
            ns["apply_dragon_fire"](f, fire, "OPEN", 6, 6)[6, 6].tolist(),
            ns["apply_dragon_fire"](f, fire, "OPEN", 6, 6)[4, 4].tolist(),
            ns["apply_dragon_fire"](f, fire, "CLOSE", 6, 6)[6, 6].tolist(),
        ),
    )
    if not probe.ok or probe.return_value != ([10, 120, 255], [80, 90, 100], [80, 90, 100]):
        return _fail("ai2n14", res, "Paste masked fire only when mouth_status == 'OPEN'; leave frame untouched when 'CLOSE'.")
    return _pass("ai2n14", res, "Dragon Fire breathes when mouth opens!", ar_mode="dragon", mouth_open=True)


def _val_ai2n15(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if "('PIG', (100, 100)) ('DRAGON', (100, 50))" not in res.stdout:
        return _fail("ai2n15", res, "Print ('PIG', (100, 100)) ('DRAGON', (100, 50)).")
    probe = _probe(
        code,
        lambda ns: [
            ns["select_ar_filter"]([0, 1, 0, 0, 0], (10, 20), (30, 40)),
            ns["select_ar_filter"]([0, 1, 1, 0, 0], (10, 20), (30, 40)),
            ns["select_ar_filter"]([0, 0, 0, 0, 0], (10, 20), (30, 40)),
        ],
    )
    if not probe.ok or probe.return_value != [("PIG", (10, 20)), ("DRAGON", (30, 40)), ("NONE", None)]:
        return _fail("ai2n15", res, "Check 2-finger DRAGON, 1-finger PIG, and 0-finger NONE branches.")
    return _pass("ai2n15", res, "Gesture-controlled AR Filter switcher verified!", ar_mode="dragon", mouth_open=True)


def _val_ai2n16(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai2n16", res, "Define class ARFilterStudio.")
    if "['OPEN', 'CLOSE', 'OPEN']" not in res.stdout:
        return _fail("ai2n16", res, "Print ['OPEN', 'CLOSE', 'OPEN'].")
    probe = _probe(
        code,
        lambda ns: [
            ns["ARFilterStudio"]().process_frame(ai_vision.make_face_mesh_landmarks(mouth_open_pct=p, scale=s), 400, 400)
            for p, s in ((18.0, 0.6), (12.0, 1.8))
        ],
    )
    if not probe.ok or probe.return_value != ["OPEN", "CLOSE"]:
        return _fail("ai2n16", res, "ARFilterStudio.process_frame must stay scale-invariant across different face sizes.")
    return _pass(
        "ai2n16",
        res,
        "AI 2 Exam Passed! Full MediaPipe ARFilterStudio unlocked.",
        ar_mode="dragon",
        mouth_open=True,
        world_patch={"ai2_exam_clear": True},
    )


# =========================================================================
# AI 2 HARD VALIDATORS (ai2h01 .. ai2h16)
# =========================================================================

def _val_ai2h01(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    bg = np.full((24, 24, 3), 60, dtype=np.uint8)
    frame = bg.copy()
    frame[6:14, 6:14] = 220      # 8x8 = 64 area, ratio 1.0 -> KEEP
    frame[18:20, 2:18] = 220     # 16x2 = 32 (<40) and thin ratio 8.0 -> DROP
    frame[1:4, 1:4] = 220        # 3x3 = 9 (<40) -> DROP
    probe = _probe(code, lambda ns: ns["detect_moving_objects"](bg, frame, thresh=35, min_area=40, min_ratio=0.5, max_ratio=2.0))
    if not probe.ok or probe.return_value != [(6, 6, 8, 8)]:
        return _fail("ai2h01", res, "Filter out specks (< min_area) and thin strips outside [min_ratio, max_ratio].")
    return _pass("ai2h01", res, "Motion segmentation & aspect filter passed!", boxes=[{"x1": 6, "y1": 6, "x2": 14, "y2": 14, "label": "moving"}], frame_w=24, frame_h=24)


def _val_ai2h02(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    prev = {10: (0, 0), 20: (100, 100)}
    curr = [(2, 0), (10, 0)]  # both within 30px of ID 10, only closer index 0 may claim 10!
    probe = _probe(code, lambda ns: ns["match_centroids"](prev, curr, max_dist=30))
    if not probe.ok or probe.return_value != ({0: 10}, [1]):
        return _fail("ai2h02", res, "Each previous ID may match at most one closest current centroid.")
    return _pass("ai2h02", res, "1-to-1 exclusive centroid matcher prevented ID theft!")


def _val_ai2h03(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai2h03", res, "Define class TrailTracker.")
    probe = _probe(
        code,
        lambda ns: (
            lambda tr: (
                tr.update([[10, 10, 20, 20]]),  # frame 0 -> id 0
                tr.update([]),                   # frame 1 -> missed=1 (kept)
                tr.update([[14, 12, 20, 20]]),  # frame 2 -> re-matched id 0!
                tr.trails[0],
                tr.update([]),                   # frame 3 -> missed=1
                tr.update([]),                   # frame 4 -> missed=2
                tr.update([]),                   # frame 5 -> missed=3 > 2 -> pruned!
                tr.update([[14, 12, 20, 20]]),  # frame 6 -> new id 1!
            )
        )(ns["TrailTracker"](max_dist=50, max_missed=2)),
    )
    if not probe.ok:
        return _fail("ai2h03", res, "TrailTracker raised an error on occlusion/expiry simulation.")
    f0, _, f2, trail0, _, _, _, f6 = probe.return_value
    if f0[0][4] != 0 or f2[0][4] != 0 or len(trail0) != 2 or f6[0][4] != 1:
        return _fail("ai2h03", res, "Keep ID 0 across max_missed=2 empty frames, log trail points, and expire only when missed > max_missed.")
    return _pass(
        "ai2h03",
        res,
        "Occlusion-tolerant TrailTracker verified!",
        tracks=[{"id": 0, "trail": [[20, 20], [24, 22], [30, 24]], "box": [20, 14, 20, 20]}],
        frame_w=80,
        frame_h=60,
    )


def _val_ai2h04(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai2h04", res, "Define class TrafficCounter.")
    probe = _probe(
        code,
        lambda ns: (
            lambda tc: [
                tc.process([[10, 80, 20, 20, 1], [50, 95, 20, 20, 2]]),   # cy: 90 (<100), 105 (>=100) -> 1
                tc.process([[10, 95, 20, 20, 1], [50, 110, 20, 20, 2]]),  # cy: 105, 120 -> 2 (no double count!)
                tc.process([[50, 120, 20, 20, 2]]),                       # still 2
            ]
        )(ns["TrafficCounter"](100)),
    )
    if not probe.ok or probe.return_value != [1, 2, 2]:
        return _fail("ai2h04", res, "Count each unique obj_id strictly once when cy >= line_y.")
    return _pass("ai2h04", res, "TrafficCounter anti-double-count verified!")


def _val_ai2h05(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai2h05", res, "Define class HandDetector.")
    h = ai_vision.make_hand_landmarks([False, True, True, False, False])
    probe = _probe(code, lambda ns: ns["HandDetector"]().find_position(h, 100, 100))
    if not probe.ok or not isinstance(probe.return_value, dict):
        return _fail("ai2h05", res, "find_position must return {'lm_list', 'bbox', 'palm'}.")
    out = probe.return_value
    if len(out.get("lm_list", [])) != 21 or len(out.get("bbox", ())) != 4 or len(out.get("palm", ())) != 2:
        return _fail("ai2h05", res, "Include all 21 landmarks, 4-tuple bbox, and 2-tuple palm center.")
    return _pass("ai2h05", res, "HandDetector bbox & palm center verified!", ar_mode="hand", fingers=[0, 1, 1, 0, 0])


def _val_ai2h06(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_call(res.tree, "enumerate"):
        return _fail("ai2h06", res, "Use enumerate(hand_lms.landmark) inside fingers_up().")
    r_hand = ai_vision.make_hand_landmarks([True, True, False, False, False], handedness="Right")
    l_hand = ai_vision.make_hand_landmarks([True, False, True, False, True], handedness="Left")
    probe = _probe(
        code,
        lambda ns: (
            ns["fingers_up"](r_hand, 200, 200, "Right"),
            ns["fingers_up"](l_hand, 200, 200, "Left"),
        ),
    )
    if not probe.ok or probe.return_value != ([1, 1, 0, 0, 0], [1, 0, 1, 0, 1]):
        return _fail("ai2h06", res, "Mirror thumb comparison (x4 > x3 for Right, x4 < x3 for Left) and check tips [8,12,16,20].")
    return _pass("ai2h06", res, "Right & Left 5-finger detector verified!", ar_mode="hand", fingers=[1, 1, 0, 0, 0])


def _val_ai2h07(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai2h07", res, "Define class VirtualPainter.")
    probe = _probe(
        code,
        lambda ns: (
            lambda vp: (
                vp.step([0, 1, 1, 0, 0], 500, 50),   # SELECTION -> blue (255, 0, 0)
                vp.step([0, 1, 0, 0, 0], 100, 100),  # DRAWING start -> sets xp,yp=(100,100), 0 strokes
                vp.step([0, 1, 0, 0, 0], 120, 120),  # DRAWING move -> 1 stroke ((100,100),(120,120),(255,0,0))
                vp.step([0, 1, 1, 0, 0], 900, 50),   # SELECTION -> resets xp,yp=(0,0) + eraser (0,0,0)
                vp.step([0, 1, 0, 0, 0], 300, 300),  # DRAWING new start -> MUST NOT connect from (120,120) to (300,300)!
                vp.strokes,
                vp.color,
            )
        )(ns["VirtualPainter"]()),
    )
    if not probe.ok:
        return _fail("ai2h07", res, "VirtualPainter raised an error on gesture transition test.")
    strokes = probe.return_value[5]
    color = probe.return_value[6]
    if len(strokes) != 1 or strokes[0] != ((100, 100), (120, 120), (255, 0, 0)) or color != (0, 0, 0):
        return _fail("ai2h07", res, "Reset (xp, yp)=(0, 0) on SELECTION/IDLE so switching modes never draws a stray connecting line.")
    return _pass("ai2h07", res, "Stateful VirtualPainter drew with zero stray lines!", ar_mode="painter", fingers=[0, 1, 0, 0, 0])


def _val_ai2h08(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    frame = np.full((6, 6, 3), 100, dtype=np.uint8)
    canvas = np.zeros((6, 6, 3), dtype=np.uint8)
    canvas[2, 2] = [100, 200, 0]
    probe = _probe(code, lambda ns: ns["alpha_composite"](frame, canvas, alpha=0.5))
    if not probe.ok or not isinstance(probe.return_value, np.ndarray):
        return _fail("ai2h08", res, "Return blended uint8 BGR NumPy array.")
    out = probe.return_value
    if out[2, 2].tolist() != [100, 150, 50] or out[0, 0].tolist() != [100, 100, 100]:
        return _fail("ai2h08", res, "Blend only non-black canvas pixels with frame*(1-alpha) + canvas*alpha.")
    return _pass(
        "ai2h08",
        res,
        "Alpha-masked canvas compositing verified!",
        before_frame=ai_vision.serialize_vision_frame(frame),
        after_frame=ai_vision.serialize_vision_frame(out),
    )


def _val_ai2h09(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    f_flat = ai_vision.make_face_mesh_landmarks(tilt_deg=0.0)
    f_tilt = ai_vision.make_face_mesh_landmarks(tilt_deg=30.0)
    probe = _probe(
        code,
        lambda ns: (
            ns["head_geometry"](f_flat, 200, 200),
            ns["head_geometry"](f_tilt, 200, 200),
        ),
    )
    if not probe.ok or probe.return_value[0] != (36.0, 0.0) or abs(probe.return_value[1][1] - 30.0) > 1.0:
        return _fail("ai2h09", res, "Compute Euclidean distance and atan2 tilt angle in degrees between landmarks 33 and 263.")
    return _pass("ai2h09", res, "Inter-eye distance & head tilt geometry verified!", ar_mode="face_mesh")


def _val_ai2h10(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    frame = np.full((24, 24, 3), [120, 130, 140], dtype=np.uint8)
    sprite = np.zeros((6, 6, 3), dtype=np.uint8)
    sprite[1:5, 1:5] = [180, 105, 255]
    edge_face = ai_vision.make_face_mesh_landmarks(cx=0.05, cy=0.05)  # near top-left corner!
    probe = _probe(code, lambda ns: ns["apply_pig_nose"](frame, sprite, edge_face))
    if not probe.ok or not isinstance(probe.return_value, np.ndarray) or probe.return_value.shape != frame.shape:
        return _fail("ai2h10", res, "Clamp ROI and sprite slices so corner-edge faces never crash or change shape.")
    if int(probe.return_value[1, 1, 2]) != 255:
        return _fail("ai2h10", res, "Paste visible portion of the resized Pig Nose near the frame edge.")
    return _pass("ai2h10", res, "Edge-safe Pig Nose filter handled corner clipping!", ar_mode="pig")


def _val_ai2h11(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai2h11", res, "Define class FacialAreaAnalyzer.")
    f = ai_vision.make_face_mesh_landmarks(mouth_open_pct=20.0, left_eye_pct=6.0, right_eye_pct=6.0)
    probe = _probe(code, lambda ns: ns["FacialAreaAnalyzer"]().analyze(f, 200, 200))
    if not probe.ok or not isinstance(probe.return_value, dict):
        return _fail("ai2h11", res, "analyze() must return dict with face_area, lips_pct, left_eye_pct, right_eye_pct.")
    out = probe.return_value
    if out.get("face_area") != 4941 or not (5.0 <= out.get("lips_pct", 0) <= 15.0):
        return _fail("ai2h11", res, "Compute boundingRect area for oval, lips, left_eye, and right_eye.")
    return _pass("ai2h11", res, "4-zone Facial Area partition verified!", ar_mode="face_mesh")


def _val_ai2h12(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai2h12", res, "Define class DragonFilterEngine.")
    faces = [
        ai_vision.make_face_mesh_landmarks(scale=0.5),
        ai_vision.make_face_mesh_landmarks(scale=1.5),
        ai_vision.make_face_mesh_landmarks(scale=0.8),
        ai_vision.make_face_mesh_landmarks(scale=1.1),
    ]
    probe = _probe(code, lambda ns: ns["DragonFilterEngine"](max_faces=3).select_targets(faces, 200, 200))
    if not probe.ok or len(probe.return_value) != 3:
        return _fail("ai2h12", res, "Return up to max_faces=3 face targets.")
    areas = [t["face_area"] for t in probe.return_value]
    if areas != sorted(areas, reverse=True) or areas[0] < areas[1]:
        return _fail("ai2h12", res, "Sort selected faces by descending face_area (largest first).")
    return _pass("ai2h12", res, "Multi-face DragonFilterEngine prioritized largest faces!", ar_mode="dragon", mouth_open=True)


def _val_ai2h13(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    cases = [
        (ai_vision.make_face_mesh_landmarks(mouth_open_pct=22.0, left_eye_pct=2.0, right_eye_pct=7.0, scale=0.6), {"mouth": "OPEN", "left_eye": "CLOSE", "right_eye": "OPEN"}),
        (ai_vision.make_face_mesh_landmarks(mouth_open_pct=10.0, left_eye_pct=6.5, right_eye_pct=3.0, scale=1.8), {"mouth": "CLOSE", "left_eye": "OPEN", "right_eye": "CLOSE"}),
    ]
    probe = _probe(code, lambda ns: [ns["check_face_parts"](fl, 300, 300) for fl, _ in cases])
    if not probe.ok or probe.return_value != [exp for _, exp in cases]:
        return _fail("ai2h13", res, "Use scale-invariant (part_h / face_h) * 100 > thresh so close-up and far faces both work.")
    return _pass("ai2h13", res, "Scale-invariant Mouth & Eye detector passed 0.6x and 1.8x scales!", ar_mode="dragon", mouth_open=True)


def _val_ai2h14(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai2h14", res, "Define class DragonFireAnimator.")
    stream = [25.0, 20.0, 10.0, 30.0]
    probe = _probe(
        code,
        lambda ns: (
            lambda anim: [(anim.step(ai_vision.make_face_mesh_landmarks(mouth_open_pct=p), 200), anim.streak) for p in stream]
        )(ns["DragonFireAnimator"]()),
    )
    if not probe.ok:
        return _fail("ai2h14", res, "DragonFireAnimator.step() raised an error.")
    expected = [((True, 2.5), 1), ((True, 2.0), 2), ((False, 0.0), 0), ((True, 3.0), 1)]
    if probe.return_value != expected:
        return _fail("ai2h14", res, "Increment streak + scale fire on mouth > 15%, and reset streak=0 on CLOSE.")
    return _pass("ai2h14", res, "Dynamic Dragon Fire streak & intensity verified!", ar_mode="dragon", mouth_open=True)


def _val_ai2h15(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_attr_call(res.tree, "hypot"):
        return _fail("ai2h15", res, "Use math.hypot for pinch and nearest-box distance.")
    pinch_hand = ai_vision.make_hand_landmarks([True, True, False, False, False], tip_x=0.40, tip_y=0.54)
    # In make_hand_landmarks Right thumb tip 4 is at (0.40, 0.54) -> distance to index (0.40, 0.54) is 0 < 25!
    open_hand = ai_vision.make_hand_landmarks([False, True, False, False, False], tip_x=0.80, tip_y=0.10)
    boxes = [[10, 10, 20, 20, 3], [70, 90, 20, 20, 7]]
    probe = _probe(
        code,
        lambda ns: (
            ns["pinch_lock"](pinch_hand, boxes, 200, 200, 25),
            ns["pinch_lock"](open_hand, boxes, 200, 200, 25),
            ns["pinch_lock"](pinch_hand, [], 200, 200, 25),
        ),
    )
    if not probe.ok or probe.return_value != (7, None, None):
        return _fail("ai2h15", res, "Lock onto nearest tracked obj_id (7) only when dist(4, 8) < pinch_thresh.")
    return _pass(
        "ai2h15",
        res,
        "Pinch-Lock hand gesture fused with Object Tracker!",
        tracks=[{"id": 7, "trail": [[80, 100]], "box": [70, 90, 20, 20]}],
        frame_w=200,
        frame_h=200,
    )


def _val_ai2h16(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai2h16", res, "Define class AIVisionDirector.")
    f_open = ai_vision.make_face_mesh_landmarks(mouth_open_pct=22.0)
    f_closed = ai_vision.make_face_mesh_landmarks(mouth_open_pct=8.0)
    probe = _probe(
        code,
        lambda ns: (
            lambda d: [
                d.run_frame([[10, 10, 20, 20]], [0, 1, 0, 0, 0], f_open, 200, 200),
                d.run_frame([[15, 12, 20, 20], [150, 150, 20, 20]], [0, 1, 1, 0, 0], f_closed, 200, 200),
            ]
        )(ns["AIVisionDirector"]()),
    )
    if not probe.ok:
        return _fail("ai2h16", res, "AIVisionDirector.run_frame raised an error.")
    r1, r2 = probe.return_value
    if r1 != {"ids": [0], "mode": "DRAWING", "fire": True} or r2 != {"ids": [0, 1], "mode": "SELECTION", "fire": False}:
        return _fail("ai2h16", res, "Combine persistent tracker IDs, VirtualPainter mode, and scale-invariant mouth fire trigger.")
    return _pass(
        "ai2h16",
        res,
        "AI 2 Grand Boss Cleared! Full AI Vision Director mastered!",
        ar_mode="dragon",
        mouth_open=True,
        world_patch={"ai2_hard_clear": True},
    )


_AI2_VALIDATORS: dict[str, Callable[[str, ExecutionResult], ValidationResult]] = {
    "ai2n01": _val_ai2n01,
    "ai2n02": _val_ai2n02,
    "ai2n03": _val_ai2n03,
    "ai2n04": _val_ai2n04,
    "ai2n05": _val_ai2n05,
    "ai2n06": _val_ai2n06,
    "ai2n07": _val_ai2n07,
    "ai2n08": _val_ai2n08,
    "ai2n09": _val_ai2n09,
    "ai2n10": _val_ai2n10,
    "ai2n11": _val_ai2n11,
    "ai2n12": _val_ai2n12,
    "ai2n13": _val_ai2n13,
    "ai2n14": _val_ai2n14,
    "ai2n15": _val_ai2n15,
    "ai2n16": _val_ai2n16,
    "ai2h01": _val_ai2h01,
    "ai2h02": _val_ai2h02,
    "ai2h03": _val_ai2h03,
    "ai2h04": _val_ai2h04,
    "ai2h05": _val_ai2h05,
    "ai2h06": _val_ai2h06,
    "ai2h07": _val_ai2h07,
    "ai2h08": _val_ai2h08,
    "ai2h09": _val_ai2h09,
    "ai2h10": _val_ai2h10,
    "ai2h11": _val_ai2h11,
    "ai2h12": _val_ai2h12,
    "ai2h13": _val_ai2h13,
    "ai2h14": _val_ai2h14,
    "ai2h15": _val_ai2h15,
    "ai2h16": _val_ai2h16,
}


def validate_ai2_submission(mode: str, quest_id: str, code: str) -> ValidationResult:
    """Validate an AI 2 Normal or Hard submission using AST + hidden runtime checks."""
    if quest_id not in _AI2_VALIDATORS:
        return ValidationResult(
            passed=False,
            quest_id=quest_id,
            feedback=f"Unknown AI 2 quest id: {quest_id}",
            error_type="UnknownQuestError",
        )
    res = execute_user_code(
        code,
        max_steps=_MAX_STEPS,
        allowed_imports=AI2_ALLOWED_IMPORTS,
    )
    if not res.ok:
        return ValidationResult(
            passed=False,
            quest_id=quest_id,
            feedback=res.error_message or "Your code could not run.",
            stdout=res.stdout,
            error_type=res.error_type,
            error_line=res.error_line,
        )
    return _AI2_VALIDATORS[quest_id](code, res)
