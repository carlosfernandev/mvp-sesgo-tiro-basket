# Anexo J: Matriz de Trazabilidad Completa (Punta a Punta)

Trazabilidad íntegra desde el hallazgo de campo o restricción metodológica hasta el objetivo específico para los `14` requerimientos consolidados (`RF-01`–`RF-09` y `RNF-01`–`RNF-05`), sin huecos en los requerimientos **Must**, conforme a la [Guía 02 — Sección 9](../../Guia-02-diseño-tecnico/06-trazabilidad-y-estructura-doc.md) y el criterio de auditoría **C3.6**.

| Código | Prioridad | Hallazgo / RM de origen | Módulo | Componente / Contenedor | Entidades | Pantalla del prototipo | Objetivo específico |
| :---: | :---: | :---: | :---: | :--- | :--- | :--- | :---: |
| **RF-01** | **Must** | H1, RM-02 | **M1** | `api/app.py` (Backend FastAPI) | `SESION_LANZAMIENTO` | 1. Carga y lanzamiento (`UploadPanel`) | OE2 |
| **RF-02** | **Must** | RM-02, RM-03 | **M1** | `core/analisis_tiro.py` (Backend) | `SESION_LANZAMIENTO`, `REGISTRO_FOTOGRAMA` | 3. Tabla sincrónica (`DatasetTable`) | OE1, OE2 |
| **RF-03** | **Must** | H2, RM-01 | **M2** | `core/keypoints/detector.py` (MediaPipe) | `REGISTRO_FOTOGRAMA` | 2. Curvas angulares (`AngleChart`) | OE2 |
| **RF-04** | **Must** | RM-01, RM-03 | **M2** | `core/analisis_tiro.py` (Producto escalar) | `REGISTRO_FOTOGRAMA` | 2. Curvas angulares (`AngleChart`) | OE1, OE2 |
| **RF-05** | **Must** | RM-03 | **M3** | `core/analisis_tiro.py` (Alineación `Frame i`) | `SESION_LANZAMIENTO`, `REGISTRO_FOTOGRAMA` | 3. Tabla sincrónica (`DatasetTable`) | OE3 |
| **RF-06** | **Must** | RM-04 | **M3** | `core/analisis_tiro.py` (`pingouin.intraclass_corr`) | `RESULTADO_CONCORDANCIA`, `RESUMEN_CORPUS` | 3. Panel de métricas (`AnalysisDetail`) | OE3 |
| **RF-07** | **Should** | H1, H3, RM-04 | **M3** | `core/analisis_tiro.py` (Exportación CSV/PNG) | `REGISTRO_FOTOGRAMA`, `RESULTADO_CONCORDANCIA` | 4. Historial (`HistoryPanel`) | OE2, OE3 |
| **RF-08** | **Must** | H3, RM-04 | **M4** | `api/app.py` + SPA React (`frontend/src/`) | `REGISTRO_FOTOGRAMA`, `RESULTADO_CONCORDANCIA`, `RESUMEN_CORPUS` | 2 y 3. Curvas, tabla y métricas | OE2, OE3 |
| **RF-09** | **Could** | H3 | **M4** | `core/analisis_tiro.py` + `VideoPlayer.tsx` | `SESION_LANZAMIENTO` | 4. Reproductor sincronizado (`VideoPlayer`) | OE2 |
| **RNF-01** | **Must** | RM-02 | **M5** | Contenedores locales CPU (`docker-compose.yml`) | `SESION_LANZAMIENTO` | 1. Carga sin webcam (`UploadPanel`) | OE2 |
| **RNF-02** | **Must** | RM-03 | **M3** | `core/analisis_tiro.py` (Guardia `desfase = 0`) | `REGISTRO_FOTOGRAMA` | 3. Tabla sincrónica (`DatasetTable`) | OE3 |
| **RNF-03** | **Must** | RM-03, RM-04 | **M3** | `core/analisis_tiro.py` (Cálculo determinista) | `RESULTADO_CONCORDANCIA` | 3. Panel de métricas (`AnalysisDetail`) | OE3 |
| **RNF-04** | **Must** | RM-05 | **M5** | `api/app.py` + almacenamiento local (`data/`) | `SUJETO`, `SESION_LANZAMIENTO` | 4. Historial codificado (`HistoryPanel`) | OE1, OE2 |
| **RNF-05** | **Should** | H3 | **M4** | SPA React (`AngleChart`, `DatasetTable`) | `RESULTADO_CONCORDANCIA` | 2 y 3. Tablero de resultados | OE3 |
