# Backlog de Issues — Migración FastAPI, Workspace Sincronizado y Kinovea

> **Fuentes / Referencias:** [docs/ADR/README.md](../ADR/README.md), [02-requisitos.md](../CONTEXTO/02-requisitos.md), [03-arquitectura-y-contratos.md](../CONTEXTO/03-arquitectura-y-contratos.md), [decisiones-tecnicas.md](../decisiones-tecnicas.md)

Backlog organizado en **4 épicas** para convertir las decisiones aceptadas (`ADR-001`..`ADR-004`) en *issues* de GitHub mediante `gh issue create`.

---

## Resumen de Épicas

| Épica | Alcance | ADRs | Issues |
| :--- | :--- | :--- | :--- |
| **EP-01: Backend FastAPI & Persistencia** | API asíncrona, SQLite JSON, pipeline BlazePose y artefactos Kinovea | `ADR-001`, `ADR-002`, `ADR-003` | `ISS-01` .. `ISS-05` |
| **EP-02: Setup Frontend & UI Base** | Tailwind CSS, tema oscuro, Zustand (`activeFrame`) y componentes base | `ADR-004` | `ISS-06` .. `ISS-08` |
| **EP-03: Workspace & Sincronización** | `<video>` + `<canvas>` overlay (MediaPipe + Kinovea) + Recharts + tabla | `ADR-002`, `ADR-004` | `ISS-09` .. `ISS-12` |
| **EP-04: Historial & Cola de Tareas** | Barra lateral de sesiones, polling cada 2 s y carga de análisis previos | `ADR-001`, `ADR-003` | `ISS-13` .. `ISS-14` |

---

## EP-01: Backend FastAPI, Persistencia y Artefactos Kinovea

### `ISS-01`: Setup base de FastAPI, configuración y migración de endpoints de lectura
- **Labels:** `epic:backend`, `adr:ADR-001`, `núcleo`
- **Referencias:** `ADR-001`, `RF-02`, `RNF-01`
- **Descripción:** Crear la aplicación FastAPI (`uvicorn`) manteniendo intactos los módulos puros en `backend/src/core/`. Migrar `/api/health` y las rutas de consulta existentes, configurar CORS para `localhost`/`127.0.0.1` y actualizar `backend/requirements.txt`, `backend/Dockerfile` y `docker-compose.yml`.
- **Criterios de aceptación:**
  - [ ] `GET /api/health` responde `200` con estado del servicio.
  - [ ] El servidor levanta en `docker compose up --build backend` en puerto `5001` sin GPU.
  - [ ] No se agregan métricas de latencia ni procesamiento en tiempo real (`RNF-02`).

### `ISS-02`: Esquema SQLite con columna JSON y almacenamiento local de videos
- **Labels:** `epic:backend`, `adr:ADR-003`, `núcleo`
- **Referencias:** `ADR-003`, `RF-03`, `RNF-04`
- **Descripción:** Implementar la capa de persistencia en SQLite (archivo en volumen persistente) para registrar jobs (`id`, `status`: `PENDING`/`PROCESSING`/`COMPLETED`/`FAILED`, `created_at`, `video_path`, `metadata_json`, `result_json`, `error_message`) y guardar los `.mp4` subidos en carpeta local con identificadores anónimos.
- **Criterios de aceptación:**
  - [ ] Tras reiniciar el contenedor `backend`, los análisis previos y su historial siguen disponibles (`ADR-003` `P01`).
  - [ ] Ninguna ruta o registro almacena datos personales del deportista (`RNF-04`).
  - [ ] Existe configuración o comando para limpieza de videos antiguos (política de retención).

### `ISS-03`: Endpoint `POST /videos` con `BackgroundTasks` y `GET /jobs/{id}/status`
- **Labels:** `epic:backend`, `adr:ADR-001`, `núcleo`
- **Referencias:** `ADR-001` (`P01`, `P02`), `RF-02`, `RF-08`
- **Descripción:** Implementar subida de `.mp4` que persista el archivo, cree el job en SQLite como `PENDING` y lance BlazePose en segundo plano con `BackgroundTasks`. Exponer `GET /jobs/{id}/status` para polling ligero cada 2 s.
- **Criterios de aceptación:**
  - [ ] `POST /videos` responde inmediatamente (`202 Accepted`) con `job_id` y `status: "PENDING"`.
  - [ ] `GET /jobs/{id}/status` devuelve `PENDING`, `COMPLETED` o `FAILED` (con `error` legible) sin bloquear otras peticiones.
  - [ ] Se valida tamaño máximo de subida y formato `.mp4`.

