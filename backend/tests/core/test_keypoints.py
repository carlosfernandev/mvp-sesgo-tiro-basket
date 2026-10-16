"""Unit tests for the backend.src.core.keypoints module."""

import io
import math
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

BACKEND_ROOT = Path(__file__).resolve().parents[2]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from src.core.keypoints import (
    CandidatoTirador,
    Keypoint,
    MAX_DETECTED_POSES,
    MIN_SHOOTER_EXCURSION_DEG,
    MIN_SHOOTER_VALID_FRACTION,
    MIN_SHOOTER_VISIBILITY,
    PoseFrame,
    REQUIRED_PARTS,
    SIDE_JOINTS,
    ShooterCandidate,
    _pose_landmarker_options,
    _select_side,
    assess_shooter_candidates,
    calcular_angulo,
    create_pose_landmarker_options,
    elbow_signal_deg,
    mean_required_visibility,
    print_election_report,
    robust_excursion_deg,
    select_shooter,
    select_side,
    split_person_series,
    to_pixel,
)


def _make_dummy_landmarks(shoulder_vis=0.9, elbow_vis=0.9, wrist_vis=0.9,
                          hip_vis=0.9, knee_vis=0.9, ankle_vis=0.9,
                          side="right", elbow_angle_deg=90.0):
    """Build a mock MediaPipe landmark list for testing."""
    # 33 landmarks in MediaPipe pose model
    lms = [SimpleNamespace(x=0.5, y=0.5, z=0.0, visibility=0.1, presence=0.1) for _ in range(33)]
    parts = SIDE_JOINTS[side]

    # Geometry for elbow: vertex at elbow, shoulder and wrist at desired angle
    # e.g. elbow at (100, 100), shoulder at (100, 50), wrist computed from angle
    rad = math.radians(elbow_angle_deg)
    # shoulder straight up: vector (0, -50)
    lms[parts["shoulder"].value] = SimpleNamespace(x=100.0 / 200.0, y=50.0 / 200.0, z=0.0, visibility=shoulder_vis)
    lms[parts["elbow"].value] = SimpleNamespace(x=100.0 / 200.0, y=100.0 / 200.0, z=0.0, visibility=elbow_vis)
    # wrist at angle from (0, -50): (50 * sin(rad), 100 - 50 * cos(rad))
    wx = 100.0 + 50.0 * math.sin(rad)
    wy = 100.0 - 50.0 * math.cos(rad)
    lms[parts["wrist"].value] = SimpleNamespace(x=wx / 200.0, y=wy / 200.0, z=0.0, visibility=wrist_vis)

    lms[parts["hip"].value] = SimpleNamespace(x=0.5, y=0.5, z=0.0, visibility=hip_vis)
    lms[parts["knee"].value] = SimpleNamespace(x=0.5, y=0.7, z=0.0, visibility=knee_vis)
    lms[parts["ankle"].value] = SimpleNamespace(x=0.5, y=0.9, z=0.0, visibility=ankle_vis)
    return lms


class TestKeypointModels(unittest.TestCase):
    def test_keypoint_creation_and_to_pixel(self):
        kp = Keypoint(x=0.25, y=0.5, z=0.1, visibility=0.95, presence=0.9)
        self.assertEqual(kp.x, 0.25)
        self.assertEqual(kp.y, 0.5)
        self.assertEqual(kp.z, 0.1)
        self.assertEqual(kp.visibility, 0.95)
        self.assertEqual(kp.presence, 0.9)
        self.assertEqual(kp.to_pixel(1920, 1080), (480.0, 540.0))

    def test_keypoint_from_landmark(self):
        lm = SimpleNamespace(x=0.4, y=0.6, z=-0.05, visibility=0.88, presence=0.85)
        kp = Keypoint.from_landmark(lm)
        self.assertAlmostEqual(kp.x, 0.4)
        self.assertAlmostEqual(kp.y, 0.6)
        self.assertAlmostEqual(kp.z, -0.05)
        self.assertAlmostEqual(kp.visibility, 0.88)
        self.assertAlmostEqual(kp.presence, 0.85)

    def test_pose_frame(self):
        frame = PoseFrame(frame_index=1, timestamp_ms=33.3)
        self.assertFalse(frame.has_pose)
        frame.keypoints.append(Keypoint(x=0.1, y=0.2))
        self.assertTrue(frame.has_pose)

    def test_candidato_tirador_alias(self):
        self.assertIs(CandidatoTirador, ShooterCandidate)
        cand = CandidatoTirador(
            person_index=0,
            n_frames=10,
            n_valid=10,
            valid_fraction=1.0,
            mean_visibility=0.8,
            excursion_deg=45.0,
            accepted=True,
            reason="ok",
        )
        self.assertEqual(cand.person_index, 0)
        self.assertTrue(cand.accepted)
        with self.assertRaises((AttributeError, TypeError)):
            cand.accepted = False  # frozen dataclass


