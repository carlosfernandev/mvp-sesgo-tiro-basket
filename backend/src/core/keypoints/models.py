"""Data models for keypoints, pose frames, and shooter candidates."""

from dataclasses import dataclass, field
from typing import Any, List, Tuple


@dataclass(frozen=True)
class Keypoint:
    """Normalized landmark keypoint with visibility and presence metadata.

    Coordinates x, y, and z are normalized as produced by MediaPipe PoseLandmarker.
    x is normalized by image width, y by image height, and z represents landmark
    depth roughly around the mid-hip point.
    """

    x: float
    y: float
    z: float = 0.0
    visibility: float = 0.0
    presence: float = 0.0

    def to_pixel(self, width: float, height: float) -> Tuple[float, float]:
        """Convert normalized (x, y) coordinates to pixel coordinates."""
        return (self.x * width, self.y * height)

    @classmethod
    def from_landmark(cls, lm: Any) -> "Keypoint":
        """Build a Keypoint instance from a MediaPipe landmark or duck-typed object."""
        return cls(
            x=float(getattr(lm, "x", 0.0)),
            y=float(getattr(lm, "y", 0.0)),
            z=float(getattr(lm, "z", 0.0)),
            visibility=float(getattr(lm, "visibility", 0.0)),
            presence=float(getattr(lm, "presence", 0.0)),
        )


@dataclass
class PoseFrame:
    """Keypoints detected for a person in a single video frame.

    Attributes:
        frame_index: 0-based frame index within the video sequence.
        timestamp_ms: Monotonic millisecond timestamp for this frame.
        keypoints: List of Keypoint objects, or empty list if no pose detected.
    """

    frame_index: int
    timestamp_ms: float = 0.0
    keypoints: List[Keypoint] = field(default_factory=list)

    @property
    def has_pose(self) -> bool:
        """True if any keypoints are present in this frame."""
        return len(self.keypoints) > 0


@dataclass(frozen=True)
class ShooterCandidate:
    """One person assessed for the shooter election, plus the verdict.

    person_index is the MediaPipe pose slot (0-based). n_frames is the clip
    length in frames and n_valid the frames where this person had a pose, so
    valid_fraction is n_valid / n_frames. mean_visibility is the mean required
    landmark visibility over the valid frames on the person's better side.
    excursion_deg is the robust whole-clip elbow excursion in degrees (NaN
    when unmeasurable). accepted tells whether the person cleared every gate,
    and reason is the human-readable why, naming the failed gate and its
    threshold for REJECTED candidates.
    """

    person_index: int
    n_frames: int
    n_valid: int
    valid_fraction: float
    mean_visibility: float
    excursion_deg: float
    accepted: bool
    reason: str


# Spanish alias matching requirements
CandidatoTirador = ShooterCandidate