### `ISS-04`: Contrato JSON único por análisis (`GET /analysis/{id}`) y reglas de `status_badge`
- **Labels:** `epic:backend`, `adr:ADR-001`, `adr:ADR-002`, `núcleo`
- **Referencias:** `ADR-001` (`P03`), `03-arquitectura-y-contratos.md`
- **Descripción:** Definir el payload único de `GET /analysis/{id}` con `metadata` (`fps`, `total_frames`, `width`, `height`) y el arreglo de `frames` (`frame_index`, `timestamp`, `landmarks` normalizados `[0, 1]` con `x, y, z, visibility`, `calculated_angles`, `status_badge`), aplicando las reglas numéricas exactas en Python (ej. `visibility < 0.65` → `LOW_CONFIDENCE`) y la estrategia de FPS definida (30 FPS fijos o nativos).
- **Criterios de aceptación:**
  - [ ] Todos los cálculos angulares y de badges ocurren exclusivamente en Python.
  - [ ] `GET /analysis/{id}` devuelve `404` si no existe y `409` si el job aún está `PENDING`.
  - [ ] Tests unitarios con `TestClient` cubren payload, badges de oclusión y errores.

### `ISS-05`: Soporte flexible de artefactos Kinovea (`.json`, `.csv`, `.kva`) y proyección normalizada
- **Labels:** `epic:backend`, `adr:ADR-002`, `núcleo`
- **Referencias:** `ADR-002`, `RF-05`, `RF-06`, `RF-07`, `RNF-05`
- **Descripción:** Extender `backend/src/core/comparacion_kinovea.py` y el endpoint de comparación en FastAPI para aceptar de forma flexible `.json` (exportación nativa de Kinovea 2025.2), `.csv` y `.kva`. Exponer `kinovea_points` normalizados `[0, 1]` por frame cuando se provea `.kva` (usando `<TrackPoint>`/`<Calibration>` + `<ImageSize>`) o `.json` con `dataUnit == "px"` (origen centrado `(width/2, height/2)` e inversión de eje Y).
- **Criterios de aceptación:**
  - [ ] La comparación (`MAE`, `RMSE`, `ICC(2,1)` con `pingouin`) funciona con `.csv` o `.json`, y certifica rango de frames cuando se incluye `.kva`.
  - [ ] Si hay calibración en `cm` sin `.kva`, se calculan métricas normalmente y `kinovea_points` queda `null` (sin inventar proyección).
  - [ ] Tests sintéticos cubren `.json`, `.csv` y `.kva` (incluyendo mismatch `422`).

---

## EP-02: Setup Frontend & UI Base

### `ISS-06`: Configuración de Tailwind CSS con migración progresiva y tema oscuro
- **Labels:** `epic:frontend-setup`, `adr:ADR-004`, `ampliación`
- **Referencias:** `ADR-004` (`P02`)
- **Descripción:** Instalar y configurar Tailwind CSS en `frontend/` respetando la convivencia progresiva con el CSS actual (empezando por el layout principal `h-screen` tipo *workbench*).
- **Criterios de aceptación:**
  - [ ] `npm run build` (`tsc --noEmit && vite build`) compila sin errores.
  - [ ] Las vistas existentes no sufren regresiones visuales durante la transición.

### `ISS-07`: Componentes base de UI (Dropzone, Badges, Table y Modales)
- **Labels:** `epic:frontend-setup`, `adr:ADR-004`, `ampliación`
- **Referencias:** `ADR-004`, `RF-08`, `RF-09`
- **Descripción:** Incorporar primitivos de **Shadcn UI** (o equivalentes sobre Tailwind) para carga de archivos (`.mp4` + artefactos Kinovea `.json`/`.csv`/`.kva`), badges de estado (`OPTIMAL`, `LOW_CONFIDENCE`, `ANOMALY`) y tabla de fotogramas.
- **Criterios de aceptación:**
  - [ ] El selector de archivos acepta `.mp4` y opcionalmente `.json`/`.csv`/`.kva` de Kinovea.
  - [ ] Los badges reflejan visualmente los estados devueltos por Python sin lógica de umbrales en React.

### `ISS-08`: Store global de sincronización (`activeFrame`) con Zustand
- **Labels:** `epic:frontend-setup`, `adr:ADR-004`, `ampliación`
- **Referencias:** `ADR-004` (`P01`)
- **Descripción:** Crear el store de Zustand para centralizar `activeFrame`, `fps`, estado de reproducción y toggles de capas (`showMediaPipe`, `showKinovea`, articulaciones visibles) compartidos entre reproductor, `<canvas>`, gráfica y tabla.
- **Criterios de aceptación:**
  - [ ] Actualizar `activeFrame` no provoca re-renders innecesarios en componentes no suscritos.
  - [ ] Existe helper de conversión consistente `frame <-> timestamp` (`frame / fps`).

---

## EP-03: Workspace & Sincronización

### `ISS-09`: Reproductor `<video>` sincronizado bidireccionalmente con `activeFrame`
- **Labels:** `epic:workspace`, `adr:ADR-002`, `adr:ADR-004`, `núcleo`
- **Referencias:** `ADR-004` (`P01`), `RF-09`
- **Descripción:** Conectar el elemento `<video>` al store de `activeFrame`: al reproducir actualiza el fotograma activo, y al recibir un salto desde tabla o gráfica posiciona `video.currentTime = activeFrame / fps`.
- **Criterios de aceptación:**
  - [ ] Hacer clic en un punto del gráfico o fila de la tabla salta al segundo exacto del video.
  - [ ] Soporta avance/retroceso cuadro a cuadro.