class TestNormalization(unittest.TestCase):
    def test_to_pixel_scales_axes_independently(self):
        lm = SimpleNamespace(x=0.5, y=0.5)
        self.assertEqual(to_pixel(lm, 1000, 500), (500.0, 250.0))

    def test_mean_required_visibility_empty_and_nones(self):
        self.assertTrue(math.isnan(mean_required_visibility([], "right")))
        self.assertTrue(math.isnan(mean_required_visibility([None, None], "right")))

    def test_mean_required_visibility_valid(self):
        lms = _make_dummy_landmarks(shoulder_vis=0.8, elbow_vis=0.8, wrist_vis=0.8,
                                    hip_vis=0.8, knee_vis=0.8, ankle_vis=0.8, side="left")
        vis = mean_required_visibility([None, lms], "left")
        self.assertAlmostEqual(vis, 0.8)

    def test_calcular_angulo_geometry(self):
        # 90 degrees: (0, 1) - (0, 0) - (1, 0)
        self.assertAlmostEqual(calcular_angulo((0, 1), (0, 0), (1, 0)), 90.0)
        # 180 degrees: (1, 0) - (0, 0) - (-1, 0)
        self.assertAlmostEqual(calcular_angulo((1, 0), (0, 0), (-1, 0)), 180.0)
        # Zero-length raises ValueError
        with self.assertRaises(ValueError):
            calcular_angulo((0, 0), (0, 0), (1, 1))


