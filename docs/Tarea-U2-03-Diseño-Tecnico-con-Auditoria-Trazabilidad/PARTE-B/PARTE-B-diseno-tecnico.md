# Parte B: Diseño Técnico Detallado de la Solución

Sección de diseño técnico del anteproyecto **Evaluación de concordancia angular 2D entre MediaPipe y Kinovea en tiro libre de baloncesto**, elaborada conforme a la [Tarea U2_03 (Parte B)](../INSTRUCCIONES/01-instrucciones-requerimientos-diseño.md) y la [Guía 02](../Guia-02-diseño-tecnico/INDEX.md).

> **Variante aplicada (Guía 02, sección 8):** Este proyecto corresponde a la variante **Datos, analítica o inteligencia artificial** ([06-decisiones-y-variantes.md](../Guia-02-diseño-tecnico/06-decisiones-y-variantes.md)). En consecuencia, se refuerza el diagrama de flujo de datos (origen, preparación, alineación, cálculo métrico y visualización), la calidad/sincronización de entradas y las métricas objetivo (`MAE`, `RMSE`, `ICC(2,1)` bajo Koo & Li), orientando el prototipo de interfaz hacia el tablero analítico de resultados.

---

## B1. Módulos del Sistema (Guía 02, sección 3.2)

Los requerimientos consolidados en la [Parte A](../PARTE-A/PARTE-A-requerimientos-consolidados.md) se agrupan en cinco módulos derivados de las etapas del proceso propuesto **TO-BE** ([Anexo D](../PARTE-A/ANEXOS/ANEXO-D-procesos-as-is-to-be.md)), incorporando un módulo transversal de operación *offline* y protección de datos.

### Cinco módulos cubren de forma completa los `11` requerimientos Must, `1` Should y `1` Could

| Módulo | Requerimientos por prioridad (MoSCoW) | Actores | Etapa del TO-BE |
| :--- | :--- | :--- | :--- |
| **M1. Ingesta y Preparación Temporal** | **Must:** `RF-01`, `RF-02` | Evaluador, Sistema | Pasos 2 y 3 |
| **M2. Extracción de Pose y Cálculo Angular 2D** | **Must:** `RF-03`, `RF-04` | Sistema | Paso 4 |
| **M3. Alineación Temporal y Concordancia Estadística** | **Must:** `RF-05`, `RF-06`, `RNF-02`, `RNF-03` · **Should:** `RF-07` | Evaluador, Sistema | Paso 5 |
| **M4. Visualización y Retroalimentación Técnica** | **Must:** `RF-08` · **Could:** `RF-09` | Evaluador, Entrenador, Deportista, Sistema | Paso 6 |
| **M5. Operación Offline y Anonimización Transversal** | **Must:** `RNF-01`, `RNF-04` | Evaluador, Sistema | Transversal |

- **M1. Ingesta y Preparación Temporal:** Tiene como propósito recibir de forma asíncrona los archivos de entrada y establecer la base temporal común sin captura en vivo, atendiendo el hallazgo **H1** y la restricción **RM-02**. Maneja los metadatos del archivo `.mp4` (1920×1080, 30 FPS), el archivo `.csv` crudo de Kinovea v2025.2 y la entidad `SESION_LANZAMIENTO` con índices enteros `Frame (i)` y estampas $t_i = i / 30$.

- **M2. Extracción de Pose y Cálculo Angular 2D:** Tiene como propósito detectar sin marcadores físicos los puntos anatómicos en plano sagital derecho mediante MediaPipe Pose (BlazePose, enfoque *Top-Down*) y calcular los ángulos internos aplicando la misma función vectorial de producto escalar tanto a MediaPipe como a Kinovea, atendiendo **H2**, **RM-01** y **RM-03**. Maneja arreglos de coordenadas 2D $(P_1, P_2, P_3)$ de codo y rodilla y puebla `theta_mediapipe` y `theta_kinovea` en `REGISTRO_FOTOGRAMA`.