### `ISS-10`: `<canvas>` overlay sincronizado para MediaPipe y tríadas Kinovea
- **Labels:** `epic:workspace`, `adr:ADR-002`, `núcleo`
- **Referencias:** `ADR-002` (`P01`, `P02`), `RF-09`
- **Descripción:** Implementar el `<canvas>` superpuesto al `<video>` con `ResizeObserver` respetando la relación de aspecto real (`videoWidth`/`videoHeight`) para dibujar en el `activeFrame`:
  1. Esqueleto/landmarks de MediaPipe.
  2. Capa opcional de tríadas Kinovea (`kinovea_points`) en color diferenciado cuando el frame esté cubierto.
- **Criterios de aceptación:**
  - [ ] Los puntos permanecen alineados sobre el tirador al redimensionar la ventana (`ADR-002` `P01`).
  - [ ] Los toggles permiten encender/apagar MediaPipe y Kinovea en vivo sin llamadas al backend (`ADR-002` `P02`).

### `ISS-11`: Gráficas interactivas con Recharts sincronizadas con `activeFrame`
- **Labels:** `epic:workspace`, `adr:ADR-004`, `núcleo`
- **Referencias:** `ADR-004`, `RF-09`
- **Descripción:** Renderizar curvas de trayectoria angular ($\theta_{\text{MediaPipe}}$ vs. $\theta_{\text{Kinovea}}$) y error residual ($\Delta\theta$) usando Recharts (ya instalado), con marcador vertical en `activeFrame` y clic para navegar al frame.
- **Criterios de aceptación:**
  - [ ] Cero cálculos estadísticos o angulares en React; solo grafica el JSON del backend.
  - [ ] El cursor/línea de referencia sigue `activeFrame` y permite hacer clic para saltar en el video.

### `ISS-12`: Tabla sincrónica de fotogramas y tarjetas de métricas (`MAE`, `RMSE`, `ICC(2,1)`)
- **Labels:** `epic:workspace`, `adr:ADR-004`, `núcleo`
- **Referencias:** `RF-09`, `RNF-05`
- **Descripción:** Mostrar las tarjetas de concordancia (`MAE`, `RMSE`, `ICC(2,1)`, IC 95%, `p-valor`, clasificación Koo & Li) y la tabla de fotogramas con filtros por `status_badge` y selección sincronizada con `activeFrame` (render estándar para `< 1,000` filas).
- **Criterios de aceptación:**
  - [ ] Al hacer clic en una fila, `activeFrame` se actualiza y el video + canvas + gráfico saltan a ese fotograma.
  - [ ] Los filtros por badge (`LOW_CONFIDENCE`, etc.) funcionan sin lag perceptible.

---

## EP-04: Historial & Cola de Tareas

### `ISS-13`: Polling ligero de jobs (`GET /jobs/{id}/status`) y barra lateral de cola
- **Labels:** `epic:history`, `adr:ADR-001`, `núcleo`
- **Referencias:** `ADR-001` (`P02`), `RF-08`
- **Descripción:** Implementar el hook/servicio de polling cada 2 s tras subir un video, mostrando el progreso (`PENDING` → `COMPLETED` / `FAILED`) en la barra lateral de tareas y deteniendo el polling al finalizar o desmontar.
- **Criterios de aceptación:**
  - [ ] El polling se detiene automáticamente al recibir `COMPLETED` o `FAILED`.
  - [ ] Los errores de procesamiento muestran un mensaje claro sin romper la UI.

### `ISS-14`: Listado de historial y carga de análisis previos desde SQLite
- **Labels:** `epic:history`, `adr:ADR-003`, `núcleo`
- **Referencias:** `ADR-003` (`P01`), `RF-09`
- **Descripción:** Conectar la barra lateral al endpoint de historial para listar análisis guardados y cargar cualquier sesión previa (`GET /analysis/{id}`) en el *workspace* junto con su video asociado.
- **Criterios de aceptación:**
  - [ ] Al recargar la página o reiniciar el backend, los análisis previos aparecen en el historial y se cargan completos al seleccionarlos.

---

## Guía rápida para subir a GitHub con `gh` CLI

Antes de crear los issues, podés crear las etiquetas base en el repo (si aún no existen):

```bash
gh label create "epic:backend" --color "0E8A16" --force
gh label create "epic:frontend-setup" --color "1D76DB" --force
gh label create "epic:workspace" --color "5319E7" --force
gh label create "epic:history" --color "FBCA04" --force
gh label create "núcleo" --color "B60205" --force
gh label create "ampliación" --color "C5DEF5" --force
```

Ejemplo de creación de un issue desde terminal:

```bash
gh issue create \
  --title "[EP-01] Setup base de FastAPI, configuración y migración de endpoints de lectura" \
  --label "epic:backend,núcleo" \
  --body "Ver especificación completa de ISS-01 en docs/planificacion/backlog-issues.md"
```
