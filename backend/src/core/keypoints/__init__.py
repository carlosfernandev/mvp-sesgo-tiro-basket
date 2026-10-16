"""Keypoint extraction, normalization, candidate evaluation, and detector options."""

from .candidates import (
    _select_side,
    assess_shooter_candidates,
    elbow_signal_deg,
    print_election_report,
    robust_excursion_deg,
    select_shooter,
    select_side,
    split_person_series,
)
from .constants import (
    MAX_DETECTED_POSES,
    MIN_SHOOTER_EXCURSION_DEG,
    MIN_SHOOTER_VALID_FRACTION,
    MIN_SHOOTER_VISIBILITY,
    REQUIRED_PARTS,
    SIDE_JOINTS,
)
from .detector import (
    _pose_landmarker_options,
    create_pose_landmarker_options,
)
from .models import (
    CandidatoTirador,
    Keypoint,
    PoseFrame,
    ShooterCandidate,
)
from .normalization import (
    calcular_angulo,
    mean_required_visibility,
    to_pixel,
)

__all__ = [
    "Keypoint",
    "PoseFrame",
    "ShooterCandidate",
    "CandidatoTirador",
    "SIDE_JOINTS",
    "REQUIRED_PARTS",
    "MAX_DETECTED_POSES",
    "MIN_SHOOTER_VALID_FRACTION",
    "MIN_SHOOTER_VISIBILITY",
    "MIN_SHOOTER_EXCURSION_DEG",
    "calcular_angulo",
    "to_pixel",
    "mean_required_visibility",
    "split_person_series",
    "assess_shooter_candidates",
    "select_shooter",
    "print_election_report",
    "robust_excursion_deg",
    "elbow_signal_deg",
    "_select_side",
    "select_side",
    "_pose_landmarker_options",
    "create_pose_landmarker_options",
]