- **M3. Alineación Temporal y Concordancia Estadística:** Tiene como propósito filtrar la serie automática al rango exacto de fotogramas `Frame (i)` digitalizados en Kinovea (tolerancia de `0` fotogramas desalineados) y cuantificar el error y acuerdo absoluto del prototipo, atendiendo **H1**, **RM-03** y **RM-04**. Consume las series de `REGISTRO_FOTOGRAMA` y genera las entidades `RESULTADO_CONCORDANCIA` (`MAE`, `RMSE`, $\Delta\theta_i$, `ICC(2,1)`, IC 95 %, $p$-valor, clasificación Koo & Li) y `RESUMEN_CORPUS` ($M = 10$), además de archivos `.csv` y `.png`.

- **M4. Visualización y Retroalimentación Técnica:** Tiene como propósito presentar en el cliente web React las tablas sincrónicas, curvas $\theta_{\text{MediaPipe}}$ vs. $\theta_{\text{Kinovea}}$, indicadores con etiqueta Koo & Li y video anotado opcional sin ejecutar cálculos matemáticos en el navegador, atendiendo **H3** y **RM-04**. Consume exclusivamente el payload JSON serializado desde `REGISTRO_FOTOGRAMA`, `RESULTADO_CONCORDANCIA` y `RESUMEN_CORPUS`.

- **M5. Operación Offline y Anonimización Transversal:** Tiene como propósito garantizar la ejecución íntegra en modo *offline* sobre CPU estándar (sin GPU dedicada ni streaming) y proteger la identidad del deportista menor de edad conforme a LOPDP, atendiendo **RM-02** y **RM-05**. Gestiona la entidad `SUJETO` (`codigo_sujeto`) y las rutas locales codificadas en `data/raw` y `data/processed` sin almacenar nombres ni cédulas.

---

## B2. Arquitectura del Sistema (Guía 02, sección 4)

### Estilo arquitectónico
Se adopta una arquitectura **cliente-servidor desacoplada en capas (API REST en Python + SPA en React)** con procesamiento estrictamente asíncrono en servidor local. Este estilo se justifica porque aísla todo el cómputo de visión por computador, cálculo vectorial y estadística en Python (`FastAPI` + librerías científicas), dejando a React exclusivamente como capa de presentación del JSON devuelto, lo que evita duplicar lógica matemática en el navegador y facilita verificar la reproducibilidad (`RNF-03`).

### Vista C4 — Nivel 1: Contexto
*El prototipo integra captura audiovisual pasiva y referencia manual externa sin hardware invasivo en cancha.*

```mermaid
flowchart LR
    EV["<b>Evaluador Único / Investigador</b><br/>Digitaliza en Kinovea y ejecuta análisis"] -->|"Carga .mp4 y .csv; consulta métricas"| SYS["<b>Sistema de Concordancia Angular 2D</b><br/>Backend Python + Frontend React"]
    EN["<b>Entrenador / Preparador</b><br/>Revisa evolución postural"] -->|"Consulta curvas y resultados"| SYS
    DP["<b>Deportista Sub-18</b><br/>Ejecuta 10 tiros libres sin sensores"] -->|"Video sagital .mp4"| CAM["<b>Teléfono Celular (Pasivo)</b><br/>Captura 1920x1080 a 30 FPS"]
    CAM -->|"Archivo .mp4 (USB/Drive)"| EV
    KIN["<b>Kinovea v2025.2</b><br/>Digitalización manual 2D"] -->|"Coordenadas (x,y) en .csv"| EV
    SYS -->|"Tablas .csv, gráficas .png y tablero"| EV
    SYS -->|"Curvas y video anotado"| EN

    style SYS fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px
```

