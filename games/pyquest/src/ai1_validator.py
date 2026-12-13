"""AST + runtime anti-bypass validator for AI 1 Normal & Hard quests (ai1n01-ai1n16, ai1h01-ai1h16)."""

from __future__ import annotations

import ast
from typing import Any, Callable

import numpy as np

from games.pyquest.src import ai_vision, cv2_sim
from games.pyquest.src.validator import ValidationResult, _fail, _has_call, _has_node, _pass
from games.shared.sandbox import ExecutionResult, execute_user_code, run_oop_probe

AI1_ALLOWED_IMPORTS = {"math", "random", "numpy", "cv2", "ai_vision"}
_MAX_STEPS = 5000


def _has_import(tree: ast.AST, module_name: str) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.Import) and any(a.name.split(".")[0] == module_name for a in node.names):
            return True
        if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[0] == module_name:
            return True
    return False


def _has_attr_call(tree: ast.AST, attr_name: str) -> bool:
    return any(
        isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == attr_name
        for n in ast.walk(tree)
    )


def _find_classes(tree: ast.Module) -> list[ast.ClassDef]:
    return [stmt for stmt in tree.body if isinstance(stmt, ast.ClassDef)]


def _uses_super_init(cls_node: ast.ClassDef) -> bool:
    return any(
        isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr == "__init__"
        and isinstance(n.func.value, ast.Call)
        and isinstance(n.func.value.func, ast.Name)
        and n.func.value.func.id == "super"
        for n in ast.walk(cls_node)
    )


def _probe(code: str, fn: Callable[[dict[str, Any]], Any]) -> ExecutionResult:
    return run_oop_probe(code, fn, allowed_imports=AI1_ALLOWED_IMPORTS, max_steps=_MAX_STEPS)


def _find_ndarray(ns: dict[str, Any], ndim: int | None = None) -> np.ndarray | None:
    for val in ns.values():
        if isinstance(val, np.ndarray) and (ndim is None or val.ndim == ndim):
            return val
    return None


# =========================================================================
# AI 1 NORMAL VALIDATORS (ai1n01 .. ai1n16)
# =========================================================================

def _val_ai1n01(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, (ast.If, ast.IfExp)):
        return _fail("ai1n01", res, "Use an if condition inside predict_ripe(sweetness, color_score).")
    if "Ripe" not in res.stdout:
        return _fail("ai1n01", res, "Call predict_ripe(8, 7) and print 'Ripe'.")
    probe = _probe(
        code,
        lambda ns: (
            ns["predict_ripe"](8, 7),
            ns["predict_ripe"](7, 6),
            ns["predict_ripe"](6, 9),
            ns["predict_ripe"](9, 5),
        ),
    )
    if not probe.ok or probe.return_value != ("Ripe", "Ripe", "Unripe", "Unripe"):
        return _fail("ai1n01", res, "predict_ripe must return 'Ripe' only when sweetness >= 7 and color_score >= 6.")
    return _pass("ai1n01", res, "Classifier passed all hidden ripeness tests!", world_patch={"ai_visor_stage": 1})


def _val_ai1n02(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.Subscript):
        return _fail("ai1n02", res, "Use list slicing (data[:split] and data[split:]) for train/test split.")
    train = res.namespace.get("train")
    test = res.namespace.get("test")
    if train != [10, 20, 30, 40, 50, 60, 70, 80] or test != [90, 100]:
        return _fail("ai1n02", res, "Split train into the first 8 items and test into the last 2 items.")
    if "8 2 45.0" not in res.stdout:
        return _fail("ai1n02", res, "Print len(train), len(test), and the mean of train (8 2 45.0).")
    return _pass("ai1n02", res, "Dataset split 80/20 verified! Mean of train is 45.0.")


