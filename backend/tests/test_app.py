"""Unit tests for backend/src/api/app.py Flask application."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# WHY Path(__file__): tests must run from any CWD
# (`python -m unittest discover -s backend/tests -t backend`), so the
# backend/ root is anchored to this file, never to the process CWD.
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

import pandas as pd

from src.api.app import (
    _VIDEO_LOCK,
    _VIDEO_STORE,
    _analyze_upload_bytes,
    _probe_video_bytes,
    _temp_ram_video,
    create_app,
)


class TestApp(unittest.TestCase):
    """Test suite for Flask API endpoints and contracts."""

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.app = create_app(results_dir=self.tmp_dir.name)
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

        # Clean video store between tests
        with _VIDEO_LOCK:
            _VIDEO_STORE.clear()

    def tearDown(self):
        self.tmp_dir.cleanup()
        with _VIDEO_LOCK:
            _VIDEO_STORE.clear()

    def test_health(self):
        """GET /api/health should return 200 and status ok."""
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data.get("status"), "ok")
        self.assertEqual(data.get("results_dir"), os.path.abspath(self.tmp_dir.name))

    def test_analizar_invalid_side_returns_400(self):
        """POST /api/analizar with invalid side returns 400 and error message."""
        # Empty body with invalid side
        res = self.client.post("/api/analizar?side=invalid")
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertEqual(
            data,
            {"error": "invalid side 'invalid'; expected 'auto', 'left', or 'right'"}
        )

        # Another invalid side value
        res = self.client.post("/api/analizar?side=middle")
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertEqual(
            data,
            {"error": "invalid side 'middle'; expected 'auto', 'left', or 'right'"}
        )

        # Empty string side
        res = self.client.post("/api/analizar?side=")
        self.assertEqual(res.status_code, 400)
        data = res.get_json()
        self.assertEqual(
            data,
            {"error": "invalid side ''; expected 'auto', 'left', or 'right'"}
        )

    def test_analizar_side_query_params_validation(self):
        """POST /api/analizar accepts valid side values (auto, left, right)."""
        # When body is empty but side is valid, side check passes and it fails
        # at body reading with 400 'no video bytes received' instead of invalid side.
        for valid_side in ("auto", "left", "right", "LEFT", " Right ", "AUTO"):
            res = self.client.post(f"/api/analizar?side={valid_side}")
            self.assertEqual(res.status_code, 400)
            data = res.get_json()
            self.assertIn("no video bytes received", data.get("error", ""))

    @patch("src.api.app._render_feedback_mp4")
    @patch("src.api.app._analyze_upload_bytes")
    @patch("src.api.app._probe_video_bytes")
    def test_analizar_feedback_false_skips_video_rendering(
        self, mock_probe, mock_analyze, mock_render
    ):
        """POST /api/analizar?feedback=false skips video rendering and returns video_url: null."""
        mock_probe.return_value = (640, 480, 30.0)
        df_mock = pd.DataFrame([
            {
                "frame": 0,
                "timestamp": 0.0,
                "ángulo_codo": 90.0,
                "ángulo_rodilla": 120.0,
                "ángulo_hombro": 45.0,
                "fase_asignada": "preparacion",
            },
            {
                "frame": 1,
                "timestamp": 0.033,
                "ángulo_codo": 100.0,
                "ángulo_rodilla": 130.0,
                "ángulo_hombro": 55.0,
                "fase_asignada": "elevacion",
            },
        ])
        info_mock = {
            "total": 2,
            "fps": 30.0,
            "chosen": "left",
            "missing_pct": 0.0,
        }
        mock_analyze.return_value = (df_mock, info_mock)

        dummy_mp4 = b"fake-mp4-data"
        res = self.client.post(
            "/api/analizar?side=left&feedback=false",
            data=dummy_mp4,
            content_type="video/mp4",
        )
        self.assertEqual(res.status_code, 200)
        data = res.get_json()

        # Verify side was forwarded
        mock_analyze.assert_called_once_with(dummy_mp4, 640, 480, 30.0, side="left")
        # Verify render was NOT called
        mock_render.assert_not_called()

        # Check response contracts
        self.assertIsNone(data.get("video_url"))
        self.assertEqual(data.get("side"), "left")
        self.assertEqual(data.get("frame_count"), 2)
        self.assertEqual(data.get("width"), 640)
        self.assertEqual(data.get("height"), 480)
        self.assertTrue(os.path.isfile(os.path.join(self.app.config["RESULTS_DIR"], data["csv"])))

        # GET video for this session returns 404
        sid = data["id"]
        res_video = self.client.get(f"/api/analizar/{sid}/video")
        self.assertEqual(res_video.status_code, 404)

    @patch("src.api.app._render_feedback_mp4")
    @patch("src.api.app._analyze_upload_bytes")
    @patch("src.api.app._probe_video_bytes")
    def test_analizar_feedback_true_renders_video(
        self, mock_probe, mock_analyze, mock_render
    ):
        """POST /api/analizar?feedback=true renders video and serves it at video_url."""
        mock_probe.return_value = (640, 480, 30.0)
        df_mock = pd.DataFrame([
            {
                "frame": 0,
                "timestamp": 0.0,
                "ángulo_codo": 90.0,
                "ángulo_rodilla": 120.0,
                "ángulo_hombro": 45.0,
                "fase_asignada": "preparacion",
            },
        ])
        info_mock = {
            "total": 1,
            "fps": 30.0,
            "chosen": "right",
            "missing_pct": 0.0,
        }
        mock_analyze.return_value = (df_mock, info_mock)
        mock_render.return_value = b"rendered-h264-mp4-stream"

        dummy_mp4 = b"fake-mp4-data"
        res = self.client.post(
            "/api/analizar?side=right&feedback=true",
            data=dummy_mp4,
            content_type="video/mp4",
        )
        self.assertEqual(res.status_code, 200)
        data = res.get_json()

        mock_analyze.assert_called_once_with(dummy_mp4, 640, 480, 30.0, side="right")
        mock_render.assert_called_once_with(dummy_mp4, 640, 480, info_mock)

        sid = data["id"]
        expected_video_url = f"/api/analizar/{sid}/video"
        self.assertEqual(data.get("video_url"), expected_video_url)
        self.assertEqual(data.get("side"), "right")

        # GET the rendered video
        res_video = self.client.get(expected_video_url)
        self.assertEqual(res_video.status_code, 200)
        self.assertEqual(res_video.data, b"rendered-h264-mp4-stream")
        self.assertEqual(res_video.mimetype, "video/mp4")

    @patch("src.api.app._render_feedback_mp4")
    @patch("src.api.app._analyze_upload_bytes")
    @patch("src.api.app._probe_video_bytes")
    def test_analizar_feedback_falsy_values(
        self, mock_probe, mock_analyze, mock_render
    ):
        """Values ('0', 'no', 'off', 'false') all disable video feedback."""
        mock_probe.return_value = (640, 480, 30.0)
        df_mock = pd.DataFrame([
            {
                "frame": 0,
                "timestamp": 0.0,
                "ángulo_codo": 90.0,
                "ángulo_rodilla": 120.0,
                "ángulo_hombro": 45.0,
                "fase_asignada": "preparacion",
            },
        ])
        info_mock = {"total": 1, "fps": 30.0, "chosen": "right", "missing_pct": 0.0}
        mock_analyze.return_value = (df_mock, info_mock)

        for val in ("0", "no", "off", "false", "FALSE", " No "):
            mock_render.reset_mock()
            res = self.client.post(
                f"/api/analizar?feedback={val}",
                data=b"dummy",
                content_type="video/mp4",
            )
            self.assertEqual(res.status_code, 200)
            data = res.get_json()
            self.assertIsNone(data.get("video_url"))
            mock_render.assert_not_called()

    @patch("src.api.app._PipeDecoder")
    @patch("src.api.app._import_analysis")
    def test_analyze_upload_bytes_passes_side(self, mock_import, mock_decoder_cls):
        """_analyze_upload_bytes passes side parameter to analizar_frames_con_cache."""
        mock_analisis = MagicMock()
        mock_import.return_value = mock_analisis
        mock_decoder = MagicMock()
        mock_decoder.frames_decoded = 1
        mock_decoder.returncode = 0
        mock_decoder_cls.return_value = mock_decoder

        mock_analisis.analizar_frames_con_cache.return_value = (
            pd.DataFrame(),
            {"total": 1, "n_ok": 1, "chosen": "left"},
        )

        df, info = _analyze_upload_bytes(b"data", 640, 480, 30.0, side="left")
        mock_analisis.analizar_frames_con_cache.assert_called_once()
        _, kwargs = mock_analisis.analizar_frames_con_cache.call_args
        self.assertEqual(kwargs.get("side"), "left")

    def test_list_sesiones_empty(self):
        """GET /api/sesiones returns an empty list when no sessions exist."""
        res = self.client.get("/api/sesiones")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json(), [])

    def test_sesion_traversal_rejected(self):
        """Path traversal attempts in session ID must return 400."""
        res = self.client.get("/api/sesiones/..secret")
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.get_json(), {"error": "invalid session id"})

    def test_sesion_not_found(self):
        """GET /api/sesiones/<id> returns 404 for nonexistent sessions."""
        res = self.client.get("/api/sesiones/nonexistent_session")
        self.assertEqual(res.status_code, 404)
        self.assertIn("not found", res.get_json().get("error", ""))

    def test_analizar_video_not_found(self):
        """GET /api/analizar/<id>/video returns 404 for nonexistent id."""
        res = self.client.get("/api/analizar/tiro_unknown_123/video")
        self.assertEqual(res.status_code, 404)

    def test_empty_upload_body_returns_400(self):
        """POST /api/analizar with empty body returns 400."""
        res = self.client.post("/api/analizar", data=b"")
        self.assertEqual(res.status_code, 400)
        self.assertIn("no video bytes received", res.get_json().get("error", ""))

    def test_cors_localhost(self):
        """Origin header from localhost receives CORS response headers."""
        res = self.client.get("/api/health", headers={"Origin": "http://localhost:5173"})
        self.assertEqual(res.headers.get("Access-Control-Allow-Origin"), "http://localhost:5173")

    def test_temp_ram_video_creates_and_unlinks(self):
        """_temp_ram_video creates an ephemeral file in RAM and guarantees unlinking."""
        payload = b"mp4-fake-bytes-123456"
        file_path = None
        with _temp_ram_video(payload) as p:
            file_path = p
            self.assertTrue(os.path.isfile(file_path))
            with open(file_path, "rb") as f:
                self.assertEqual(f.read(), payload)
        # Guaranteed unlinked after exiting context manager
        self.assertFalse(os.path.exists(file_path))

    def test_temp_ram_video_with_existing_path_passthrough(self):
        """_temp_ram_video with an existing string/Path yields it directly without deleting."""
        with tempfile.NamedTemporaryFile(delete=False) as tf:
            tf.write(b"existing-video")
            existing_path = tf.name

        try:
            with _temp_ram_video(existing_path) as p:
                self.assertEqual(p, existing_path)
                self.assertTrue(os.path.isfile(p))
            # Must NOT be deleted because it was passed as a pre-existing path
            self.assertTrue(os.path.isfile(existing_path))
        finally:
            if os.path.exists(existing_path):
                os.unlink(existing_path)

    def test_probe_video_bytes_invalid_raises_value_error(self):
        """_probe_video_bytes raises ValueError when bytes are not a valid MP4."""
        with self.assertRaises(ValueError) as ctx:
            _probe_video_bytes(b"not-a-valid-mp4-file")
        self.assertIn("not an MP4 or undecodable video", str(ctx.exception))

    def _create_session_csv(self, sid="tiro_test"):
        """Create a minimal session directory with angulos_tiro.csv at 30 FPS."""
        session_dir = os.path.join(self.tmp_dir.name, sid)
        os.makedirs(session_dir, exist_ok=True)
        mp_csv = os.path.join(session_dir, "angulos_tiro.csv")
        pd.DataFrame(
            [
                {
                    "frame": i,
                    "timestamp": i / 30.0,
                    "ángulo_codo": 90.0 + i,
                    "ángulo_rodilla": 120.0,
                    "ángulo_hombro": 45.0,
                    "fase_asignada": "preparacion",
                }
                for i in range(10)
            ]
        ).to_csv(mp_csv, index=False)
        return session_dir

    @patch("src.api.app._import_comparacion")
    def test_comparacion_happy_path(self, mock_import_comp):
        """GET /api/sesiones/<sid>/comparacion writes outputs and returns metrics."""
        session_dir = self._create_session_csv("tiro1")
        kinovea_file = os.path.join(session_dir, "kinovea.csv")
        kva_file = os.path.join(session_dir, "kinovea.kva")
        with open(kinovea_file, "w", encoding="utf-8") as f:
            f.write("Time\n")
        with open(kva_file, "w", encoding="utf-8") as f:
            f.write("<KinoveaVideoAnalysis/>")

        df_alineado = pd.DataFrame(
            {
                "frame": [0, 1, 2, 3, 4],
                "timestamp": [0.0, 1 / 30.0, 2 / 30.0, 3 / 30.0, 4 / 30.0],
                "angulo_codo_mediapipe": [90.0, 91.0, 92.0, 93.0, 94.0],
                "angulo_codo_kinovea": [89.0, 90.0, 91.0, 92.0, 93.0],
                "delta_codo": [1.0, 1.0, 1.0, 1.0, 1.0],
            }
        )
        metricas_mock = {
            "n_pares": 5,
            "mae_grados": 1.0,
            "rmse_grados": 1.0,
            "sesgo_grados": 1.0,
            "frame_inicio": 0,
            "frame_fin": 4,
            "icc_2_1": 0.99,
            "icc_2_1_ci95": [0.95, 1.0],
            "icc_2_1_pvalor": 1e-5,
            "frames_descartados": [],
            "n_kinovea": 5,
            "fuente_alineacion": "kva_trackpoints_certificado",
            "certificacion_kva": {"frame_inicio": 0, "frame_fin": 4},
        }
        fake_mod = MagicMock()
        fake_mod.comparar.return_value = (df_alineado, metricas_mock)
        mock_import_comp.return_value = fake_mod

        res = self.client.get(
            "/api/sesiones/tiro1/comparacion?kinovea=kinovea.csv&kva=kinovea.kva"
        )
        self.assertEqual(res.status_code, 200)
        data = res.get_json()

        # WHY assertAlmostEqual on fps: 1 / median(diffs) has float precision
        # around 30.0 depending on CSV roundtrip.
        fake_mod.comparar.assert_called_once()
        args, kwargs = fake_mod.comparar.call_args
        self.assertEqual(args[0], os.path.normpath(kinovea_file))
        self.assertEqual(args[1], os.path.join(session_dir, "angulos_tiro.csv"))
        self.assertAlmostEqual(kwargs["fps"], 30.0, places=5)
        self.assertEqual(kwargs["ruta_kva"], os.path.normpath(kva_file))

        self.assertEqual(data["n_pares"], 5)
        self.assertEqual(data["mae_grados"], 1.0)
        self.assertEqual(data["fuente_alineacion"], "kva_trackpoints_certificado")

        expected_csv = os.path.join(session_dir, "comparacion_codo.csv")
        expected_json = os.path.join(session_dir, "metricas_codo.json")
        self.assertEqual(
            data["outputs"],
            {"comparacion_csv": expected_csv, "metricas_json": expected_json},
        )
        self.assertTrue(os.path.isfile(expected_csv))
        self.assertTrue(os.path.isfile(expected_json))
        with open(expected_json, encoding="utf-8") as f:
            self.assertEqual(json.load(f), metricas_mock)

    def test_comparacion_missing_kinovea_param_returns_400(self):
        """GET /api/sesiones/<sid>/comparacion without kinovea param returns 400."""
        self._create_session_csv("tiro1")
        res = self.client.get("/api/sesiones/tiro1/comparacion")
        self.assertEqual(res.status_code, 400)
        self.assertIn("kinovea", res.get_json().get("error", ""))

    def test_comparacion_traversal_rejected_400(self):
        """Traversal attempts in sid, kinovea, or kva must return 400."""
        self._create_session_csv("tiro1")

        # sid traversal
        res_sid = self.client.get("/api/sesiones/..secret/comparacion?kinovea=k.csv")
        self.assertEqual(res_sid.status_code, 400)

        # kinovea traversal (relative parent and absolute path)
        for bad_kin in ("../outside.csv", "/etc/passwd"):
            res = self.client.get(
                f"/api/sesiones/tiro1/comparacion?kinovea={bad_kin}"
            )
            self.assertEqual(res.status_code, 400)

        # kva traversal (relative parent and absolute path)
        for bad_kva in ("../outside.kva", "/etc/passwd"):
            res = self.client.get(
                f"/api/sesiones/tiro1/comparacion?kinovea=kinovea.csv&kva={bad_kva}"
            )
            self.assertEqual(res.status_code, 400)

    def test_comparacion_missing_session_or_file_returns_404(self):
        """Missing session or missing kinovea file returns 404."""
        res_sid = self.client.get(
            "/api/sesiones/nonexistent/comparacion?kinovea=kinovea.csv"
        )
        self.assertEqual(res_sid.status_code, 404)

        self._create_session_csv("tiro1")
        res_file = self.client.get(
            "/api/sesiones/tiro1/comparacion?kinovea=does_not_exist.csv"
        )
        self.assertEqual(res_file.status_code, 404)

    def test_comparacion_kva_mismatch_returns_422(self):
        """Mismatched .kva frame range vs Kinovea CSV raises ValueError -> 422."""
        session_dir = self._create_session_csv("tiro1")

        # Synthetic Kinovea CSV covering frames 0..4 (t = 0..4/30)
        kinovea_csv = os.path.join(session_dir, "kinovea.csv")
        header = (
            '"Time";"Ángulo 1.o/0/X";"Ángulo 1.o/0/Y";'
            '"Ángulo 1.a/0/X";"Ángulo 1.a/0/Y";'
            '"Ángulo 1.b/0/X";"Ángulo 1.b/0/Y"'
        )
        rows = [header]
        for i in range(5):
            t_str = str(round(i / 30.0, 6)).replace(".", ",")
            rows.append(f'"{t_str}";"100";"100";"200";"100";"100";"200"')
        with open(kinovea_csv, "w", encoding="utf-8") as f:
            f.write("\n".join(rows))

        # Synthetic .kva certifying frames 10..14 (mismatch with CSV 0..4)
        kva_path = os.path.join(session_dir, "mismatch.kva")
        trackpoints = "\n".join(
            f'<TrackPoint UserX="100" UserY="100" UserTime="{i}" Timestamp="{i * 3000}"/>'
            for i in range(10, 15)
        )
        kva_xml = (
            "<KinoveaVideoAnalysis>"
            "<AverageTimeStampsPerFrame>3000</AverageTimeStampsPerFrame>"
            f"<Track>{trackpoints}</Track>"
            "</KinoveaVideoAnalysis>"
        )
        with open(kva_path, "w", encoding="utf-8") as f:
            f.write(kva_xml)

        res = self.client.get(
            "/api/sesiones/tiro1/comparacion?kinovea=kinovea.csv&kva=mismatch.kva"
        )
        self.assertEqual(res.status_code, 422)
        self.assertIn("error", res.get_json())


if __name__ == "__main__":
    unittest.main()
