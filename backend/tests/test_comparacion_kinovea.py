"""Pruebas sintéticas: parsing Kinovea, alineación por frame y métricas.

No toca el corpus real: CSVs sintéticos en tmp_path con la nomenclatura y el
formato reales de Kinovea (';' + decimal ',').
"""

import math
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.core.comparacion_kinovea import (
    alinear_codo,
    calcular_metricas,
    certificar_frame_inicio_kva,
    leer_coordenadas_kinovea,
    verificar_certificacion,
)

HEADER = (
    '"Time";"Ángulo 1.o/0/X";"Ángulo 1.o/0/Y";"Ángulo 1.a/0/X";"Ángulo 1.a/0/Y";'
    '"Ángulo 1.b/0/X";"Ángulo 1.b/0/Y";"Ángulo 1/o/X";"Ángulo 1/o/Y";'
    '"Ángulo 1/a/X";"Ángulo 1/a/Y";"Ángulo 1/b/X";"Ángulo 1/b/Y"'
)


def _fila(t, hombro, codo, muneca):
    """Una fila Kinovea con ambas nomenclaturas (puntos y slashes) iguales."""
    def fmt(v):
        return '"%s"' % str(v).replace(".", ",")
    vals = [codo, muneca, hombro]  # orden de columnas: 1.o, 1.a, 1.b
    cuerpo = [fmt(t)]
    for x, y in vals:
        cuerpo += [fmt(x), fmt(y)]
    for x, y in vals:
        cuerpo += [fmt(x), fmt(y)]
    return ";".join(cuerpo)


def _csv(tmp_path, filas):
    ruta = tmp_path / "kinovea_sintetico.csv"
    ruta.write_text(HEADER + "\n" + "\n".join(filas) + "\n", encoding="utf-8")
    return ruta


def _hombro_codo_muneca_90():
    # hombro arriba del codo, muñeca a la derecha: ángulo en el vértice = 90°
    return (0.0, 10.0), (0.0, 0.0), (10.0, 0.0)


def test_angulo_desde_coordenadas_y_frame_desde_tiempo(tmp_path):
    hombro, codo, muneca = _hombro_codo_muneca_90()
    ruta = _csv(tmp_path, [_fila(2.5, hombro, codo, muneca)])
    df = leer_coordenadas_kinovea(ruta)
    assert df["frame"].iloc[0] == 75  # round(2.5 * 30)
    assert df["angulo_codo_kinovea"].iloc[0] == pytest.approx(90.0)


def test_nomenclaturas_en_conflicto_levantan_error(tmp_path):
    hombro, codo, muneca = _hombro_codo_muneca_90()
    mala = _fila(0.0, hombro, codo, muneca).replace('"10,0"', '"99,0"', 1)
    ruta = _csv(tmp_path, [mala])
    with pytest.raises(ValueError, match="no coinciden"):
        leer_coordenadas_kinovea(ruta)


def test_alineacion_filtra_rango_exacto_y_exige_pares():
    df_mp = pd.DataFrame(
        {"frame": range(0, 10), "ángulo_codo": [100.0] * 10}
    )
    df_mp.loc[3, "ángulo_codo"] = float("nan")  # sin detección en frame 3
    df_kv = pd.DataFrame(
        {
            "frame": [2, 3, 4],
            "timestamp": [2 / 30, 3 / 30, 4 / 30],
            "angulo_codo_kinovea": [90.0, 90.0, 80.0],
        }
    )
    alineado, descartados = alinear_codo(df_mp, df_kv)
    assert alineado["frame"].tolist() == [2, 4]
    assert descartados == [3]
    assert alineado["delta_codo"].tolist() == [10.0, 20.0]


