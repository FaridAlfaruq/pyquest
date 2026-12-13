"""Pure-Python MediaPipe educational shim matching Timedoor AI 2 curriculum APIs."""

from __future__ import annotations

from dataclasses import dataclass, field
from types import SimpleNamespace
from typing import Any


@dataclass
class Landmark:
    """Normalized 3D MediaPipe landmark point in [0.0, 1.0]."""

    x: float
    y: float
    z: float = 0.0


@dataclass
class LandmarkList:
    """Container exposing .landmark list matching MediaPipe NormalizedLandmarkList."""

    landmark: list[Landmark] = field(default_factory=list)


HAND_CONNECTIONS: tuple[tuple[int, int], ...] = (
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20), (0, 17),
)

FACEMESH_FACE_OVAL: tuple[tuple[int, int], ...] = (
    (10, 338), (338, 454), (454, 152), (152, 234), (234, 10),
)
FACEMESH_LIPS: tuple[tuple[int, int], ...] = (
    (61, 13), (13, 291), (291, 14), (14, 61),
)
FACEMESH_LEFT_EYE: tuple[tuple[int, int], ...] = (
    (33, 159), (159, 133), (133, 145), (145, 33),
)
FACEMESH_RIGHT_EYE: tuple[tuple[int, int], ...] = (
    (362, 386), (386, 263), (263, 374), (374, 362),
)
FACEMESH_CONTOURS: tuple[tuple[int, int], ...] = (
    FACEMESH_FACE_OVAL + FACEMESH_LIPS + FACEMESH_LEFT_EYE + FACEMESH_RIGHT_EYE
)
FACEMESH_TESSELATION: tuple[tuple[int, int], ...] = FACEMESH_CONTOURS


class _HandsSim:
    """Stub MediaPipe Hands detector returning sample or pre-injected hand landmarks."""

    def __init__(
        self,
        static_image_mode: bool = False,
        max_num_hands: int = 2,
        min_detection_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
    ) -> None:
        self.max_num_hands = max_num_hands
        self.min_detection_confidence = min_detection_confidence

    def process(self, image: Any) -> SimpleNamespace:
        from games.pyquest.src.ai_vision import make_hand_landmarks

        return SimpleNamespace(multi_hand_landmarks=[make_hand_landmarks([False, True, True, False, False])])


class _FaceMeshSim:
    """Stub MediaPipe FaceMesh detector returning 468-point facial landmark list."""

    def __init__(
        self,
        static_image_mode: bool = False,
        max_num_faces: int = 1,
        min_detection_confidence: float = 0.5,
        min_tracking_confidence: float = 0.5,
    ) -> None:
        self.static_image_mode = static_image_mode
        self.max_num_faces = max_num_faces

    def process(self, image: Any) -> SimpleNamespace:
        from games.pyquest.src.ai_vision import make_face_mesh_landmarks

        return SimpleNamespace(multi_face_landmarks=[make_face_mesh_landmarks()])


def _draw_landmarks(
    image: Any,
    landmark_list: LandmarkList,
    connections: Any = None,
    landmark_drawing_spec: Any = None,
    connection_drawing_spec: Any = None,
) -> Any:
    """Draw landmark dots onto BGR NumPy image."""
    from games.pyquest.src import cv2_sim

    if hasattr(image, "shape"):
        h, w = image.shape[:2]
        for lm in landmark_list.landmark[:25]:
            cx, cy = int(lm.x * w), int(lm.y * h)
            cv2_sim.circle(image, (cx, cy), 1, (0, 255, 0), -1)
    return image


solutions = SimpleNamespace(
    hands=SimpleNamespace(
        Hands=_HandsSim,
        HAND_CONNECTIONS=HAND_CONNECTIONS,
    ),
    face_mesh=SimpleNamespace(
        FaceMesh=_FaceMeshSim,
        FACEMESH_FACE_OVAL=FACEMESH_FACE_OVAL,
        FACEMESH_LIPS=FACEMESH_LIPS,
        FACEMESH_LEFT_EYE=FACEMESH_LEFT_EYE,
        FACEMESH_RIGHT_EYE=FACEMESH_RIGHT_EYE,
        FACEMESH_CONTOURS=FACEMESH_CONTOURS,
        FACEMESH_TESSELATION=FACEMESH_TESSELATION,
    ),
    face_detection=SimpleNamespace(
        FaceDetection=lambda model_selection=0, min_detection_confidence=0.5: SimpleNamespace(
            process=lambda img: SimpleNamespace(detections=[])
        )
    ),
    holistic=SimpleNamespace(
        Holistic=lambda min_detection_confidence=0.5, min_tracking_confidence=0.5: SimpleNamespace(
            process=lambda img: SimpleNamespace()
        ),
        FACEMESH_TESSELATION=FACEMESH_TESSELATION,
        HAND_CONNECTIONS=HAND_CONNECTIONS,
        POSE_CONNECTIONS=(),
    ),
    drawing_utils=SimpleNamespace(draw_landmarks=_draw_landmarks),
    drawing_styles=SimpleNamespace(
        get_default_face_mesh_tesselation_style=lambda: {},
        get_default_face_mesh_contours_style=lambda: {},
    ),
)
