# Wireframes Documentados (Pantallas Clave — Parte B / B4)

Especificación de las **4 pantallas clave** del tablero analítico en React (`frontend/src/App.tsx`), su distribución espacial, componentes, estados y trazabilidad hacia la [Parte A](../Tarea-U2-03-Diseño-Tecnico-con-Auditoria-Trazabilidad/PARTE-A/PARTE-A-requerimientos-consolidados.md).

---

## Navegación Principal (Shell común)

```text
+-------------------------------------------------------------------------+
|  Análisis de tiro                                                       |
|  [ Subir vídeo (activo) ]   [ Historial de registros ]                  |
+-------------------------------------------------------------------------+
|  (Contenido dinámico según pestaña activa)                              |
+-------------------------------------------------------------------------+
```

---

## Pantalla 1: Carga y Lanzamiento de Análisis (`UploadPanel`)
- **Requerimientos:** `RF-01`, `RNF-01` | **Actor:** Evaluador Único | **TO-BE:** Paso 3

```text
+-------------------------------------------------------------------------+
|  Cargar lanzamiento para análisis asíncrono                             |
|                                                                         |
|  Código de sesión (anónimo):  [ S01_T01                             ]   |
|  Video sagital (.mp4, 30FPS): [ Seleccionar video_tiro_01.mp4       ]   |
|  Coordenadas Kinovea (.csv):  [ Seleccionar kinovea_tiro_01.csv     ]   |
|                                                                         |
|  (i) Procesamiento offline en CPU. Sin cámara web ni tiempo real.       |
|                                                                         |
|  [ Analizar lanzamiento ]                                               |
+-------------------------------------------------------------------------+
```
- **Estados:** *Inicial* (botón deshabilitado si falta `.mp4` o `.csv`), *Cargando* (spinner sin cronómetro de latencia), *Error controlado* (ej. desfase de `Frame i` o formato inválido), *Éxito* (renderiza Pantallas 2 y 3 debajo).

---

## Pantalla 2: Curvas Angulares Comparativas y Línea de Fases (`AngleChart` + `PhaseTimeline`)
- **Requerimientos:** `RF-04`, `RF-08` | **Actores:** Evaluador, Entrenador | **TO-BE:** Paso 6

```text
+-------------------------------------------------------------------------+
|  Curvas angulares: MediaPipe (azul) vs. Kinovea (ámbar)                 |
|  [x] Codo (Hombro-Codo-Muñeca)   [x] Rodilla (Cadera-Rodilla-Tobillo)   |
|  +-------------------------------------------------------------------+  |
|  | 180° |        /\                                                  |  |
|  | 120° |   /\  /  \  --- MediaPipe   --- Kinovea                    |  |
|  |  60° |  /  \/    \                                                |  |
|  +-------------------------------------------------------------------+  |
|  | Prep. | Elevación | Liberación | Seguimiento |  <-- PhaseTimeline    |
|  +-------------------------------------------------------------------+  |
+-------------------------------------------------------------------------+
```
- **Interacción:** Al hacer clic en un segmento de fase o punto de la curva, se sincroniza el fotograma de inspección en el reproductor.

---

## Pantalla 3: Tabla Sincrónica y Panel de Métricas (`DatasetTable` + Métricas)
- **Requerimientos:** `RF-05`, `RF-06`, `RF-08`, `RNF-02`, `RNF-03` | **Actor:** Evaluador | **TO-BE:** Pasos 5–6

```text
+-------------------------------------------------------------------------+
|  Concordancia métrica — Sesión S01_T01 (N = 94 frames alineados)        |
|  +-------------------+ +-------------------+ +-----------------------+  |
|  | MAE               | | RMSE              | | ICC(2,1) (IC 95%)     |  |
|  | Codo:    3.42°    | | Codo:    4.18°    | | 0.93 [0.89, 0.96]     |  |
|  | Rodilla: 2.85°    | | Rodilla: 3.51°    | | p < 0.001 [Excelente] |  |
|  +-------------------+ +-------------------+ +-----------------------+  |
|                                                                         |
|  Frame (i) | Tiempo (s) | θ MediaPipe (°) | θ Kinovea (°) | Δθ (°)      |
|  ----------+------------+-----------------+---------------+------------ |
|  20        | 0.67       | 92.40           | 90.10         | +2.30       |
|  21        | 0.70       | 95.15           | 93.00         | +2.15       |
+-------------------------------------------------------------------------+
```

---

## Pantalla 4: Historial de Sesiones y Reproductor (`HistoryPanel` + `VideoPlayer`)
- **Requerimientos:** `RF-07`, `RF-08`, `RF-09`, `RNF-04` | **Actores:** Evaluador, Entrenador | **TO-BE:** Paso 6

```text
+------------------------+------------------------------------------------+
| Sesiones (anónimas)    |  Detalle: S01_T01 (Sub-18 Diestro)             |
| +--------------------+ |  +------------------------------------------+  |
| | > S01_T01 (94 fr)  | |  |  [ Reproductor .mp4 anotado / Range 206] |  |
| |   S01_T02 (88 fr)  | |  |  Frame: 42 / 94  |  t = 1.40 s            |  |
| |   S01_T03 (91 fr)  | |  +------------------------------------------+  |
| +--------------------+ |  [ Descargar .csv ]  [ Resumen Corpus M=10 ]   |
+------------------------+------------------------------------------------+
```
- **Estados:** *Vacío* (`EmptyState` cuando no hay sesiones procesadas en `data/processed`), *Lista activa* (mantiene la selección previa al recargar).
