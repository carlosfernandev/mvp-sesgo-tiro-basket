"""Coordinate normalization, geometry, and landmark visibility utilities."""

import math
from typing import Any, List, Optional, Sequence, Tuple

from .constants import REQUIRED_PARTS, SIDE_JOINTS


def calcular_angulo(
    p1: Sequence[float], p2: Sequence[float], p3: Sequence[float]
) -> float:
    """Angle in degrees at vertex p2 formed by segments p2->p1 and p2->p3.

    Args:
        p1, p2, p3: sequences of 2 floats (x, y) in the same coordinate space.

    Returns:
        The angle in degrees. Exactly 180.0 for collinear-forward geometry.

    Raises:
        ValueError: if either segment has zero length (p1 == p2 or p3 == p2).
    """
    v1 = (float(p1[0]) - float(p2[0]), float(p1[1]) - float(p2[1]))
    v2 = (float(p3[0]) - float(p2[0]), float(p3[1]) - float(p2[1]))
    n1 = math.hypot(v1[0], v1[1])
    n2 = math.hypot(v2[0], v2[1])
    if n1 == 0.0 or n2 == 0.0:
        raise ValueError(
            "Zero-length segment in calcular_angulo: p1=%s p2=%s p3=%s"
            % (tuple(p1), tuple(p2), tuple(p3))
        )
    cos_angle = (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)
    cos_angle = max(-1.0, min(1.0, cos_angle))
    return math.degrees(math.acos(cos_angle))


def to_pixel(landmark: Any, width: float, height: float) -> Tuple[float, float]:
    """Convert a normalized landmark to pixel coordinates.

    MediaPipe normalizes x by frame width and y by frame height, so on a
    non-square frame one normalized unit spans a different number of pixels
    horizontally than vertically. Computing angles on normalized coordinates
    therefore distorts them. All angle math must use these pixel-space points.
    """
    return (float(landmark.x) * width, float(landmark.y) * height)


def mean_required_visibility(
    person_frames: List[Optional[List[Any]]], side: str
) -> float:
    """Mean visibility of the 6 required landmarks on one side, valid frames.

    Args:
        person_frames: one person's series (landmark list or None per frame).
        side: "left" or "right", selecting the SIDE_JOINTS landmarks.

    Returns:
        The mean visibility over the required parts and the valid frames, or
        NaN when the person has no valid frame.
    """
    parts = SIDE_JOINTS[side]
    total = 0.0
    count = 0
    for entry in person_frames:
        if entry is None:
            continue
        try:
            for part in REQUIRED_PARTS:
                total += float(entry[parts[part].value].visibility)
                count += 1
        except (IndexError, AttributeError, TypeError):
            continue
    if count == 0:
        return float("nan")
    return total / count