class TestCandidates(unittest.TestCase):
    def test_split_person_series(self):
        self.assertEqual(split_person_series([]), [])
        p1 = _make_dummy_landmarks()
        p2 = _make_dummy_landmarks()
        frames = [[p1, p2], [p1], []]
        series = split_person_series(frames)
        self.assertEqual(len(series), 2)
        self.assertEqual(series[0], [p1, p1, None])
        self.assertEqual(series[1], [p2, None, None])

    def test_robust_excursion_deg(self):
        self.assertTrue(math.isnan(robust_excursion_deg([])))
        self.assertTrue(math.isnan(robust_excursion_deg([float("nan")] * 5)))
        # Constant signal has 0.0 excursion
        self.assertEqual(robust_excursion_deg([50.0] * 20), 0.0)
        # Normal shot signal: range from 60 to 160 deg
        signal = [60.0, 70.0, 90.0, 120.0, 150.0, 160.0] + [float("nan")]
        self.assertGreater(robust_excursion_deg(signal), 50.0)

    def test_elbow_signal_deg(self):
        lms = _make_dummy_landmarks(elbow_angle_deg=90.0, side="right")
        frames = [None, lms]
        signal = elbow_signal_deg(frames, "right", 200, 200)
        self.assertEqual(len(signal), 2)
        self.assertTrue(math.isnan(signal[0]))
        self.assertAlmostEqual(signal[1], 90.0, places=1)

    def test_assess_shooter_candidates_gates(self):
        # Empty
        self.assertEqual(assess_shooter_candidates([], 200, 200), [])

        # Candidate 0: 0 valid frames
        cands_no_valid = assess_shooter_candidates([[None, None]], 200, 200)
        self.assertEqual(len(cands_no_valid), 1)
        self.assertFalse(cands_no_valid[0].accepted)
        self.assertIn("no valid pose", cands_no_valid[0].reason)

        # Candidate with low fraction (< 0.5)
        p = _make_dummy_landmarks()
        cands_low_frac = assess_shooter_candidates([[p, None, None, None]], 200, 200)
        self.assertFalse(cands_low_frac[0].accepted)
        self.assertIn("below minimum", cands_low_frac[0].reason)

        # Candidate with low visibility (< 0.5)
        p_low_vis = _make_dummy_landmarks(shoulder_vis=0.2, elbow_vis=0.2, wrist_vis=0.2,
                                          hip_vis=0.2, knee_vis=0.2, ankle_vis=0.2)
        cands_low_vis = assess_shooter_candidates([[p_low_vis, p_low_vis]], 200, 200)
        self.assertFalse(cands_low_vis[0].accepted)
        self.assertIn("mean visibility", cands_low_vis[0].reason)

        # Candidate with low excursion (< 30 deg)
        p_const = _make_dummy_landmarks(elbow_angle_deg=90.0)
        cands_low_exc = assess_shooter_candidates([[p_const, p_const, p_const]], 200, 200)
        self.assertFalse(cands_low_exc[0].accepted)
        self.assertIn("excursion", cands_low_exc[0].reason)

        # Candidate valid: good fraction, good visibility, large excursion
        p1 = _make_dummy_landmarks(elbow_angle_deg=60.0)
        p2 = _make_dummy_landmarks(elbow_angle_deg=160.0)
        cands_valid = assess_shooter_candidates([[p1, p2, p1, p2]], 200, 200)
        self.assertTrue(cands_valid[0].accepted)
        self.assertIn("cleared all gates", cands_valid[0].reason)

    def test_select_shooter(self):
        self.assertIsNone(select_shooter([]))

        c1 = ShooterCandidate(0, 10, 10, 1.0, 0.9, 40.0, True, "ok")
        c2 = ShooterCandidate(1, 10, 10, 1.0, 0.9, 75.0, True, "ok")
        c3 = ShooterCandidate(2, 10, 10, 1.0, 0.9, 90.0, False, "rejected")

        # c2 has largest excursion among accepted
        self.assertEqual(select_shooter([c1, c2, c3]), 1)
        # only rejected -> None
        self.assertIsNone(select_shooter([c3]))

    def test_select_side(self):
        # Override bypasses detection
        self.assertEqual(_select_side([], "left"), "left")
        self.assertEqual(_select_side([], "right"), "right")

        # Auto-selection based on mean visibility
        left_better = _make_dummy_landmarks(shoulder_vis=0.9, elbow_vis=0.9, wrist_vis=0.9,
                                            hip_vis=0.9, knee_vis=0.9, ankle_vis=0.9, side="left")
        self.assertEqual(_select_side([left_better], "auto"), "left")

    def test_print_election_report(self):
        buf = io.StringIO()
        old_stdout = sys.stdout
        try:
            sys.stdout = buf
            cands = [ShooterCandidate(0, 5, 5, 1.0, 0.8, 50.0, True, "ok")]
            print_election_report(cands, 0, "auto")
            print_election_report(cands, None, "auto")
            print_election_report(cands, 0, "left")
        finally:
            sys.stdout = old_stdout
        output = buf.getvalue()
        self.assertIn("Selected shooter", output)
        self.assertIn("No shooter elected", output)
        self.assertIn("CLI override", output)


class TestDetector(unittest.TestCase):
    def test_pose_landmarker_options(self):
        opts = create_pose_landmarker_options("/dummy/path/model.task")
        self.assertEqual(opts.base_options.model_asset_path, "/dummy/path/model.task")
        self.assertEqual(opts.num_poses, MAX_DETECTED_POSES)
        self.assertAlmostEqual(opts.min_pose_detection_confidence, 0.5)
        self.assertAlmostEqual(opts.min_pose_presence_confidence, 0.5)
        self.assertAlmostEqual(opts.min_tracking_confidence, 0.5)

        # Legacy alias matches
        opts_alias = _pose_landmarker_options("/dummy/path/model.task")
        self.assertEqual(opts_alias.base_options.model_asset_path, "/dummy/path/model.task")


if __name__ == "__main__":
    unittest.main()
