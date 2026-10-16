"""Detector configuration and options for MediaPipe PoseLandmarker."""

from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

from .constants import MAX_DETECTED_POSES


def create_pose_landmarker_options(model_path: str) -> vision.PoseLandmarkerOptions:
    """Shared PoseLandmarker options: VIDEO mode, up to MAX_DETECTED_POSES."""
    return vision.PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=model_path),
        running_mode=vision.RunningMode.VIDEO,
        num_poses=MAX_DETECTED_POSES,
        min_pose_detection_confidence=0.5,
        min_pose_presence_confidence=0.5,
        min_tracking_confidence=0.5,
    )


_pose_landmarker_options = create_pose_landmarker_options
