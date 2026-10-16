# Feature: Modularización de Backend (Core & API) y Dataset View Frontend

## Objetivo
Descomponer los dos monolitos del backend (`analisis_tiro.py` con 1.967 líneas y `app.py` con 1.170 líneas) en submódulos especializados de alta cohesión (`core/keypoints`, `core/kinematics`, `core/phases`, `core/rendering`, `api/routes`, `api/services`), arrancando por la extracción de keypoints y la incorporación de una vista de Dataset Tabular en el frontend para gestionar e inspeccionar los ángulos numéricos por frame.

Documentación de arquitectura detallada: [odd/modularizacion/README.md](file:///home/carlosfpatino/Workspaces/mvp-sesgo-tiro-basket/odd/modularizacion/README.md).

## Alcance Autorizado
1. **Condiciones de Captura Fijas:** Videos de 30 FPS, plano sagital perpendicular a 3 metros (perfil derecho), un solo tiro por clip.
2. **Modelo de 3 Fases (Sin Seguimiento):** El tiro termina estrictamente en el pico de máxima extensión articular (`liberacion`). Los fotogramas posteriores son post-tiro / sin fase.
3. **Fase 1 — Extracción de Keypoints:**
   - Creación del paquete `backend/src/core/keypoints/` (`models.py`, `detector.py`, `candidates.py`, `normalization.py`).
   - Cobertura con pruebas unitarias aisladas en `backend/tests/core/test_keypoints.py`.
   - Retrocompatibilidad en `backend/src/core/analisis_tiro.py` manteniendo los tests en verde.
4. **Fase 1 — Dataset Table View:**
   - Creación de `frontend/src/components/DatasetTable.tsx` para visualización tabular de los 3 ángulos articulares (`codo`, `rodilla`, `hombro`), fases (`preparacion`, `elevacion`, `liberacion`) y marcas de tiempo por frame.
   - Sincronización bidireccional con el video player y filtros de fase.
   - Integración en `frontend/src/components/AnalysisDetail.tsx`.
3. **Fases Posteriores (2 a 5):**
   - Cinemática angular (`core/kinematics`).
   - Detección de fases de tiro (`core/phases`).
   - Renderizado y feedback de video (`core/rendering`).
   - Blueprints y servicios de Flask API (`api/routes`, `api/services`).

## Tareas (Fase 1)

- [x] **T1 — Módulo `backend/src/core/keypoints`**. Extraer modelos, detector MediaPipe, selección de candidatos y normalización. (Completado: creado paquete `backend/src/core/keypoints/` con `models.py`, `constants.py`, `normalization.py`, `candidates.py`, `detector.py`, `__init__.py`).
- [x] **T2 — Retrocompatibilidad y tests de keypoints**. Re-exportar símbolos en `analisis_tiro.py` y crear suite `test_keypoints.py`. (Completado: 16 tests unitarios en `backend/tests/core/test_keypoints.py`, totalizando 100 tests en verde).
- [x] **T3 — Componente `DatasetTable.tsx` en frontend**. Implementar tabla de dataset numérico con chips de fase, búsqueda y sincronización con `seekToFrame`. (Completado: componente `frontend/src/components/DatasetTable.tsx` con métricas, filtros de fase, buscador de fotograma y exportación CSV).
- [x] **T4 — Integración en `AnalysisDetail.tsx` y estilos en `styles.css`**. Añadir toggle entre vista gráfica y dataset, sticky header y descarga CSV. (Completado: integrado con selector de modo de vista "Completa / Solo Gráficos / Solo Dataset" y estilos responsivos).
- [x] **T5 — Verificación integral**. Ejecutar tests Python (84 + nuevos) y compilar frontend con `npm run build`. (Completado: 100 tests Python OK en 0.4s y `npm run build:web` compila en 2.94s con 0 errores).

## Criterios de Aceptación
1. 84 tests existentes + nuevos tests de `test_keypoints.py` en verde.
2. La vista de subida y análisis en el frontend presenta la tabla completa de ángulos con sincronización interactiva al hacer click en un frame.
3. El código del detector y candidatos queda desacoplado en archivos de menos de 200 líneas.
