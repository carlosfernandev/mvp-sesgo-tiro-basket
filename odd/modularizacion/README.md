# Plan de Implementación: Modularización de Backend (Core & API) y Dataset View Frontend

## 1. Diagnóstico y Visión Arquitectónica

### Estado Actual (Monolitos en `backend/`)
El backend cuenta actualmente con una suite sólida de 84 pruebas unitarias en verde y rutas desacopladas del CWD, pero adolece de una fuerte concentración de responsabilidades en solo dos archivos gigantescos:
- `backend/src/core/analisis_tiro.py`: **1.967 líneas**. Mezcla inferencia de MediaPipe, lógica de tracking multicandidato, trigonometría articular en 2D, segmentación de fases de tiro, dibujo en OpenCV y pipelines ffmpeg.
- `backend/src/api/app.py`: **1.170 líneas**. Mezcla configuración de servidor, sockets ffmpeg bidireccionales en RAM, parseo de CSVs, serialización DTO, gestión de estado en memoria (`_VIDEO_STORE`) y todos los controladores HTTP.

### Objetivo
Descomponer la arquitectura en módulos cohesivos y con responsabilidad única (SRP), asegurando que:
1. El progreso del análisis sea observable en cada etapa del pipeline.
2. Cada módulo sea testeable en aislamiento con mocks y datos sintéticos.
3. El frontend incorpore una vista de **Dataset Tabular** para explorar, validar y gestionar los datos numéricos extraídos frame por frame para cada ángulo del video identificado.

---

## 2. Perfil de Captura y Reglas Biomecánicas (Especificación del Proyecto)

Las heurísticas y filtros de señal están calibrados para las siguientes **condiciones fijas de captura**:
- **Tasa de muestreo:** 30 FPS (período $\Delta t \approx 33.3$ ms por fotograma).
- **Distancia y lente:** 3 metros, cámara fija a la altura del tirador (mínima distorsión de perspectiva, cuerpo completo visible).
- **Perspectiva:** Perpendicular al plano de tiro (perfil sagital derecho puro). El lado anatómico de interés prioritario es la cadena derecha (`hombro`, `codo`, `muñeca`, `cadera`, `rodilla`, `tobillo`).
- **Estructura del clip:** Un solo tiro por video (aislado, sin necesidad de separar múltiples tiros continuos).

### Regla de Fases (3 fases estrictas — Sin Seguimiento)
El gesto técnico se segmenta exclusivamente en **3 fases activas**, descartando la fase de seguimiento:
1. **Preparación (`preparacion`):** Desde el inicio del movimiento de carga hasta el punto de mínima flexión del codo (*dip* o valle angular).
2. **Elevación (`elevacion`):** Desde el mínimo de flexión hasta el cruce ascendente de los **90°** en la extensión del codo (aceleración vertical).
3. **Liberación (`liberacion`):** Desde el cruce de 90° hasta el pico de máxima extensión articular del brazo (*snap peak*).
4. **Post-Tiro / Reposo:** Todo fotograma posterior al pico de liberación queda formalmente fuera del tiro (se etiqueta como `sin_fase` o `fuera_de_tiro`).

### Discriminación de Dribleo / Piques Previos
Para videos donde el tirador realiza botes previos antes de lanzar:
- **Gather Point (Altura de Muñeca):** Se ignoran oscilaciones del codo donde la muñeca permanezca a la altura de la cintura ($Y_{\text{muñeca}} > Y_{\text{hombro}}$). La preparación inicia únicamente tras la recogida del balón.
- **Backtracking desde Liberación:** Se ancla la detección en el pico terminal de liberación ($165^\circ\text{–}175^\circ$) y se busca retrospectivamente el valle de carga inmediatamente previo, descartando piques anteriores como pre-tiro.

---

## 3. Arquitectura Modular Objetivo

```text
backend/src/
├── api/
│   ├── routes/
│   │   ├── analysis.py           # POST /api/analizar, GET /api/analizar/<id>/video
│   │   ├── sessions.py           # GET /api/sesiones, /api/sesiones/<id>/*
│   │   └── health.py             # GET /api/health
│   ├── services/
│   │   ├── stream_service.py     # Pipes ffmpeg, decodificación y encoding en RAM
│   │   ├── session_service.py    # Persistencia y lectura de CSVs en data/processed
│   │   └── memory_store.py       # Almacenamiento concurrente de videos efímeros
│   ├── serializers/
│   │   └── responses.py          # DTOs, conversión DF a JSON, serialización de fases
│   └── app.py                    # Factory create_app() limpio (< 80 líneas)
│
└── core/
    ├── keypoints/                # [FASE 1] Módulo de extracción de poses
    │   ├── detector.py           # Inferencia MediaPipe PoseLandmarker
    │   ├── candidates.py         # Series temporales multicandidato y elección de tirador
    │   ├── normalization.py      # Conversión a píxeles y validación de visibilidad
    │   └── models.py             # Dataclasses de Landmarks y PoseFrame
    ├── kinematics/               # [FASE 2] Geometría y biomecánica angular
    │   ├── angles.py             # Cálculo de ángulos (codo, rodilla, hombro)
    │   ├── side_selection.py     # Selección de lado anatómico (auto, left, right)
    │   └── smoothing.py          # Ventanas temporales y filtros de señal
    ├── phases/                   # [FASE 3] Segmentación y detección de tiro
    │   ├── shot_detector.py      # Detección de picos y ventanas de tiro
    │   └── phase_segmenter.py    # Fronteras (preparación, elevación, liberación, seguimiento)
    ├── rendering/                # [FASE 4] Visualización y renderizado
    │   ├── skeleton.py           # Trazado de esqueleto y arcos articulares
    │   ├── hud.py                # HUD de telemetría y barra de fases
    │   └── video_generator.py    # Generación de video feedback con OpenCV/ffmpeg
    └── pipeline.py               # Orquestador del pipeline completo de análisis
```

