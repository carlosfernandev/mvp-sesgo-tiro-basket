"""Comparación del ángulo de codo MediaPipe vs Kinovea (tiro1 y corpus).

Kinovea NO exporta ángulos: exporta las coordenadas (X, Y) en el plano de
cada punto digitalizado. Por eso el ángulo Kinovea se calcula acá, en Python,
con EXACTAMENTE la misma función vectorial que usa MediaPipe
(`calcular_angulo` de `src.core.keypoints`), partiendo de la tríada:
    hombro (P1) -- codo (P2, vértice) -- muñeca (P3)

Nomenclatura de columnas en el CSV de Kinovea (conviven dos):
    - por slashes:  "Ángulo 1/b/X", "Ángulo 1/o/X", "Ángulo 1/a/X"
    - por puntos:   "Ángulo 1.b/0/X", "Ángulo 1.o/0/X", "Ángulo 1.a/0/X"
    hombro = 1.b, codo (vértice) = 1.o, muñeca = 1.a
Ambas series deben coincidir valor a valor; si no, se levanta ValueError en
vez de elegir una en silencio.

Alineación: ningún cálculo (MAE/RMSE/ICC) se ejecuta sobre series sin
alinear. La tabla MediaPipe se filtra al rango exacto de frames de Kinovea
(frame = round(Time * fps)) y se exige par completo en ambos métodos.

Certificación del frame de inicio: `round(Time * fps)` es una inferencia.
Si se pasa el `.kva` del proyecto, el frame de inicio se CERTIFICA desde los
timestamps internos de los TrackPoint (timestamp / AverageTimeStampsPerFrame
= índice de frame exacto), y se exige que coincida con el derivado del CSV;
si no coincide, se levanta ValueError y no se calcula nada. Sin `.kva`, la
alineación queda marcada como inferida en el JSON de salida.

El frontend no participa: React solo presenta el JSON/CSV que devuelve esto.
"""

import argparse
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd

_BACKEND_DIR = str(Path(__file__).resolve().parents[2])
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)

try:
    from src.core.keypoints import calcular_angulo
except ImportError:  # ejecución como script suelto dentro de core/
    from core.keypoints import calcular_angulo

FPS_DEFAULT = 30.0

# punto -> (columna slash, columna puntos) para X e Y
_PUNTOS = {
    "hombro": ("Ángulo 1/b/", "Ángulo 1.b/0/"),
    "codo": ("Ángulo 1/o/", "Ángulo 1.o/0/"),
    "muneca": ("Ángulo 1/a/", "Ángulo 1.a/0/"),
}


def _serie_coordenada(df, punto, eje):
    """Serie X o Y de un punto, verificando que ambas nomenclaturas coincidan."""
    col_slash, col_puntos = _PUNTOS[punto]
    slash = col_slash + eje
    puntos = col_puntos + eje
    if slash in df.columns and puntos in df.columns:
        a = pd.to_numeric(df[slash], errors="coerce")
        b = pd.to_numeric(df[puntos], errors="coerce")
        if not np.allclose(a, b, equal_nan=True):
            raise ValueError(
                "Las nomenclaturas slash y puntos de %s %s no coinciden."
                % (punto, eje)
            )
        return a
    if slash in df.columns:
        return pd.to_numeric(df[slash], errors="coerce")
    if puntos in df.columns:
        return pd.to_numeric(df[puntos], errors="coerce")
    raise ValueError("Falta la coordenada %s%s en el CSV de Kinovea." % (slash, eje))