**Narrativa de Contexto:** El **Evaluador Único** captura de forma pasiva los lanzamientos del **Deportista Sub-18** mediante un teléfono celular en plano sagital derecho (sin marcadores físicos), digitaliza la referencia manual en **Kinovea v2025.2** y carga ambos archivos (`.mp4` y `.csv`) en el **Sistema de Concordancia Angular 2D**. El sistema procesa los datos de manera asíncrona y devuelve tablas sincrónicas, métricas (`MAE`, `RMSE`, `ICC(2,1)`) y curvas comparativas que el evaluador y el **Entrenador** utilizan para validar la concordancia del prototipo y retroalimentar la mecánica del tiro libre.

### Vista C4 — Nivel 2: Contenedores
*Tres contenedores desacoplan la interfaz de visualización, el motor analítico en Python y el almacenamiento local del corpus.*

```mermaid
flowchart TB
    EV["Evaluador / Entrenador"] -->|"HTTP (navegador local)"| WEB["<b>Aplicación Web SPA</b><br/>React 18 + Vite + Recharts/Chart.js<br/>Presentación pura de resultados"]
    WEB -->|"REST API / JSON (HTTP local)"| API["<b>API Analítica y Motor Cinemático</b><br/>Python 3 + FastAPI + Uvicorn<br/>MediaPipe, OpenCV, NumPy, Pandas, Pingouin"]
    API <-->|"Lectura/escritura de archivos"| FS["<b>Almacenamiento Local de Datos</b><br/>Sistema de archivos (data/raw, data/processed)<br/>Videos .mp4, CSV Kinovea, salidas .csv/.png"]

    style API fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px
```

**Narrativa de Contenedores:**
- **Aplicación Web SPA (React 18 + Vite + Recharts/Chart.js):** Presenta las pantallas de carga de archivos, selección de sesiones, tablas sincrónicas, curvas angulares comparativas y métricas de concordancia consumiendo exclusivamente JSON vía HTTP/REST (`M4`), sin cálculos matemáticos en el cliente.
- **API Analítica y Motor Cinemático (Python 3 + FastAPI + Uvicorn):** Expone los endpoints REST locales y orquesta la ingesta de video/CSV (`M1`), la inferencia *Top-Down* con `MediaPipe` y cálculo vectorial con `NumPy` (`M2`), la alineación por `Frame (i)` y cálculo de `MAE`/`RMSE`/`ICC(2,1)` con `Pandas` y `Pingouin` (`M3`), así como la anonimización y ejecución *offline* en CPU (`M5`).
- **Almacenamiento Local de Datos (`data/raw`, `data/processed`):** Persiste de forma local y anonimizada el corpus de videos `.mp4`, los `.csv` exportados de Kinovea y los artefactos generados (`.csv` sincrónicos, gráficos `.png` y videos anotados).

### Vista C4 — Nivel 3: Componentes del Backend (Resumen; detalle en Anexo G)
Dentro del contenedor **API Analítica**, los componentes de código se corresponden directamente con los módulos:
- **Router API (`api/app.py`) $\rightarrow$ `M1`, `M4`, `M5`:** Recibe cargas `.mp4`/`.csv`, valida identificadores de sesión anónimos y serializa la respuesta JSON para React.
- **Detector de Keypoints (`core/keypoints/`) $\rightarrow$ `M2`:** Aplica BlazePose *Top-Down* cuadro a cuadro y normaliza las tríadas articulares de codo y rodilla.
- **Motor Angular y Estadístico (`core/analisis_tiro.py`) $\rightarrow$ `M2`, `M3`, `M4`:** Ejecuta el cálculo vectorial compartido, alinea series por `Frame (i)`, calcula `MAE`, `RMSE`, `ICC(2,1)` (Koo & Li) y genera exportaciones `.csv`/`.png`/`.mp4` anotado.

### Flujo de Datos (Variante Datos / IA)
*Cinco etapas secuenciales aseguran la trazabilidad desde el video crudo hasta el tablero de concordancia.*

