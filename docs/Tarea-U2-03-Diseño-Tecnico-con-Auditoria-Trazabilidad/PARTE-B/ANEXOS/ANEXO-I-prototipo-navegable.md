# Anexo I: Prototipo Navegable y Pantallas del Tablero React

Especificación funcional del prototipo web implementado en React (`frontend/src/`), conforme a la [Guía 02 — Sección 6](../../Guia-02-diseño-tecnico/05-prototipo.md) y la variante **Datos, analítica o IA** ([Sección 8](../../Guia-02-diseño-tecnico/06-decisiones-y-variantes.md)).

---

## I1. Acceso al Prototipo y Documentación de Diseño

El prototipo es una aplicación web funcional local (**React 18 + Vite** conectado a la API **FastAPI**) incluida en este repositorio, acompañada de su documentación de diseño visual:
- **Código fuente del prototipo:** [frontend/src/App.tsx](../../../../frontend/src/App.tsx)
- **Documentación visual y maqueta navegable:** [docs/prototipo/INDEX.md](../../../prototipo/INDEX.md) ([wireframes.md](../../../prototipo/wireframes.md), [kit-diseno-frontend.md](../../../prototipo/kit-diseno-frontend.md) e [index.html](../../../prototipo/index.html))
- **Ejecución local en navegador:**
  - Con Docker Compose: `docker compose up` y abrir `http://localhost:5173` (o puerto configurado en `docker-compose.yml`).
  - En modo desarrollo local: iniciar backend FastAPI y ejecutar `npm run dev` en `frontend/`.

*(Nota para entrega en PDF: adjuntar capturas de pantalla de las 4 vistas ejecutándose localmente con datos reales o de prueba, y verificar que cualquier enlace externo de video/repositorio abra sin pedir permisos).*

---

## I2. Mapa de Componentes y Pantallas

| Pantalla | Componentes React | Requerimientos cubiertos | Descripción operativa |
| :--- | :--- | :---: | :--- |
| **1. Carga y lanzamiento de análisis** | `UploadPanel.tsx` | `RF-01`, `RNF-01` | Selector de archivo `.mp4` y `.csv` de Kinovea; botón de envío asíncrono al backend sin activar cámara web ni métricas de latencia. |
| **2. Curvas angulares y línea de fases** | `AnalysisDetail.tsx`, `AngleChart.tsx`, `PhaseTimeline.tsx` | `RF-04`, `RF-08` | Gráfico interactivo de $\theta_{\text{MediaPipe}}$ vs. $\theta_{\text{Kinovea}}$ por fotograma/tiempo y banda de fases del tiro libre. |
| **3. Tabla sincrónica y métricas** | `DatasetTable.tsx`, `AnalysisDetail.tsx` | `RF-05`, `RF-06`, `RF-08`, `RNF-02` | Tabla con `Frame (i)`, `Tiempo (s)`, ángulos y $\Delta\theta_i$, junto al resumen de `MAE`, `RMSE`, `ICC(2,1)` y etiqueta de Koo & Li. |
| **4. Historial y reproductor sincronizado** | `HistoryPanel.tsx`, `SessionPicker.tsx`, `VideoPlayer.tsx`, `EmptyState.tsx` | `RF-08`, `RF-09`, `RNF-04` | Listado de sesiones codificadas anónimamente (`S01_T01`, etc.) y reproductor sincronizado con video anotado de retroalimentación. |