def leer_coordenadas_kinovea(ruta_csv, fps=FPS_DEFAULT):
    """Lee el CSV de Kinovea y devuelve coordenadas + ángulo de codo calculado.

    El CSV viene con separador ';' y decimal ',' (exportación por defecto de
    Kinovea). `frame` se deriva del tiempo: frame = round(Time * fps), con
    fps=30 según el contrato del proyecto (t_i = i / 30).
    """
    df = pd.read_csv(ruta_csv, sep=";", decimal=",")
    if "Time" not in df.columns:
        raise ValueError("El CSV de Kinovea no tiene columna 'Time'.")
    tiempo = pd.to_numeric(df["Time"], errors="coerce")

    coords = {}
    for punto in _PUNTOS:
        coords["x_" + punto] = _serie_coordenada(df, punto, "X")
        coords["y_" + punto] = _serie_coordenada(df, punto, "Y")

    frames = np.rint(tiempo.to_numpy(dtype=float) * fps).astype(int)
    if len(set(frames.tolist())) != len(frames):
        raise ValueError("Frames duplicados al convertir Time a frame (fps=%s)." % fps)

    angulos = []
    for i in range(len(df)):
        try:
            angulos.append(
                calcular_angulo(
                    (coords["x_hombro"].iloc[i], coords["y_hombro"].iloc[i]),
                    (coords["x_codo"].iloc[i], coords["y_codo"].iloc[i]),
                    (coords["x_muneca"].iloc[i], coords["y_muneca"].iloc[i]),
                )
            )
        except (ValueError, TypeError):
            angulos.append(float("nan"))

    return pd.DataFrame(
        {
            "frame": frames,
            "timestamp": tiempo.to_numpy(dtype=float),
            "x_hombro": coords["x_hombro"].to_numpy(dtype=float),
            "y_hombro": coords["y_hombro"].to_numpy(dtype=float),
            "x_codo": coords["x_codo"].to_numpy(dtype=float),
            "y_codo": coords["y_codo"].to_numpy(dtype=float),
            "x_muneca": coords["x_muneca"].to_numpy(dtype=float),
            "y_muneca": coords["y_muneca"].to_numpy(dtype=float),
            "angulo_codo_kinovea": angulos,
        }
    )


# Track del .kva por punto (nombre del atributo `name` en cada <Track>)
_TRACKS_KVA = {"muneca": "Ángulo 1.a", "hombro": "Ángulo 1.b", "codo": "Ángulo 1.o"}


def certificar_frame_inicio_kva(ruta_kva):
    """Frame inicial exacto según los TrackPoint internos del `.kva`.

    Cada TrackPoint guarda "x;y;timestamp;..." en espacio-imagen; el tercer
    campo es el timestamp interno de Kinovea y
    `timestamp / AverageTimeStampsPerFrame` es el índice de frame exacto
    (verificado: tiro1, 221947 / 2999.236 = 74.0). Exige origen temporal en
    cero (FirstTimeStamp/TimeOrigin), mismo rango contiguo en los 3 tracks
    y cociente entero (desviación <= 0.05 frames); cualquier desvío levanta
    ValueError en vez de certificar algo dudoso.
    """
    root = ET.parse(ruta_kva).getroot()
    if root.tag != "KinoveaVideoAnalysis":
        raise ValueError("El .kva no es un proyecto Kinovea (raíz: %s)." % root.tag)
    for tag in ("FirstTimeStamp", "TimeOrigin"):
        valor = float(root.findtext(tag, "0"))
        if valor != 0.0:
            raise ValueError(
                "Origen temporal no nulo en .kva (%s=%s); no se puede certificar."
                % (tag, valor)
            )
    avg = float(root.findtext("AverageTimeStampsPerFrame"))
    if avg <= 0:
        raise ValueError("AverageTimeStampsPerFrame inválido en .kva: %s" % avg)

    tracks = {t.get("name"): t for t in root.iter("Track")}
    series_frames, desviaciones = {}, []
    for punto, nombre in _TRACKS_KVA.items():
        track = tracks.get(nombre)
        if track is None:
            raise ValueError("Falta el track '%s' en el .kva." % nombre)
        lista = track.find("TrackPointList")
        if lista is None:
            raise ValueError("El track '%s' no tiene TrackPointList." % nombre)
        frames = []
        for tp in lista.findall("TrackPoint"):
            ts = int(tp.text.split(";")[2])
            cociente = ts / avg
            frames.append(int(round(cociente)))
            desviaciones.append(abs(cociente - round(cociente)))
        if desviaciones and max(desviaciones[-len(frames):]) > 0.05:
            raise ValueError(
                "Timestamp/avg no es entero en track '%s' (desviación máx %.3f "
                "frames); formato .kva no reconocido."
                % (nombre, max(desviaciones[-len(frames):]))
            )
        if not frames:
            raise ValueError("El track '%s' no tiene TrackPoint." % nombre)
        if frames != list(range(frames[0], frames[0] + len(frames))):
            raise ValueError("Track '%s' con frames no contiguos: %s..." % (nombre, frames[:5]))
        series_frames[punto] = frames

    referencia = series_frames["codo"]
    for punto, frames in series_frames.items():
        if frames != referencia:
            raise ValueError(
                "Los tracks no comparten el mismo rango de frames (codo: %d-%d, %s: %d-%d)."
                % (referencia[0], referencia[-1], punto, frames[0], frames[-1])
            )
    if max(desviaciones) > 0.05:
        raise ValueError(
            "Timestamp/avg no es entero (desviación máx %.3f frames); formato .kva no reconocido."
            % max(desviaciones)
        )
    return {
        "frame_inicio": int(referencia[0]),
        "frame_fin": int(referencia[-1]),
        "n_puntos": int(len(referencia)),
        "avg_timestamp_por_frame": float(avg),
        "desviacion_max_frames": float(max(desviaciones)),
    }