---

## 3. Hoja de Ruta por Fases (Iterativo e Incremental)

### 🚀 FASE 1 (Prioridad Inmediata): Módulo de Keypoints + Dataset View en Frontend
**Objetivo:** Aislar la extracción de pose y elección de tirador en `backend/src/core/keypoints/`, y construir en el frontend la tabla interactiva de dataset numérico por frame.

#### Backend:
1. **Modelos de Datos (`keypoints/models.py`):**
   - Dataclass `Keypoint(x, y, z, visibility, presence)`.
   - Dataclass `PoseFrame(frame_idx, timestamp_s, keypoints, is_valid)`.
   - Dataclass `CandidateEvaluation(person_index, excursion_deg, mean_vis, accepted, reason)`.
2. **Detector MediaPipe (`keypoints/detector.py`):**
   - Extracción de `_pose_landmarker_options` y ciclo de inferencia frame a frame.
   - Decodificación BGR a objetos de landmarks normalizados.
3. **Tracking y Elección (`keypoints/candidates.py`):**
   - Modularizar `split_person_series()`, `assess_shooter_candidates()`, `select_shooter()`, `mean_required_visibility()`.
4. **Normalización (`keypoints/normalization.py`):**
   - Modularizar `to_pixel()`.
5. **Tests específicos:**
   - Crear `backend/tests/core/test_keypoints.py` reutilizando fixtures sintéticas.

#### Frontend:
1. **Componente `DatasetTable.tsx` (Gestor de Datos Numéricos):**
   - Vista en forma de tabla interactiva / dataset por frame para el video analizado.
   - Columnas:
     - `# Frame`
     - `Tiempo (s)`
     - `Ángulo Codo (°)`
     - `Ángulo Rodilla (°)`
     - `Ángulo Hombro (°)`
     - `Fase asignada` (con badge cromático correspondiente)
     - `Estado Detección` (OK / Sin detección)
   - Controles de gestión:
     - Filtro por fase (`Todas`, `Preparación`, `Elevación`, `Liberación`, `Seguimiento`, `Sin detección`).
     - Búsqueda / salto directo a frame.
     - Indicador de fila activa sincronizado bidireccionalmente con el reproductor de video y el gráfico.
     - Exportación rápida a CSV / descarga de datos crudos.
2. **Integración en `AnalysisDetail.tsx`:**
   - Alternador o sección complementaria debajo de los gráficos para alternar entre "Vista Gráfica" y "Vista Dataset Tabular".

---

### 🔄 FASE 2: Módulo de Cinemática y Biomecánica Angular (`core/kinematics/`)
- Mover `calcular_angulo()`, `_select_side()`, `elbow_signal_deg()`, `robust_excursion_deg()` y `_smoothing_window()`.
- Validar cálculo vectorial invariante ante rotación/escala de imagen.
- Tests dedicados en `backend/tests/core/test_kinematics.py`.

### 🔄 FASE 3: Módulo de Detección de Fases de Tiro (`core/phases/`)
- Mover `detectar_tiros()`, `detectar_fases()`, `detectar_fases_por_tiro()`, `verificar_plausibilidad_fases()`.
- Lógica de detección de extremos locales (`_extremos_locales`) y plausibilidad temporal.
- Tests dedicados en `backend/tests/core/test_phases.py`.

### 🔄 FASE 4: Módulo de Renderizado y Feedback de Video (`core/rendering/`)
- Mover funciones de dibujo OpenCV: `draw_skeleton()`, `draw_side_chain()`, `draw_joint_arc()`, `draw_hud()`, `draw_phase_strip()`.
- Pipeline de generación de video con overlay (`render_feedback_frame()`, `generar_video_feedback()`).
- Tests dedicados en `backend/tests/core/test_rendering.py`.

### 🔄 FASE 5: Modularización de API Flask (`backend/src/api/`)
- Desacoplar `app.py` en Blueprints (`routes/`), Servicios de streaming y persistencia (`services/`), y Serializadores DTO (`serializers/`).
- Reducir `app.py` a una fábrica limpia de Flask (`create_app`).

---

## 4. Criterios de Aceptación de la Fase 1
1. **Cero regresiones en Backend:** Los 84 tests unitarios actuales siguen pasando al 100%.
2. **Nuevos tests modulares:** `test_keypoints.py` cubre la extracción y elección de tirador de forma desacoplada de OpenCV y Flask.
3. **Dataset Table en Frontend:**
   - Para cualquier video procesado o sesión del historial, se puede inspeccionar la tabla tabular completa con los valores exactos de los 3 ángulos por frame.
   - Al hacer click o posarse en una fila de la tabla, el reproductor de video y la curva buscan automáticamente ese frame.
   - Paginación o virtualización fluida para videos de 300+ fotogramas.
4. **Arquitectura limpia:** Ningún archivo nuevo o refactorizado supera las 250 líneas de código.
