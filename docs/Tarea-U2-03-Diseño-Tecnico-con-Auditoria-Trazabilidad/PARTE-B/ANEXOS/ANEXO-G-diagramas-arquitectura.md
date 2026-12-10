# Anexo G: Diagramas de Arquitectura en Tamaño Original

Vistas arquitectónicas completas bajo el modelo **C4 (Niveles 1, 2 y 3)**, diagrama de **flujo de datos (variante Datos/IA)** y diagrama de **despliegue**, conforme a la [Guía 02 — Secciones 4, 8 y 10.2](../../Guia-02-diseño-tecnico/03-arquitectura.md).

---

## G1. C4 Nivel 1 — Diagrama de Contexto

```mermaid
flowchart LR
    EV["<b>Evaluador Único / Investigador</b><br/>Captura video, digitaliza Kinovea y ejecuta análisis"] -->|"Sube .mp4 y .csv; consulta métricas"| SYS["<b>Sistema de Concordancia Angular 2D</b><br/>Backend Python (FastAPI) + Frontend React"]
    EN["<b>Entrenador / Preparador</b><br/>Revisa evolución postural"] -->|"Consulta curvas y video anotado"| SYS
    DP["<b>Deportista Sub-18</b><br/>Ejecuta 10 tiros libres sin sensores"] -->|"Video sagital .mp4 (30 FPS)"| CAM["<b>Teléfono Celular (Pasivo)</b><br/>1920x1080, sin procesamiento en vivo"]
    CAM -->|"Transferencia USB / Drive"| EV
    KIN["<b>Kinovea v2025.2</b><br/>Goniometría manual 2D"] -->|"Coordenadas (x,y) en .csv"| EV
    SYS -->|"Tablas .csv, gráficas .png y tablero JSON"| EV
    SYS -->|"Curvas comparativas y feedback"| EN

    style SYS fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px
```

---

## G2. C4 Nivel 2 — Diagrama de Contenedores

```mermaid
flowchart TB
    EV["Evaluador / Entrenador"] -->|"HTTP local (navegador)"| WEB["<b>Aplicación Web SPA</b><br/>React 18 + Vite + Recharts/Chart.js<br/>Renderizado puro del JSON"]
    WEB -->|"REST API / JSON (HTTP)"| API["<b>API Analítica y Motor Cinemático</b><br/>Python 3 + FastAPI + Uvicorn<br/>MediaPipe, OpenCV, NumPy, Pandas, Pingouin"]
    API <-->|"Lectura / Escritura local"| FS["<b>Almacenamiento Local de Datos</b><br/>data/raw (.mp4, Kinovea .csv)<br/>data/processed (.csv, .png, anotados)"]

    style API fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px
```

---

## G3. C4 Nivel 3 — Diagrama de Componentes (Backend `backend/src/`)

```mermaid
flowchart TB
    WEB["Frontend React"] -->|"POST /api/analizar, GET /api/sesiones"| APP["<b>Router API</b><br/>api/app.py<br/>M1, M4, M5"]
    APP -->|"Orquesta análisis"| CORE["<b>Motor Angular y Estadístico</b><br/>core/analisis_tiro.py<br/>M2, M3, M4"]
    CORE -->|"Extrae landmarks 2D"| KP["<b>Módulo Keypoints (BlazePose Top-Down)</b><br/>core/keypoints/detector.py, candidates.py,<br/>normalization.py, models.py<br/>M2"]
    CORE -->|"Lee/escribe corpus y salidas"| FS["<b>Almacenamiento Local</b><br/>data/raw, data/processed<br/>M1, M5"]

    style CORE fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px
```

### Relación Componente $\rightarrow$ Módulo
- `api/app.py` $\rightarrow$ **M1** (ingesta `.mp4`/`.csv`), **M4** (exposición JSON y streaming Range 206 local para video de retroalimentación), **M5** (identificadores anónimos).
- `core/keypoints/` (`detector.py`, `candidates.py`, `normalization.py`, `models.py`, `constants.py`) $\rightarrow$ **M2** (detección *Top-Down* de hombro, codo, muñeca, cadera, rodilla y tobillo).
- `core/analisis_tiro.py` $\rightarrow$ **M2** (cálculo vectorial compartido), **M3** (alineación exacta por `Frame (i)`, `MAE`, `RMSE`, `ICC(2,1)` con `pingouin` y exportación `.csv`/`.png`), **M4** (renderizado de video anotado).

---

## G4. Flujo de Datos (Variante Datos / IA) y Despliegue

```mermaid
flowchart LR
    subgraph Hardware ["Laptop Personal (CPU estándar, sin GPU dedicada, modo offline)"]
        subgraph Docker ["Docker Compose (docker-compose.yml) / Procesos Locales"]
            FE["Contenedor Frontend<br/>React + Vite"] <-->|"HTTP / REST"| BE["Contenedor Backend<br/>FastAPI + MediaPipe + Pingouin"]
        end
        VOL[("Volúmenes Locales<br/>data/raw & data/processed")] <--> BE
    end
```