def verificar_certificacion(df_kinovea, certificacion):
    """Exige que el CSV y el .kva certifiquen el mismo rango de frames."""
    inicio = int(df_kinovea["frame"].iloc[0])
    fin = int(df_kinovea["frame"].iloc[-1])
    if inicio != certificacion["frame_inicio"] or fin != certificacion["frame_fin"]:
        raise ValueError(
            "El CSV (frames %d-%d) no coincide con el .kva certificado (%d-%d). "
            "No se calcula ninguna métrica." % (inicio, fin, certificacion["frame_inicio"], certificacion["frame_fin"])
        )


def alinear_codo(df_mediapipe, df_kinovea):
    """Filtra MediaPipe al rango exacto de frames de Kinovea y exige pares.

    Returns:
        (df_alineado, frames_descartados): df con frame, timestamp,
        angulo_codo_mediapipe, angulo_codo_kinovea y
        delta = MediaPipe - Kinovea, solo con par completo en ambos métodos.
        frames_descartados lista los frames de Kinovea sin par válido.
    """
    col_codo = "ángulo_codo"
    if col_codo not in df_mediapipe.columns or "frame" not in df_mediapipe.columns:
        raise ValueError("MediaPipe necesita columnas 'frame' y '%s'." % col_codo)

    mp = df_mediapipe.loc[:, ["frame", col_codo]].rename(
        columns={col_codo: "angulo_codo_mediapipe"}
    )
    kv = df_kinovea.loc[:, ["frame", "timestamp", "angulo_codo_kinovea"]]
    merged = kv.merge(mp, on="frame", how="left", validate="one_to_one")
    merged = merged.sort_values("frame").reset_index(drop=True)

    validos = merged["angulo_codo_mediapipe"].notna() & merged[
        "angulo_codo_kinovea"
    ].notna()
    descartados = merged.loc[~validos, "frame"].astype(int).tolist()
    alineado = merged.loc[validos].copy().reset_index(drop=True)
    alineado["delta_codo"] = (
        alineado["angulo_codo_mediapipe"] - alineado["angulo_codo_kinovea"]
    )
    return alineado, descartados