```mermaid
flowchart LR
    D1["<b>1. Origen</b><br/>.mp4 (1920x1080, 30 FPS)<br/>+ .csv Kinovea (x,y)"] --> D2["<b>2. Preparación</b><br/>Indexación Frame (i)<br/>y estampa t_i = i/30"]
    D2 --> D3["<b>3. Extracción y Ángulos</b><br/>MediaPipe Top-Down +<br/>producto escalar compartido"]
    D3 --> D4["<b>4. Alineación y Métricas</b><br/>Cruce exacto Frame (i)<br/>MAE, RMSE, ICC(2,1)"]
    D4 --> D5["<b>5. Visualización</b><br/>JSON -> Tablas y curvas<br/>en tablero React"]

    style D4 fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px
```

### Despliegue
El sistema se despliega de forma **local y *offline* en una laptop personal con CPU estándar (sin GPU dedicada)**, sin dependencias de servicios en la nube ni cámaras en vivo. Opcionalmente, los contenedores de **Frontend (React)** y **Backend (FastAPI)** cuentan con configuración reproducible mediante **Docker Compose** (`docker-compose.yml`), montando los volúmenes locales `data/raw` y `data/processed` para conservar el corpus y las salidas anonimizadas en disco.

---

## B3. Modelo de Datos y Protección de Datos (Guía 02, sección 5)

Las entidades se derivan directamente de los artefactos del proceso **TO-BE** (video `.mp4`, exportación `.csv` de Kinovea, tabla sincrónica `pandas.DataFrame` y matriz resumen del corpus). El modelo lógico/tabular y el diccionario de datos completo se detallan en el [Anexo H](./ANEXOS/ANEXO-H-modelo-datos-diccionario.md).

### Modelo conceptual: cinco entidades enlazan el corpus anonimizado con las métricas por lanzamiento y globales

```mermaid
erDiagram
    SUJETO ||--o{ SESION_LANZAMIENTO : "ejecuta"
    SESION_LANZAMIENTO ||--|{ REGISTRO_FOTOGRAMA : "contiene"
    SESION_LANZAMIENTO ||--|{ RESULTADO_CONCORDANCIA : "evalua"
    RESUMEN_CORPUS ||--|{ RESULTADO_CONCORDANCIA : "consolida"

    SUJETO {
        string codigo_sujeto PK
        string categoria
        string lateralidad
    }
    SESION_LANZAMIENTO {
        string id_sesion PK
        string codigo_sujeto FK
        string ruta_mp4
        string ruta_kinovea_csv
        int fps
        int total_frames_alineados
    }
    REGISTRO_FOTOGRAMA {
        string id_sesion FK
        int frame_i
        float tiempo_s
        string articulacion
        float theta_mediapipe
        float theta_kinovea
        float delta_theta
    }
    RESULTADO_CONCORDANCIA {
        string id_resultado PK
        string id_sesion FK
        string id_corpus FK
        string articulacion
        float mae
        float rmse
        float icc_2_1
        string ic_95
        float p_valor
        string clasificacion_koo_li
    }
    RESUMEN_CORPUS {
        string id_corpus PK
        int total_lanzamientos
        float mae_media
        float mae_sd
        float rmse_media
        float rmse_sd
        float icc_media
        float icc_sd
    }
```

**Verificación cruzada de entidades:** Cada requerimiento cuenta con soporte de almacenamiento (`RF-02` y `RF-05` en `REGISTRO_FOTOGRAMA`; `RF-06` en `RESULTADO_CONCORDANCIA` y `RESUMEN_CORPUS`), y ninguna entidad queda sin uso en los módulos `M1–M5`.

### Nota de protección de datos personales (LOPDP)
Conforme a la **Ley Orgánica de Protección de Datos Personales (LOPDP)** de Ecuador, las grabaciones audiovisuales (`.mp4`) y métricas cinemáticas de un deportista menor de edad (Sub-18) constituyen datos personales sensibles. El sistema garantiza su resguardo mediante: (1) **anonimización estricta** en código (`codigo_sujeto` e `id_sesion`, sin nombres ni cédulas en `.csv`, `.json` o interfaz web, según `RNF-04`); (2) **procesamiento exclusivamente local (*offline*)** sin transferencia a servicios externos en la nube (`RNF-01`); y (3) acceso restringido al evaluador único bajo consentimiento informado firmado en presencia del representante legal.

