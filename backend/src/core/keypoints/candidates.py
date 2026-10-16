"""Shooter election and candidate evaluation for multi-person clips."""

from typing import Any, Iterable, List, Optional, Sequence

import numpy as np

from .constants import (
    MIN_SHOOTER_EXCURSION_DEG,
    MIN_SHOOTER_VALID_FRACTION,
    MIN_SHOOTER_VISIBILITY,
    REQUIRED_PARTS,
    SIDE_JOINTS,
)
from .models import CandidatoTirador, ShooterCandidate
from .normalization import calcular_angulo, mean_required_visibility, to_pixel


def robust_excursion_deg(values: Iterable[float]) -> float:
    """Robust whole-signal excursion in degrees: p95 minus p5.

    Args:
        values: iterable of floats in degrees (NaN entries are excluded).

    Returns:
        p95 minus p5 over the finite values, or NaN when unmeasurable.
    """
    arr = np.asarray(list(values), dtype=float)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return float("nan")
    return float(np.percentile(arr, 95) - np.percentile(arr, 5))


def elbow_signal_deg(
    person_frames: List[Optional[List[Any]]], side: str, width: float, height: float
) -> List[float]:
    """Per-frame elbow angle in degrees for ONE person's frame series."""
    parts = SIDE_JOINTS[side]
    signal = []
    for entry in person_frames:
        if entry is None:
            signal.append(float("nan"))
            continue
        try:
            s_px = to_pixel(entry[parts["shoulder"].value], width, height)
            e_px = to_pixel(entry[parts["elbow"].value], width, height)
            w_px = to_pixel(entry[parts["wrist"].value], width, height)
            signal.append(calcular_angulo(s_px, e_px, w_px))
        except (ValueError, IndexError, AttributeError, TypeError):
            signal.append(float("nan"))
    return signal


def split_person_series(
    frames_poses: List[List[Any]],
) -> List[List[Optional[Any]]]:
    """Transpose per-frame pose lists into per-person frame series."""
    n_persons = 0
    for poses in frames_poses:
        n_persons = max(n_persons, len(poses))
    series = []
    for p in range(n_persons):
        series.append([poses[p] if p < len(poses) else None for poses in frames_poses])
    return series


def assess_shooter_candidates(
    person_series: List[List[Optional[Any]]], width: float, height: float
) -> List[ShooterCandidate]:
    """Score every candidate person behind the detection-quality gate."""
    candidates = []
    n_frames = len(person_series[0]) if person_series else 0
    for p, frames in enumerate(person_series):
        n_valid = sum(1 for entry in frames if entry is not None)
        valid_fraction = (n_valid / n_frames) if n_frames else 0.0
        excursions = {}
        visibilities = {}
        for side in ("left", "right"):
            excursions[side] = robust_excursion_deg(
                elbow_signal_deg(frames, side, width, height)
            )
            visibilities[side] = mean_required_visibility(frames, side)
        best_side = "left"
        if excursions["right"] == excursions["right"] and (
            not excursions["left"] == excursions["left"]
            or excursions["right"] > excursions["left"]
        ):
            best_side = "right"
        excursion = excursions[best_side]
        visibility = max((v for v in visibilities.values() if v == v), default=float("nan"))

        if n_valid == 0:
            accepted, reason = False, "no valid pose in any frame"
            valid_fraction = 0.0
            visibility = float("nan")
            excursion = float("nan")
        elif valid_fraction < MIN_SHOOTER_VALID_FRACTION:
            accepted = False
            reason = (
                "valid fraction %.2f below minimum %.2f"
                % (valid_fraction, MIN_SHOOTER_VALID_FRACTION)
            )
        elif not visibility == visibility or visibility < MIN_SHOOTER_VISIBILITY:
            accepted = False
            reason = (
                "mean visibility %.3f below minimum %.2f"
                % (visibility, MIN_SHOOTER_VISIBILITY)
            )
        elif not excursion == excursion or excursion < MIN_SHOOTER_EXCURSION_DEG:
            accepted = False
            reason = (
                "excursion %.1f deg below minimum %.1f deg: no shot-like motion"
                % (excursion, MIN_SHOOTER_EXCURSION_DEG)
            )
        else:
            accepted = True
            reason = "cleared all gates (best side '%s')" % best_side

        candidates.append(
            ShooterCandidate(
                person_index=p,
                n_frames=n_frames,
                n_valid=n_valid,
                valid_fraction=valid_fraction,
                mean_visibility=visibility,
                excursion_deg=excursion,
                accepted=accepted,
                reason=reason,
            )
        )
    return candidates


def select_shooter(candidates: Sequence[ShooterCandidate]) -> Optional[int]:
    """Pick the shooter as the ACCEPTED candidate with largest excursion."""
    best = None
    for cand in candidates:
        if not cand.accepted:
            continue
        if best is None or cand.excursion_deg > best.excursion_deg:
            best = cand
    return best.person_index if best is not None else None


def print_election_report(
    candidates: Sequence[ShooterCandidate], winner_index: Optional[int], side: str
) -> None:
    """Print the shooter election, one auditable line per candidate."""
    print(
        "Shooter election (%d candidate%s; UNVALIDATED on real footage, assumes stable person indices):"
        % (len(candidates), "" if len(candidates) == 1 else "s")
    )
    for cand in candidates:
        verdict = "ACCEPTED" if cand.accepted else "REJECTED"
        print(
            "  person %d: %d/%d valid frames (fraction %.2f), mean visibility %.3f, excursion %.1f deg -> %s (%s)."
            % (
                cand.person_index, cand.n_valid, cand.n_frames,
                cand.valid_fraction, cand.mean_visibility,
                cand.excursion_deg, verdict, cand.reason,
            )
        )
    if winner_index is None:
        print(
            "No shooter elected: no candidate cleared the quality and excursion gates, "
            "so the video may contain no shot at all. No rejected person is analyzed as the shooter."
        )
    else:
        accepted = [c for c in candidates if c.accepted]
        best_exc = next(c.excursion_deg for c in accepted if c.person_index == winner_index)
        print(
            "Selected shooter: person %d (largest excursion %.1f deg among %d accepted candidate%s)."
            % (winner_index, best_exc, len(accepted), "" if len(accepted) == 1 else "s")
        )
    if side in ("left", "right"):
        print("Side '%s' is a CLI override: auto-selection is bypassed and applies to the selected person." % side)


def _select_side(frames_landmarks: List[Optional[List[Any]]], side: str) -> str:
    """Choose the dominant side from mean landmark visibility."""
    if side in ("left", "right"):
        print("Using side '%s' (CLI override)." % side)
        return side
    scores = {}
    counts = {}
    for entry in frames_landmarks:
        if entry is None:
            continue
        for candidate in ("left", "right"):
            parts = SIDE_JOINTS[candidate]
            for part in REQUIRED_PARTS:
                lm = entry[parts[part].value]
                scores[candidate] = scores.get(candidate, 0.0) + float(lm.visibility)
                counts[candidate] = counts.get(candidate, 0) + 1
    means = {
        candidate: (
            scores.get(candidate, 0.0) / counts[candidate] if counts.get(candidate) else 0.0
        )
        for candidate in ("left", "right")
    }
    chosen = "left" if means["left"] >= means["right"] else "right"
    print(
        "Auto-selected side '%s' (mean visibility left=%.3f right=%.3f over frames with detection)."
        % (chosen, means["left"], means["right"])
    )
    return chosen


select_side = _select_side