def calcular_metricas(df_alineado):
    """MAE, RMSE, sesgo e ICC(2,1) sobre pares ya alineados.

    ICC(2,1): dos vías, efectos aleatorios, acuerdo absoluto, medida única
    (pingouin lo etiqueta "ICC(A,1)"). Targets = frames, raters = métodos.
    """
    if len(df_alineado) < 5:
        raise ValueError("Se necesitan >= 5 pares alineados, hay %d." % len(df_alineado))
    delta = df_alineado["delta_codo"].to_numpy(dtype=float)
    metricas = {
        "n_pares": int(len(delta)),
        "mae_grados": float(np.mean(np.abs(delta))),
        "rmse_grados": float(np.sqrt(np.mean(delta**2))),
        "sesgo_grados": float(np.mean(delta)),
        "frame_inicio": int(df_alineado["frame"].iloc[0]),
        "frame_fin": int(df_alineado["frame"].iloc[-1]),
    }

    import pingouin

    largo = pd.DataFrame(
        {
            "frame": np.concatenate(
                [df_alineado["frame"].to_numpy(), df_alineado["frame"].to_numpy()]
            ),
            "metodo": (["MediaPipe"] * len(df_alineado))
            + (["Kinovea"] * len(df_alineado)),
            "angulo_codo": np.concatenate(
                [
                    df_alineado["angulo_codo_mediapipe"].to_numpy(dtype=float),
                    df_alineado["angulo_codo_kinovea"].to_numpy(dtype=float),
                ]
            ),
        }
    )
    tabla = pingouin.intraclass_corr(
        data=largo, targets="frame", raters="metodo", ratings="angulo_codo"
    )
    fila = tabla.loc[tabla["Type"] == "ICC(A,1)"].iloc[0]
    metricas["icc_2_1"] = float(fila["ICC"])
    metricas["icc_2_1_ci95"] = [float(fila["CI95"][0]), float(fila["CI95"][1])]
    metricas["icc_2_1_pvalor"] = float(fila["pval"])
    return metricas


def comparar(ruta_kinovea, ruta_mediapipe_csv, fps=FPS_DEFAULT, ruta_kva=None):
    """Flujo completo: Kinovea (coordenadas->ángulo) vs MediaPipe alineado.

    Con `ruta_kva`, el frame de inicio queda certificado por los TrackPoint
    internos y debe coincidir con el derivado del CSV (si no, ValueError).
    Sin `.kva`, la alineación se marca como inferida desde el Time del CSV.
    """
    df_kin = leer_coordenadas_kinovea(ruta_kinovea, fps=fps)
    if ruta_kva is not None:
        certificacion = certificar_frame_inicio_kva(ruta_kva)
        verificar_certificacion(df_kin, certificacion)
    else:
        certificacion = None
    df_mp = pd.read_csv(ruta_mediapipe_csv)
    alineado, descartados = alinear_codo(df_mp, df_kin)
    metricas = calcular_metricas(alineado)
    metricas["frames_descartados"] = descartados
    metricas["n_kinovea"] = int(len(df_kin))
    metricas["fuente_alineacion"] = (
        "kva_trackpoints_certificado" if certificacion else "csv_time_inferido_sin_kva"
    )
    metricas["certificacion_kva"] = certificacion
    return alineado, metricas


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Compara el ángulo de codo MediaPipe vs Kinovea (MAE/RMSE/ICC 2,1)."
    )
    parser.add_argument("kinovea_csv", help="CSV exportado de Kinovea (coordenadas).")
    parser.add_argument(
        "mediapipe_csv", help="CSV de angulos_tiro.csv del pipeline MediaPipe."
    )
    parser.add_argument("--salida-dir", required=True, help="Carpeta de salida.")
    parser.add_argument("--fps", type=float, default=FPS_DEFAULT)
    parser.add_argument(
        "--kva",
        default=None,
        help="Proyecto .kva de Kinovea: certifica el frame de inicio exacto "
        "desde los TrackPoint y exige coincidencia con el CSV.",
    )
    args = parser.parse_args(argv)

    alineado, metricas = comparar(
        args.kinovea_csv, args.mediapipe_csv, fps=args.fps, ruta_kva=args.kva
    )
    out = Path(args.salida_dir)
    out.mkdir(parents=True, exist_ok=True)
    alineado.to_csv(out / "comparacion_codo.csv", index=False)
    (out / "metricas_codo.json").write_text(
        json.dumps(metricas, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(metricas, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
