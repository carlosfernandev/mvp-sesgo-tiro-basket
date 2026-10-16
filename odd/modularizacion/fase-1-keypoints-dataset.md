# Fase 1: Módulo de Extracción de Keypoints y Vista de Dataset en Frontend

## Objetivo
Extraer la lógica de detección de pose MediaPipe, normalización y selección de tirador a un paquete modular `backend/src/core/keypoints/`, e incorporar en el frontend una interfaz de tabla de datos interactiva (dataset tabular) que permita inspeccionar, filtrar y gestionar los ángulos y fases por frame de cada video identificado.

## Contexto y Alcance
- **Backend:** Reducir la complejidad de `backend/src/core/analisis_tiro.py` delegando la inferencia y el tracking de candidatos al submódulo `core/keypoints/`. Preservar retrocompatibilidad absoluta importando los símbolos en `analisis_tiro.py` para no romper ningún test existente.
- **Frontend:** Añadir el componente `DatasetTable.tsx` en `frontend/src/components/`, integrado en `AnalysisDetail.tsx`. Permitir navegar las filas de datos (`UploadRow` / `ShotRow`), visualizar ángulos numéricos con precisión decimal, estado de detección, y sincronización bidireccional con el seek del video.

---

## Tareas

### Backend (Keypoints Module)
- [ ] **K1 — Modelos y Tipos de Pose (`keypoints/models.py`)**:
  - Definir dataclasses o TypedDicts para landmarks, coordenadas normalizadas y píxel, candidatos a tirador y metadatos de visibilidad.
- [ ] **K2 — Normalización y Visibilidad (`keypoints/normalization.py`)**:
  - Extraer `to_pixel()` y `mean_required_visibility()` con validaciones de límites y aspect ratio.
- [ ] **K3 — Tracking de Candidatos y Selección (`keypoints/candidates.py`)**:
  - Extraer `split_person_series()`, `assess_shooter_candidates()`, `select_shooter()`, `print_election_report()`.
- [ ] **K4 — Pipeline de Inferencia MediaPipe (`keypoints/detector.py`)**:
  - Extraer configuración de `PoseLandmarker`, options (`_pose_landmarker_options`), ciclo de lectura de iterador de frames y extracción cruda de keypoints.
- [ ] **K5 — Conexión y Retrocompatibilidad (`keypoints/__init__.py`)**:
  - Exportar símbolos públicos en `backend/src/core/keypoints/__init__.py`.
  - Re-exportar desde `backend/src/core/analisis_tiro.py` asegurando que los 84 tests sigan pasando sin modificaciones.
- [ ] **K6 — Tests Unitarios de Keypoints (`backend/tests/core/test_keypoints.py`)**:
  - Suite de pruebas dedicada para el módulo de keypoints usando datos mock de MediaPipe y casos borde (stream vacío, persona ocluida, glitch de visibilidad).

### Frontend (Dataset Management View)
- [ ] **F1 — Componente `DatasetTable.tsx`**:
  - Tabla de datos estilizada con cabeceras: `Frame`, `Timestamp (s)`, `Codo (°)`, `Rodilla (°)`, `Hombro (°)`, `Fase`.
  - Formateo numérico a 1 decimal para ángulos finitos; badge "Sin detección" para `null` / `NaN`.
  - Chip cromático por fase del modelo de 3 fases (`preparacion`, `elevacion`, `liberacion`) y estado neutro para fotogramas fuera de tiro / post-liberación.
- [ ] **F2 — Interactividad y Sincronización**:
  - Resaltado de la fila correspondiente al `currentFrame` actual del reproductor.
  - Al hacer click en una fila, disparar `seekToFrame(frame)` para mover el video y la barra de fases.
  - Barra de herramientas superior:
    - Filtro por fase (`Todas`, `Preparación`, `Elevación`, `Liberación`, `Fuera de tiro`).
    - Campo de búsqueda por número de frame.
    - Contador de muestras válidas y porcentaje de datos perdidos.
- [ ] **F3 — Integración en `AnalysisDetail.tsx`**:
  - Incorporar la tabla en `AnalysisDetail.tsx` (con pestañas o acordeón: "Gráfico de Curvas" / "Dataset Tabular").
  - Exportación de la sesión actual a archivo `.csv` descargable directamente desde la UI.
- [ ] **F4 — Estilos en `styles.css`**:
  - Estilos responsivos, tabla con scroll vertical contenido (`max-height: 400px`, sticky header), estados hover y fila activa sincronizada.

---

## Criterios de Aceptación
1. **Pruebas Backend:** `python -m unittest discover -s backend/tests -t backend` corre los 84 tests existentes + nuevos tests de `test_keypoints.py` al 100% OK.
2. **Modularidad:** Ningún archivo nuevo en `backend/src/core/keypoints/` excede las 200 líneas.
3. **Build Frontend:** `npm run build` en `frontend/` compila con 0 errores de TypeScript y empaqueta limpiamente.
4. **UX Dataset:** El usuario puede cargar un video, ver los gráficos sincronizados y explorar la tabla completa con los datos numéricos exactos de cada ángulo por fotograma.