def _val_ai1n03(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai1n03", res, "Define a Robot class first.")
    if "Cobe: scanning 85" not in res.stdout:
        return _fail("ai1n03", res, "Create Robot('Cobe', 60), call recharge(25), and print scan() + battery.")
    probe = _probe(
        code,
        lambda ns: (
            (lambda r: (r.scan(), r.recharge(10), r.battery)[-1::-1])(ns["Robot"]("Alpha", 40)),
        ),
    )
    if not probe.ok or probe.return_value[0] != (50, None, "Alpha: scanning"):
        return _fail("ai1n03", res, "Robot.scan() should return '<name>: scanning' and recharge(amt) must add to self.battery.")
    return _pass("ai1n03", res, "Robot blueprint initialized cleanly!")


def _val_ai1n04(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    classes = {c.name: c for c in _find_classes(res.tree)}
    if "DroneBot" not in classes or not _uses_super_init(classes["DroneBot"]):
        return _fail("ai1n04", res, "Define DroneBot(Robot) and call super().__init__(name, battery).")
    if "Sky 90 25" not in res.stdout:
        return _fail("ai1n04", res, "Create DroneBot('Sky', 90, 10), call fly(15), and print name, battery, altitude.")
    probe = _probe(
        code,
        lambda ns: (
            (lambda d: (d.fly(5), (d.name, d.battery, d.altitude))[1])(ns["DroneBot"]("Aero", 50, 20)),
        ),
    )
    if not probe.ok or probe.return_value[0] != ("Aero", 50, 25):
        return _fail("ai1n04", res, "DroneBot must inherit name & battery via super() and add delta in fly(delta).")
    return _pass("ai1n04", res, "DroneBot inheritance and super().__init__() verified!")


def _val_ai1n05(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_import(res.tree, "numpy"):
        return _fail("ai1n05", res, "Import numpy as np first.")
    if not _has_attr_call(res.tree, "zeros"):
        return _fail("ai1n05", res, "Use np.zeros((3, 3), dtype=int) to create the board.")
    board = res.namespace.get("board")
    if not isinstance(board, np.ndarray) or board.shape != (3, 3) or int(board[1, 1]) != 1 or int(np.sum(board)) != 1:
        return _fail("ai1n05", res, "Keep board as a (3, 3) NumPy array with only center board[1, 1] = 1.")
    if "(3, 3) 1" not in res.stdout:
        return _fail("ai1n05", res, "Print board.shape and int(np.sum(board)).")
    return _pass(
        "ai1n05",
        res,
        "NumPy 3x3 board created!",
        matrix=board.tolist(),
        win_line=None,
    )


def _val_ai1n06(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_import(res.tree, "numpy") or not _has_attr_call(res.tree, "sum"):
        return _fail("ai1n06", res, "Use numpy and np.sum(board, 1) / np.sum(board, 0).")
    if res.stdout.strip() != "1":
        return _fail("ai1n06", res, "Print check_row_col_win(b) -> 1.")
    probe = _probe(
        code,
        lambda ns: [
            ns["check_row_col_win"](np.array([[1, 1, 1], [0, -1, 0], [-1, 0, 0]])),
            ns["check_row_col_win"](np.array([[1, -1, 0], [1, -1, 0], [0, -1, 1]])),
            ns["check_row_col_win"](np.array([[1, -1, 1], [-1, 1, -1], [-1, 1, -1]])),
            ns["check_row_col_win"](np.array([[0, -1, 1], [0, 1, 1], [0, -1, 1]])),
        ],
    )
    if not probe.ok or probe.return_value != [1, -1, 0, 1]:
        return _fail("ai1n06", res, "Check both rows (axis=1) and columns (axis=0) for sum 3 (return 1) and -3 (return -1).")
    return _pass(
        "ai1n06",
        res,
        "Tic-Tac-Toe row & column detector works!",
        matrix=[[1, 1, 1], [0, -1, 0], [-1, 0, 0]],
        win_line=[[0, 0], [0, 1], [0, 2]],
    )


def _val_ai1n07(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_import(res.tree, "cv2") or not _has_attr_call(res.tree, "resize"):
        return _fail("ai1n07", res, "Import cv2 and call cv2.resize(roi, (12, 12)).")
    roi = res.namespace.get("roi")
    resized = res.namespace.get("resized")
    if not isinstance(roi, np.ndarray) or roi.shape != (8, 8, 3):
        return _fail("ai1n07", res, "Slice roi = img[2:10, 4:12] so its shape is (8, 8, 3).")
    if not isinstance(resized, np.ndarray) or resized.shape != (12, 12, 3):
        return _fail("ai1n07", res, "Resize roi to (12, 12) so resized.shape is (12, 12, 3).")
    if "(8, 8, 3) (12, 12, 3)" not in res.stdout:
        return _fail("ai1n07", res, "Print roi.shape and resized.shape.")
    return _pass(
        "ai1n07",
        res,
        "ROI cropped and resized cleanly!",
        before_frame=ai_vision.serialize_vision_frame(ai_vision.make_sample_image("garden")),
        after_frame=ai_vision.serialize_vision_frame(resized),
    )


def _val_ai1n08(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    for fn_name in ("blur", "circle", "bitwise_and"):
        if not _has_attr_call(res.tree, fn_name):
            return _fail("ai1n08", res, f"Call cv2.{fn_name}(...) to smooth and mask the image.")
    masked = res.namespace.get("masked")
    if not isinstance(masked, np.ndarray) or masked.shape != (16, 16, 3) or int(masked[0, 0, 0]) != 0:
        return _fail("ai1n08", res, "Apply the circular mask so corners outside the circle become 0.")
    if "0 180" not in res.stdout:
        return _fail("ai1n08", res, "Print int(masked[0, 0, 0]) and int(masked[8, 8, 0]) -> 0 180.")
    return _pass(
        "ai1n08",
        res,
        "Box blur + circular mask cleaned the noisy center!",
        before_frame=ai_vision.serialize_vision_frame(ai_vision.make_sample_image("noisy")),
        after_frame=ai_vision.serialize_vision_frame(masked),
    )


def _val_ai1n09(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    for fn_name in ("cvtColor", "GaussianBlur", "Canny"):
        if not _has_attr_call(res.tree, fn_name):
            return _fail("ai1n09", res, f"Use cv2.{fn_name}(...) in your edge pipeline.")
    edges = res.namespace.get("edges")
    if not isinstance(edges, np.ndarray) or edges.shape != (16, 16) or int(np.sum(edges > 0)) != 28:
        return _fail("ai1n09", res, "Check your pipeline order: BGR2GRAY -> GaussianBlur((3,3),1) -> Canny(50,50).")
    if "(16, 16) 28" not in res.stdout:
        return _fail("ai1n09", res, "Print gray.shape and int(np.sum(edges > 0)).")
    return _pass(
        "ai1n09",
        res,
        "Canny edges extracted cleanly from grayscale!",
        before_frame=ai_vision.serialize_vision_frame(ai_vision.make_sample_image("garden")),
        after_frame=ai_vision.serialize_vision_frame(edges),
    )


def _val_ai1n10(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    for fn_name in ("inRange", "medianBlur", "adaptiveThreshold", "bilateralFilter", "bitwise_and"):
        if not _has_attr_call(res.tree, fn_name):
            return _fail("ai1n10", res, f"Call cv2.{fn_name}(...) for color detection & cartoonizing.")
    cartoon = res.namespace.get("cartoon")
    if not isinstance(cartoon, np.ndarray) or cartoon.shape != (16, 16, 3):
        return _fail("ai1n10", res, "Build cartoon with shape (16, 16, 3).")
    if "80 (16, 16, 3)" not in res.stdout:
        return _fail("ai1n10", res, "Print int(np.sum(mask > 0)) and cartoon.shape -> 80 (16, 16, 3).")
    return _pass(
        "ai1n10",
        res,
        "Color mask & Cartoonizer complete!",
        before_frame=ai_vision.serialize_vision_frame(ai_vision.make_sample_image("green_leaf")),
        after_frame=ai_vision.serialize_vision_frame(cartoon),
    )


def _val_ai1n11(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    for fn_name in ("readNetFromCaffe", "blobFromImage", "forward", "rectangle"):
        if not _has_attr_call(res.tree, fn_name):
            return _fail("ai1n11", res, f"Use cv2.{fn_name if fn_name in ('rectangle',) else 'dnn.' + fn_name}(...).")
    if "1 [4, 3, 10, 11]" not in res.stdout:
        return _fail("ai1n11", res, "Filter conf > 0.5 and print count + first scaled box: 1 [4, 3, 10, 11].")
    return _pass(
        "ai1n11",
        res,
        "Caffe Face Detector locked onto the face!",
        boxes=[{"x1": 4, "y1": 3, "x2": 10, "y2": 11, "label": "face 95%"}],
        frame_w=16,
        frame_h=16,
    )


def _val_ai1n12(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.For):
        return _fail("ai1n12", res, "Loop over video_detections with a for loop.")
    if res.stdout.strip() != "2":
        return _fail("ai1n12", res, "Print count_face_frames(stream) -> 2.")
    probe = _probe(
        code,
        lambda ns: ns["count_face_frames"](
            [
                ai_vision.make_face_detections([(0.2, 0.1, 0.1, 0.2, 0.2)]),
                ai_vision.make_face_detections([(0.6, 0.1, 0.1, 0.4, 0.4), (0.9, 0.5, 0.5, 0.8, 0.8)]),
                ai_vision.make_face_detections([(0.5, 0.1, 0.1, 0.3, 0.3)]),  # strictly > 0.5
                ai_vision.make_face_detections([(0.77, 0.2, 0.2, 0.6, 0.6)]),
            ],
            min_conf=0.5,
        ),
    )
    if not probe.ok or probe.return_value != 2:
        return _fail("ai1n12", res, "Count each frame at most once when any detection has conf > min_conf.")
    return _pass(
        "ai1n12",
        res,
        "Video stream face counter verified across multi-face frames!",
        boxes=[{"x1": 2, "y1": 2, "x2": 11, "y2": 13, "label": "frame 2/3"}],
        frame_w=16,
        frame_h=16,
    )


def _val_ai1n13(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if "('person', 0.92, [10, 20, 50, 80])" not in res.stdout:
        return _fail("ai1n13", res, "Print detect_objects(d, 100, 100) -> [('person', 0.92, [10, 20, 50, 80])].")
    probe = _probe(
        code,
        lambda ns: ns["detect_objects"](
            ai_vision.make_ssd_detections([(8, 0.75, 0.2, 0.1, 0.6, 0.5), (5, 0.59, 0.0, 0.0, 0.2, 0.2)]),
            200,
            100,
            min_conf=0.6,
        ),
    )
    if not probe.ok or probe.return_value != [("cat", 0.75, [40, 10, 120, 50])]:
        return _fail("ai1n13", res, "Scale normalized box [x1,y1,x2,y2] by [w, h, w, h] and map class_id via MOBILENET_CLASSES.")
    return _pass(
        "ai1n13",
        res,
        "MobileNetSSD object detector active!",
        boxes=[{"x1": 10, "y1": 20, "x2": 50, "y2": 80, "label": "person 92%"}],
        frame_w=100,
        frame_h=100,
        world_patch={"ai_ssd_online": True},
    )


def _val_ai1n14(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if "'person': 2" not in res.stdout or "'cat': 1" not in res.stdout:
        return _fail("ai1n14", res, "Return and print {'person': 2, 'cat': 1}.")
    probe = _probe(
        code,
        lambda ns: ns["count_video_classes"](
            [
                ai_vision.make_ssd_detections([(7, 0.88, 0.1, 0.1, 0.4, 0.4)]),
                ai_vision.make_ssd_detections([(7, 0.60, 0.2, 0.2, 0.5, 0.5), (12, 0.91, 0.5, 0.5, 0.8, 0.8)]),
            ],
            min_conf=0.6,
        ),
    )
    if not probe.ok or probe.return_value != {"car": 2, "dog": 1}:
        return _fail("ai1n14", res, "Tally all detections with conf >= min_conf across every frame.")
    return _pass(
        "ai1n14",
        res,
        "Video SSD tally logged!",
        boxes=[
            {"x1": 10, "y1": 10, "x2": 40, "y2": 40, "label": "person x2"},
            {"x1": 50, "y1": 50, "x2": 80, "y2": 80, "label": "cat x1"},
        ],
        frame_w=100,
        frame_h=100,
    )


def _val_ai1n15(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    for fn_name in ("cvtColor", "readNetFromCaffe", "forward"):
        if not _has_attr_call(res.tree, fn_name):
            return _fail("ai1n15", res, f"Use {fn_name} inside inspect_portrait(img).")
    if "(16, 16, 1, 97.7)" not in res.stdout:
        return _fail("ai1n15", res, "Print inspect_portrait(face_scene) -> (16, 16, 1, 97.7).")
    dark = np.zeros((10, 10, 3), dtype=np.uint8)
    probe = _probe(code, lambda ns: ns["inspect_portrait"](dark))
    if not probe.ok or probe.return_value[0] != 10 or probe.return_value[1] != 10 or probe.return_value[3] != 0.0:
        return _fail("ai1n15", res, "Compute (w, h, face_count, bright_pct) dynamically from the input image.")
    return _pass(
        "ai1n15",
        res,
        "AI 1 Vision Review complete!",
        before_frame=ai_vision.serialize_vision_frame(ai_vision.make_sample_image("face_scene")),
        after_frame=ai_vision.serialize_vision_frame(cv2_sim.cvtColor(ai_vision.make_sample_image("face_scene"), cv2_sim.COLOR_BGR2GRAY)),
    )


def _val_ai1n16(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai1n16", res, "Define class SmartCamera.")
    if "['cat', 'person']" not in res.stdout:
        return _fail("ai1n16", res, "Create SmartCamera(0.6), scan the sample detections, and print ['cat', 'person'].")
    probe = _probe(
        code,
        lambda ns: ns["SmartCamera"](0.75).scan(
            ai_vision.make_ssd_detections([(12, 0.80, 0.1, 0.1, 0.5, 0.5), (5, 0.70, 0.2, 0.2, 0.4, 0.4), (12, 0.90, 0.3, 0.3, 0.7, 0.7)])
        ),
    )
    if not probe.ok or probe.return_value != ["dog"]:
        return _fail("ai1n16", res, "SmartCamera.scan(det) must respect self.min_conf and return sorted unique class labels.")
    return _pass(
        "ai1n16",
        res,
        "AI 1 Exam Passed! Cobe's AI Vision Visor Level 1 is online.",
        boxes=[{"x1": 10, "y1": 10, "x2": 40, "y2": 50, "label": "person"}, {"x1": 50, "y1": 40, "x2": 80, "y2": 80, "label": "cat"}],
        frame_w=100,
        frame_h=100,
        world_patch={"ai1_exam_clear": True},
    )


# =========================================================================
# AI 1 HARD VALIDATORS (ai1h01 .. ai1h16)
# =========================================================================

def _val_ai1h01(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_node(res.tree, ast.FunctionDef):
        return _fail("ai1h01", res, "Define evaluate_accuracy(y_true, y_pred).")
    probe = _probe(
        code,
        lambda ns: [
            ns["evaluate_accuracy"]([1, 0, 1, 1], [1, 1, 1, 0]),
            ns["evaluate_accuracy"]([1, 1, 0], [1, 1, 0]),
            ns["evaluate_accuracy"]([], []),
        ],
    )
    if not probe.ok or probe.return_value != [50.0, 100.0, 0.0]:
        return _fail("ai1h01", res, "Compute exact percentage accuracy rounded to 1 decimal, returning 0.0 when empty.")
    return _pass("ai1h01", res, "Hidden accuracy suite passed (50.0%, 100.0%, empty=0.0%).")


def _val_ai1h02(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    probe = _probe(
        code,
        lambda ns: [
            ns["minmax_scale"]([10, 20, 30]),
            ns["minmax_scale"]([5, 5, 5]),
            ns["minmax_scale"]([]),
            ns["minmax_scale"]([2, 4, 8]),
        ],
    )
    if not probe.ok or probe.return_value != [[0.0, 0.5, 1.0], [0.0, 0.0, 0.0], [], [0.0, 0.33, 1.0]]:
        return _fail("ai1h02", res, "Handle normal lists, constant lists ([0.0]*n), and empty lists ([]).")
    return _pass("ai1h02", res, "Zero-safe MinMax scaler verified!")


def _val_ai1h03(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai1h03", res, "Define class Character.")
    probe = _probe(
        code,
        lambda ns: (
            lambda c: (
                c.take_damage(3),  # shielded: 0 dmg
                c.hp,
                c.take_damage(20),  # 15 dmg -> hp 15
                c.hp,
                c.is_dead(),
                c.take_damage(50),  # 45 dmg -> clamped to 0
                c.hp,
                c.is_dead(),
            )
        )(ns["Character"](30, 5)),
    )
    if not probe.ok or probe.return_value[1] != 30 or probe.return_value[3] != 15 or probe.return_value[4] is not False or probe.return_value[6] != 0 or probe.return_value[7] is not True:
        return _fail("ai1h03", res, "Subtract max(0, dmg - self.shield), clamp hp >= 0, and return hp <= 0 in is_dead().")
    return _pass("ai1h03", res, "Character armored combat math verified!")


def _val_ai1h04(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    classes = {c.name: c for c in _find_classes(res.tree)}
    for name in ("Entity", "Player", "Enemy"):
        if name not in classes:
            return _fail("ai1h04", res, f"Define class {name}.")
    if not classes["Player"].bases or not classes["Enemy"].bases:
        return _fail("ai1h04", res, "Player and Enemy must inherit from Entity.")
    probe = _probe(
        code,
        lambda ns: (
            lambda p, e: (p.turn(), e.turn(p), p.hp, e.turn(p), e.turn(p), p.hp)
        )(ns["Player"]("Cobe", 12), ns["Enemy"]("Bug", 15)),
    )
    if not probe.ok or probe.return_value[0] != "heal" or probe.return_value[1] != "attack" or probe.return_value[2] != 7 or probe.return_value[5] != 0:
        return _fail("ai1h04", res, "Player.turn() must heal +5 ('heal') and Enemy.turn(target) must deal 10 floored at 0 ('attack').")
    return _pass("ai1h04", res, "Polymorphic Entity hierarchy verified!")


def _val_ai1h05(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_import(res.tree, "numpy"):
        return _fail("ai1h05", res, "Import numpy as np.")
    sample = np.array([[[10, 20, 30], [10, 20, 30]], [[10, 20, 30], [10, 20, 30]]], dtype=np.uint8)
    probe = _probe(code, lambda ns: ns["bgr_stats"](sample))
    if not probe.ok or not isinstance(probe.return_value, tuple) or len(probe.return_value) != 2:
        return _fail("ai1h05", res, "Return (rgb_array, [r_mean, g_mean, b_mean]).")
    rgb, means = probe.return_value
    if not isinstance(rgb, np.ndarray) or rgb.shape != (2, 2, 3) or int(rgb[0, 0, 0]) != 30 or means != [30.0, 20.0, 10.0]:
        return _fail("ai1h05", res, "Swap BGR->RGB via [:, :, ::-1] and compute channel means along axis=(0, 1).")
    return _pass("ai1h05", res, "3D BGR->RGB NumPy tensor conversion verified!", matrix=rgb[:, :, 0].tolist())


def _val_ai1h06(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_import(res.tree, "numpy"):
        return _fail("ai1h06", res, "Use numpy operations (np.sum, np.diag).")
    boards = [
        (np.array([[1, 1, 1], [-1, 0, -1], [0, 0, 0]]), "P1"),
        (np.array([[-1, 1, 0], [1, -1, 0], [0, 1, -1]]), "P2"),
        (np.array([[0, 1, -1], [1, -1, 1], [-1, 0, 0]]), "P2"),
        (np.array([[1, -1, 1], [1, -1, -1], [-1, 1, 1]]), "Draw"),
        (np.array([[1, 0, -1], [0, 1, 0], [0, 0, 0]]), "Ongoing"),
    ]
    probe = _probe(code, lambda ns: [ns["check_tictactoe"](b) for b, _ in boards])
    if not probe.ok or probe.return_value != [exp for _, exp in boards]:
        return _fail("ai1h06", res, "Check rows, columns, BOTH diagonals, Draw (no 0s), and Ongoing across all boards.")
    return _pass(
        "ai1h06",
        res,
        "Full NumPy Tic-Tac-Toe Judge passed all 5 hidden board states!",
        matrix=boards[2][0].tolist(),
        win_line=[[0, 2], [1, 1], [2, 0]],
    )


def _val_ai1h07(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _has_attr_call(res.tree, "flip") or not _has_attr_call(res.tree, "clip"):
        return _fail("ai1h07", res, "Use cv2.flip(...) and np.clip(..., 0, 255).")
    img = np.full((10, 10, 3), 240, dtype=np.uint8)
    img[2:6, 2:6] = [10, 20, 30]
    probe = _probe(code, lambda ns: ns["augment_image"](img, (-4, 2, 8, 12), 1, 30))
    if not probe.ok or not isinstance(probe.return_value, np.ndarray) or probe.return_value.dtype != np.uint8:
        return _fail("ai1h07", res, "Return a uint8 NumPy array clipped to [0, 255].")
    if probe.return_value.shape != (8, 8, 3) or int(probe.return_value.max()) != 255:
        return _fail("ai1h07", res, "Clamp box coordinates to image dimensions and clip brightness without uint8 overflow.")
    return _pass(
        "ai1h07",
        res,
        "Bounds-safe augmentation pipeline passed!",
        before_frame=ai_vision.serialize_vision_frame(img),
        after_frame=ai_vision.serialize_vision_frame(probe.return_value),
    )


def _val_ai1h08(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    for forbidden in ("blur", "boxFilter", "GaussianBlur", "medianBlur"):
        if _has_attr_call(res.tree, forbidden):
            return _fail("ai1h08", res, f"Do not call cv2.{forbidden}() in Hard mode! Compute the 3x3 average with NumPy.")
    spike = np.zeros((5, 5), dtype=np.uint8)
    spike[2, 2] = 90
    probe = _probe(code, lambda ns: ns["box_blur_3x3"](spike))
    if not probe.ok or not isinstance(probe.return_value, np.ndarray) or probe.return_value.shape != (5, 5):
        return _fail("ai1h08", res, "box_blur_3x3(gray) must return a 2D uint8 array of the same shape.")
    if int(probe.return_value[2, 2]) != 10 or int(probe.return_value[1, 1]) != 10 or int(probe.return_value[0, 0]) != 0:
        return _fail("ai1h08", res, "Use edge-padded 3x3 neighborhood averaging rounded to uint8.")
    return _pass(
        "ai1h08",
        res,
        "Pure-NumPy 3x3 convolution blur matches reference!",
        before_frame=ai_vision.serialize_vision_frame(spike),
        after_frame=ai_vision.serialize_vision_frame(probe.return_value),
    )


def _val_ai1h09(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if _has_attr_call(res.tree, "cvtColor"):
        return _fail("ai1h09", res, "Compute luminosity grayscale manually with NumPy weights (0.114*B + 0.587*G + 0.299*R) instead of cv2.cvtColor.")
    if not _has_attr_call(res.tree, "Canny") or not _has_attr_call(res.tree, "findContours"):
        return _fail("ai1h09", res, "Call cv2.Canny and cv2.findContours.")
    img = np.zeros((16, 16, 3), dtype=np.uint8)
    img[4:12, 4:12] = [200, 200, 200]
    probe = _probe(code, lambda ns: ns["count_edge_contours"](img, 60))
    if not probe.ok or probe.return_value != 1:
        return _fail("ai1h09", res, "Expected 1 outer edge contour for the centered square.")
    return _pass("ai1h09", res, "Manual luminosity grayscale + Canny contour count verified!")


def _val_ai1h10(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    img = ai_vision.make_sample_image("green_leaf")
    probe = _probe(code, lambda ns: ns["quantize_cartoon"](img))
    if not probe.ok or not isinstance(probe.return_value, tuple) or len(probe.return_value) != 2:
        return _fail("ai1h10", res, "Return (dominant_channel, cartoon_img).")
    dom, cartoon = probe.return_value
    if dom != "Green" or not isinstance(cartoon, np.ndarray) or cartoon.shape != img.shape:
        return _fail("ai1h10", res, "Return 'Green' for green_leaf and quantized BGR image.")
    red_img = np.full((8, 8, 3), [10, 20, 220], dtype=np.uint8)
    probe2 = _probe(code, lambda ns: ns["quantize_cartoon"](red_img))
    if not probe2.ok or probe2.return_value[0] != "Red":
        return _fail("ai1h10", res, "Dominant channel must dynamically check BGR channel means.")
    return _pass(
        "ai1h10",
        res,
        "Color quantizer + dominant channel verified!",
        before_frame=ai_vision.serialize_vision_frame(img),
        after_frame=ai_vision.serialize_vision_frame(cartoon),
    )


def _val_ai1h11(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    probe = _probe(
        code,
        lambda ns: (
            round(ns["compute_iou"]([0, 0, 10, 10], [5, 0, 15, 10]), 3),
            round(ns["compute_iou"]([0, 0, 4, 4], [10, 10, 14, 14]), 3),
            len(ns["nms_filter"]([(0.9, [0, 0, 10, 10]), (0.8, [1, 0, 11, 10]), (0.7, [30, 30, 40, 40])], 0.5)),
        ),
    )
    if not probe.ok or probe.return_value != (0.333, 0.0, 2):
        return _fail("ai1h11", res, "Check IoU overlap math (0.333, 0.0) and NMS suppression (keeps 2 boxes).")
    return _pass(
        "ai1h11",
        res,
        "IoU & Non-Max Suppression eliminated duplicate detections!",
        boxes=[{"x1": 0, "y1": 0, "x2": 10, "y2": 10, "label": "kept 0.90"}, {"x1": 30, "y1": 30, "x2": 40, "y2": 40, "label": "kept 0.70"}],
        frame_w=50,
        frame_h=50,
    )


def _val_ai1h12(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai1h12", res, "Define class VideoFaceMonitor.")
    stream = [
        None,
        ai_vision.make_face_detections([(0.40, 0.1, 0.1, 0.3, 0.3)]),
        ai_vision.make_face_detections([(0.90, 0.0, 0.0, 0.5, 0.4), (0.80, 0.5, 0.5, 1.0, 1.0)]),
        ai_vision.make_face_detections([(0.70, 0.2, 0.2, 0.6, 0.7)]),
    ]
    probe = _probe(code, lambda ns: ns["VideoFaceMonitor"]().process_stream(stream, 100, 100, 0.5))
    if not probe.ok or probe.return_value != {"peak_faces": 2, "first_frame": 2, "avg_area": 2166.7}:
        return _fail("ai1h12", res, "Skip None frames, track peak_faces, first_frame index, and average area of conf > min_conf boxes.")
    return _pass("ai1h12", res, "VideoFaceMonitor handled None frames and stats accurately!")


def _val_ai1h13(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    d = ai_vision.make_ssd_detections([(15, 0.92, 0.1, 0.1, 0.4, 0.4), (8, 0.81, 0.2, 0.2, 0.5, 0.5), (5, 0.70, 0.3, 0.3, 0.6, 0.6)])
    probe = _probe(
        code,
        lambda ns: ns["top_k_ssd"](d, {"person": 0.8, "cat": 0.7, "bottle": 0.75}, k=2),
    )
    if not probe.ok or probe.return_value != [("person", 0.92), ("cat", 0.81)]:
        return _fail("ai1h13", res, "Filter by per-class thresholds, sort by descending confidence, and slice [:k].")
    return _pass("ai1h13", res, "Top-K per-class MobileNetSSD filter verified!")


def _val_ai1h14(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai1h14", res, "Define class ZoneIntrusionDetector.")
    d_in = ai_vision.make_ssd_detections([(15, 0.90, 0.2, 0.2, 0.6, 0.6), (8, 0.85, 0.8, 0.8, 0.9, 0.9)])
    d_out = ai_vision.make_ssd_detections([(15, 0.90, 0.8, 0.8, 0.9, 0.9), (7, 0.95, 0.2, 0.2, 0.6, 0.6)])
    probe = _probe(
        code,
        lambda ns: (
            lambda det: (det.check_frame(d_in, 100, 100), det.check_frame(d_out, 100, 100))
        )(ns["ZoneIntrusionDetector"]((10, 10, 60, 60))),
    )
    if not probe.ok or probe.return_value != (["person"], []):
        return _fail("ai1h14", res, "Flag target classes only when scaled box center falls inside ROI and conf >= min_conf.")
    return _pass(
        "ai1h14",
        res,
        "Spatial ROI intrusion detector verified!",
        boxes=[{"x1": 20, "y1": 20, "x2": 60, "y2": 60, "label": "ALERT: person"}],
        roi=[10, 10, 60, 60],
        frame_w=100,
        frame_h=100,
    )


def _val_ai1h15(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    img = ai_vision.make_sample_image("portrait")
    box = (4, 2, 12, 14)
    probe = _probe(code, lambda ns: ns["portrait_cartoon"](img, box))
    if not probe.ok or not isinstance(probe.return_value, np.ndarray) or probe.return_value.shape != img.shape:
        return _fail("ai1h15", res, "Return a BGR uint8 array with the same shape as img.")
    out = probe.return_value
    if not np.array_equal(out[2:14, 4:12], img[2:14, 4:12]):
        return _fail("ai1h15", res, "Keep pixels strictly unchanged inside person_box.")
    if np.array_equal(out[0:2, 0:4], img[0:2, 0:4]):
        return _fail("ai1h15", res, "Apply cartoon/quantization effect to background pixels outside person_box.")
    return _pass(
        "ai1h15",
        res,
        "Portrait-Focus Cartoonizer keeps the subject crisp!",
        before_frame=ai_vision.serialize_vision_frame(img),
        after_frame=ai_vision.serialize_vision_frame(out),
    )


def _val_ai1h16(code: str, res: ExecutionResult) -> ValidationResult:
    assert res.tree is not None
    if not _find_classes(res.tree):
        return _fail("ai1h16", res, "Define class AIInspector.")
    img = ai_vision.make_sample_image("green_leaf")
    ssd = ai_vision.make_ssd_detections(
        [
            (15, 0.92, 0.1, 0.1, 0.5, 0.5),
            (15, 0.80, 0.12, 0.1, 0.52, 0.5),  # duplicate overlapping person -> NMS suppresses
            (8, 0.75, 0.6, 0.6, 0.9, 0.9),
            (5, 0.30, 0.0, 0.0, 0.2, 0.2),
        ]
    )
    probe = _probe(code, lambda ns: ns["AIInspector"](0.6, 0.5).inspect(img, ssd))
    if not probe.ok or probe.return_value != {"labels": ["cat", "person"], "green_pixels": 80}:
        return _fail("ai1h16", res, "Combine green inRange count (80) with SSD confidence filter + IoU NMS deduplication.")
    return _pass(
        "ai1h16",
        res,
        "AI 1 Hard Final Exam Cleared! Full AIInspector system online.",
        boxes=[{"x1": 10, "y1": 10, "x2": 50, "y2": 50, "label": "person"}, {"x1": 60, "y1": 60, "x2": 90, "y2": 90, "label": "cat"}],
        frame_w=100,
        frame_h=100,
        world_patch={"ai1_hard_clear": True},
    )


_AI1_VALIDATORS: dict[str, Callable[[str, ExecutionResult], ValidationResult]] = {
    "ai1n01": _val_ai1n01,
    "ai1n02": _val_ai1n02,
    "ai1n03": _val_ai1n03,
    "ai1n04": _val_ai1n04,
    "ai1n05": _val_ai1n05,
    "ai1n06": _val_ai1n06,
    "ai1n07": _val_ai1n07,
    "ai1n08": _val_ai1n08,
    "ai1n09": _val_ai1n09,
    "ai1n10": _val_ai1n10,
    "ai1n11": _val_ai1n11,
    "ai1n12": _val_ai1n12,
    "ai1n13": _val_ai1n13,
    "ai1n14": _val_ai1n14,
    "ai1n15": _val_ai1n15,
    "ai1n16": _val_ai1n16,
    "ai1h01": _val_ai1h01,
    "ai1h02": _val_ai1h02,
    "ai1h03": _val_ai1h03,
    "ai1h04": _val_ai1h04,
    "ai1h05": _val_ai1h05,
    "ai1h06": _val_ai1h06,
    "ai1h07": _val_ai1h07,
    "ai1h08": _val_ai1h08,
    "ai1h09": _val_ai1h09,
    "ai1h10": _val_ai1h10,
    "ai1h11": _val_ai1h11,
    "ai1h12": _val_ai1h12,
    "ai1h13": _val_ai1h13,
    "ai1h14": _val_ai1h14,
    "ai1h15": _val_ai1h15,
    "ai1h16": _val_ai1h16,
}


def validate_ai1_submission(mode: str, quest_id: str, code: str) -> ValidationResult:
    """Validate an AI 1 Normal or Hard submission using AST + hidden runtime checks."""
    if quest_id not in _AI1_VALIDATORS:
        return ValidationResult(
            passed=False,
            quest_id=quest_id,
            feedback=f"Unknown AI 1 quest id: {quest_id}",
            error_type="UnknownQuestError",
        )
    res = execute_user_code(
        code,
        max_steps=_MAX_STEPS,
        allowed_imports=AI1_ALLOWED_IMPORTS,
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
    return _AI1_VALIDATORS[quest_id](code, res)
