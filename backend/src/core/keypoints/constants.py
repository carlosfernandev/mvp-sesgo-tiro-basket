"""Constants and landmark mappings for pose detection and shooter election."""

from mediapipe.tasks.python.vision import PoseLandmark

# Maximum number of poses requested from MediaPipe per frame.
MAX_DETECTED_POSES = 2

# Minimum fraction of all video frames in which a candidate person must have
# a valid pose to be electable as the shooter.
MIN_SHOOTER_VALID_FRACTION = 0.5

# Minimum mean visibility of the required landmarks (over the candidate's
# valid frames, on their better side) to be electable as the shooter.
MIN_SHOOTER_VISIBILITY = 0.5

# Minimum plausible whole-clip elbow excursion, in degrees, for a candidate
# to be electable as the shooter.
MIN_SHOOTER_EXCURSION_DEG = 30.0

# Landmark triplets per side: (shoulder, elbow, wrist), (hip, knee, ankle),
# (hip, shoulder, elbow). These triplets are fixed by the user.
SIDE_JOINTS = {
    "left": {
        "shoulder": PoseLandmark.LEFT_SHOULDER,
        "elbow": PoseLandmark.LEFT_ELBOW,
        "wrist": PoseLandmark.LEFT_WRIST,
        "hip": PoseLandmark.LEFT_HIP,
        "knee": PoseLandmark.LEFT_KNEE,
        "ankle": PoseLandmark.LEFT_ANKLE,
    },
    "right": {
        "shoulder": PoseLandmark.RIGHT_SHOULDER,
        "elbow": PoseLandmark.RIGHT_ELBOW,
        "wrist": PoseLandmark.RIGHT_WRIST,
        "hip": PoseLandmark.RIGHT_HIP,
        "knee": PoseLandmark.RIGHT_KNEE,
        "ankle": PoseLandmark.RIGHT_ANKLE,
    },
}

REQUIRED_PARTS = ("shoulder", "elbow", "wrist", "hip", "knee", "ankle")