def test_metricas_sinteticas_conocidas():
    frames = list(range(10))
    kinovea = [50.0, 60.0, 70.0, 80.0, 90.0, 100.0, 110.0, 120.0, 130.0, 140.0]
    # MediaPipe = Kinovea + ~5° con jitter chico (sin jitter la varianza
    # residual es 0 y el CI del ICC degenera a NaN en pingouin).
    jitter = [0.4, -0.3, 0.2, -0.1, 0.5, -0.4, 0.1, 0.0, -0.2, 0.3]
    deltas = [5.0 + j for j in jitter]
    alineado = pd.DataFrame(
        {
            "frame": frames,
            "angulo_codo_mediapipe": [v + d for v, d in zip(kinovea, deltas)],
            "angulo_codo_kinovea": kinovea,
            "delta_codo": deltas,
        }
    )
    m = calcular_metricas(alineado)
    assert m["n_pares"] == 10
    assert m["mae_grados"] == pytest.approx(sum(abs(d) for d in deltas) / len(deltas))
    assert m["rmse_grados"] == pytest.approx(
        math.sqrt(sum(d * d for d in deltas) / len(deltas))
    )
    assert m["sesgo_grados"] == pytest.approx(sum(deltas) / len(deltas))
    assert m["frame_inicio"] == 0 and m["frame_fin"] == 9
    assert 0.9 < m["icc_2_1"] <= 1.0
    assert m["icc_2_1_ci95"][0] <= m["icc_2_1"] <= m["icc_2_1_ci95"][1]
    assert math.isfinite(m["icc_2_1_pvalor"])


def test_metricas_rechazan_pocos_pares():
    alineado = pd.DataFrame(
        {
            "frame": [0, 1],
            "angulo_codo_mediapipe": [1.0, 2.0],
            "angulo_codo_kinovea": [1.0, 2.0],
            "delta_codo": [0.0, 0.0],
        }
    )
    with pytest.raises(ValueError, match=">= 5 pares"):
        calcular_metricas(alineado)


def _kva(tmp_path, frame_inicio=75, n=3, avg=3000.0, desplazamiento=0):
    """`.kva` sintético mínimo con los 3 tracks y timestamps internos."""
    tracks = ""
    for nombre in ("Ángulo 1.a", "Ángulo 1.b", "Ángulo 1.o"):
        puntos = "".join(
            "<TrackPoint>0;0;%d;0</TrackPoint>"
            % (int(round((frame_inicio + i) * avg)) + desplazamiento)
            for i in range(n)
        )
        tracks += (
            '<Track name="%s"><TrackPointList Count="%d">%s</TrackPointList></Track>'
            % (nombre, n, puntos)
        )
    xml = (
        "<KinoveaVideoAnalysis><FormatVersion>2.1</FormatVersion>"
        "<AverageTimeStampsPerFrame>%s</AverageTimeStampsPerFrame>"
        "<FirstTimeStamp>0</FirstTimeStamp><TimeOrigin>0</TimeOrigin>%s"
        "</KinoveaVideoAnalysis>" % (avg, tracks)
    )
    ruta = tmp_path / "sintetico.kva"
    ruta.write_text(xml, encoding="utf-8")
    return ruta


def test_certificacion_kva_devuelve_frame_exacto(tmp_path):
    cert = certificar_frame_inicio_kva(_kva(tmp_path, frame_inicio=75, n=3))
    assert cert["frame_inicio"] == 75
    assert cert["frame_fin"] == 77
    assert cert["n_puntos"] == 3
    assert cert["desviacion_max_frames"] == pytest.approx(0.0)


def test_certificacion_rechaza_timestamp_no_entero(tmp_path):
    # +1500 sobre avg=3000 -> cociente x.5, formato no reconocido
    with pytest.raises(ValueError, match="no es entero"):
        certificar_frame_inicio_kva(_kva(tmp_path, desplazamiento=1500))


def test_verificacion_csv_vs_kva_en_conflicto_falla(tmp_path):
    hombro, codo, muneca = _hombro_codo_muneca_90()
    # CSV arranca en t=2.5s -> frame 75; el .kva certifica frame 76
    ruta_csv = _csv(tmp_path, [_fila(2.5, hombro, codo, muneca)])
    df_kin = leer_coordenadas_kinovea(ruta_csv)
    cert = certificar_frame_inicio_kva(_kva(tmp_path, frame_inicio=76, n=1))
    with pytest.raises(ValueError, match="no coincide"):
        verificar_certificacion(df_kin, cert)