---

## B4. Prototipo de Pantallas Clave (Guía 02, sección 6)

Siguiendo la variante **Datos, analítica o IA**, el prototipo se concentra en **4 pantallas clave** del tablero analítico implementado en React (`frontend/src/`), cubriendo las tareas principales del **TO-BE** y los requerimientos **Must**. Al tratarse de un sistema de ejecución estrictamente local/*offline* en CPU (`RNF-01`) con videos protegidos bajo LOPDP (`RNF-04`), no se expone un enlace navegable público: la evidencia funcional se documenta mediante capturas reales del cliente React operando sobre un video en plano sagital de un jugador (avance actual con extracción 2D, fases y curvas, previo a integrar el `.csv` de Kinovea y el cálculo final de métricas), detalladas en el [Anexo I](./ANEXOS/ANEXO-I-prototipo-navegable.md).

### Cuatro pantallas clave materializan las tareas del TO-BE y cubren el 100 % de los flujos de usuario

| Tarea del TO-BE | Pantalla clave | Requerimientos | Hallazgo / RM |
| :--- | :--- | :---: | :---: |
| Cargar video `.mp4` y `.csv` de Kinovea | **1. Carga y lanzamiento de análisis (`UploadPanel`)** | `RF-01`, `RNF-01` | H1, RM-02 |
| Analizar trayectoria angular de codo y rodilla | **2. Curvas angulares comparativas y fases (`AngleChart` + `PhaseTimeline`)** | `RF-04`, `RF-08` | H2, H3 |
| Verificar alineación y concordancia estadística | **3. Tabla sincrónica y métricas (`DatasetTable` + Panel de Métricas)** | `RF-05`, `RF-06`, `RF-08` | RM-03, RM-04 |
| Consultar sesiones pasadas y retroalimentar | **4. Historial de sesiones y reproductor (`HistoryPanel` + `VideoPlayer`)** | `RF-08`, `RF-09`, `RNF-04` | H1, H3, RM-05 |

1. **Pantalla 1 — Carga y lanzamiento de análisis (`UploadPanel`):** Utilizada por el **Evaluador Único** para seleccionar el archivo `.mp4` (plano sagital) y el `.csv` exportado de Kinovea e iniciar el procesamiento asíncrono en el backend (paso 3 del TO-BE). Frente al AS-IS, reemplaza la revisión visual aislada y los scripts dispersos en consola por una ingesta unificada y validada sin cámara en vivo.
2. **Pantalla 2 — Curvas angulares comparativas y línea de fases (`AngleChart` + `PhaseTimeline`):** Utilizada por el **Evaluador** y el **Entrenador** para inspeccionar visualmente la evolución temporal de $\theta_{\text{MediaPipe}}$ frente a $\theta_{\text{Kinovea}}$ en codo y rodilla a lo largo del lanzamiento (paso 6 del TO-BE). Frente al AS-IS, permite detectar desviaciones en la fase rápida de liberación que resultan imperceptibles a simple vista (`H2`, `H3`).
3. **Pantalla 3 — Tabla sincrónica y panel de métricas (`DatasetTable` + Métricas):** Utilizada por el **Evaluador** para auditar la alineación cuadro a cuadro (`Frame i`, $t_i$, $\Delta\theta_i$) y revisar `MAE`, `RMSE`, `ICC(2,1)` (IC 95%, $p$) con su etiqueta de **Koo & Li** (pasos 5 y 6 del TO-BE). Frente al AS-IS, sustituye las apreciaciones subjetivas por evidencia estadística reproducible generada en Python.
4. **Pantalla 4 — Historial de sesiones y reproductor sincronizado (`HistoryPanel` + `VideoPlayer`):** Utilizada por el **Entrenador** y el **Evaluador** para comparar lanzamientos previos identificados por código anónimo y reproducir el video con superposición de postura para explicar ajustes al **Deportista** (paso 6 del TO-BE). Frente al AS-IS, elimina la pérdida de trazabilidad semanal en grupos de 20–30 jugadores (`H1`).

*(Los diagramas de arquitectura en tamaño completo se encuentran en el [Anexo G](./ANEXOS/ANEXO-G-diagramas-arquitectura.md)).*

---

## B5. Decisiones Técnicas Justificadas y Factibilidad (Guía 02, sección 7)

### Cada elección tecnológica responde a criterios de ejecución offline en CPU, cero hardware invasivo y rigor estadístico

| Decisión | Opción elegida | Alternativas consideradas | Criterio decisivo | Requerimiento / Restricción |
| :--- | :--- | :--- | :--- | :--- |
| **Estimación de pose 2D** | MediaPipe Pose (BlazePose, *Top-Down*) | OpenPose (*Bottom-Up*), MoveNet, YOLO-Pose | Ejecución ligera en CPU sin GPU dedicada, enfoque *Top-Down* para un solo tirador en encuadre y topología de 33 landmarks. | `RF-03`, `RNF-01`, `RM-01` |
| **Referencia de comparación** | Kinovea v2025.2 (`.csv` `(x,y)` + vector en Python) | Ángulos textuales de Kinovea, sistema MoCap 3D | Presupuesto cero sin sensores ni marcadores físicos y equivalencia matemática exacta al calcular $\theta$ con la misma función vectorial. | `RF-04`, `RM-03`, `H2` |
| **Backend y API REST** | Python 3 + FastAPI + Uvicorn | Flask, Django, Node.js/Express | Integración directa con el ecosistema científico (`mediapipe`, `numpy`, `pandas`, `pingouin`) y contratos JSON tipados para React. | `RF-01`–`RF-08`, `RNF-03` |
| **Cálculo de `ICC(2,1)`** | `pingouin.intraclass_corr` | Implementación manual, SPSS externo | Implementa nativamente `ICC(2,1)` de efectos aleatorios, acuerdo absoluto y medición única con IC 95% y $p$-valor dentro del pipeline. | `RF-06`, `RM-04`, `H3` |
| **Frontend y graficación** | React + Recharts / Chart.js | Gráficas estáticas únicamente, Angular, Vue | Renderizado interactivo de series temporales sin duplicar lógica matemática en el navegador; experiencia previa del equipo. | `RF-08`, `H3` |
| **Persistencia de datos** | Archivos locales (`.csv`/`.json`) + `pandas` | PostgreSQL, MongoDB | Volumen acotado ($M = 10$ tiros), portabilidad directa del corpus y cero sobrecarga de motor de base de datos en laptop personal. | `RF-07`, `RNF-01`, `RNF-04` |
| **Despliegue** | CPU local / Docker Compose | Nube pública (AWS/GCP) | Operación *offline* sin GPU y resguardo local de videos de un deportista menor de edad conforme a LOPDP. | `RNF-01`, `RNF-04`, `RM-05` |

### Factibilidad técnica
La solución es técnicamente factible porque el equipo domina el stack seleccionado (`Python`, `FastAPI`, `MediaPipe`, `React`) y utiliza librerías de código abierto sin costo de licenciamiento. La infraestructura requerida se limita a una laptop personal con CPU estándar y un teléfono celular convencional para captura pasiva, ambos disponibles en el entorno del proyecto. Asimismo, el acceso a los videos del deportista Sub-18 cuenta con autorización ética mediante consentimiento informado del jugador y su representante legal en el Club Legacy.

---

## B6. Matriz de Trazabilidad y Presentación Ejecutiva (Guía 02, sección 9)

La matriz completa de los `13` requerimientos se encuentra en el [Anexo J](./ANEXOS/ANEXO-J-matriz-trazabilidad.md). Las exhibiciones de este documento aplican las reglas ejecutivas de la **sección 9.1** (títulos-conclusión, resumen en el cuerpo y detalle completo en los **Anexos F–J**).

### Los `11` requerimientos Must trazan sin huecos desde su origen hasta los objetivos específicos

| Hallazgo / RM | Requerimiento | Prioridad | Módulo | Componente / Contenedor | Entidades | Pantalla | Objetivo |
| :---: | :---: | :---: | :---: | :--- | :--- | :--- | :---: |
| H1, RM-02 | **RF-01** | **Must** | M1 | `api/app.py` (FastAPI) | `SESION_LANZAMIENTO` | 1. Carga (`UploadPanel`) | OE2 |
| RM-02, RM-03 | **RF-02** | **Must** | M1 | `core/analisis_tiro.py` | `SESION_LANZAMIENTO`, `REGISTRO_FOTOGRAMA` | 3. Tabla (`DatasetTable`) | OE1, OE2 |
| H2, RM-01 | **RF-03** | **Must** | M2 | `core/keypoints/detector.py` | `REGISTRO_FOTOGRAMA` | 2. Curvas (`AngleChart`) | OE2 |
| RM-01, RM-03 | **RF-04** | **Must** | M2 | `core/analisis_tiro.py` | `REGISTRO_FOTOGRAMA` | 2. Curvas (`AngleChart`) | OE1, OE2 |
| RM-03 | **RF-05** | **Must** | M3 | `core/analisis_tiro.py` | `SESION_LANZAMIENTO`, `REGISTRO_FOTOGRAMA` | 3. Tabla (`DatasetTable`) | OE3 |
| RM-04 | **RF-06** | **Must** | M3 | `core/analisis_tiro.py` (`pingouin`) | `RESULTADO_CONCORDANCIA`, `RESUMEN_CORPUS` | 3. Métricas (`AnalysisDetail`) | OE3 |
| H3, RM-04 | **RF-08** | **Must** | M4 | `api/app.py` + SPA React | `REGISTRO_FOTOGRAMA`, `RESULTADO_CONCORDANCIA` | 2 y 3. Curvas y tabla | OE2, OE3 |
| RM-02 | **RNF-01** | **Must** | M5 | Contenedores CPU (`docker-compose`) | `SESION_LANZAMIENTO` | 1. Carga sin webcam | OE2 |
| RM-03 | **RNF-02** | **Must** | M3 | `core/analisis_tiro.py` (`desfase=0`) | `REGISTRO_FOTOGRAMA` | 3. Tabla (`DatasetTable`) | OE3 |
| RM-03, RM-04 | **RNF-03** | **Must** | M3 | `core/analisis_tiro.py` | `RESULTADO_CONCORDANCIA` | 3. Métricas (`AnalysisDetail`) | OE3 |
| RM-05 | **RNF-04** | **Must** | M5 | `api/app.py` + `data/` | `SUJETO`, `SESION_LANZAMIENTO` | 4. Historial (`HistoryPanel`) | OE2 |

---

## Lista de Verificación «Antes de Entregar» (Guía 02, sección 10.3)

- [x] Todo requerimiento `Must` tiene módulo, componente, entidades y pantalla asignada ([Anexo J](./ANEXOS/ANEXO-J-matriz-trazabilidad.md)).
- [x] Todo módulo (`M1–M5`) y toda entidad (`SUJETO` a `RESUMEN_CORPUS`) se usan en al menos un requerimiento.
- [x] Los `4` RNF son medibles y respetan la prohibición de métricas de latencia/FPS computacional.
- [x] Cada diagrama (Contexto, Contenedores, Flujo de datos, Modelo ER) cuenta con narrativa.
- [x] Cada tecnología tiene alternativas y criterio decisivo en la tabla de decisiones, más factibilidad en 3 líneas.
- [x] Las exhibiciones del cuerpo utilizan títulos-conclusión.
- [x] Los anexos **F a J** están completos y citados en el cuerpo.
