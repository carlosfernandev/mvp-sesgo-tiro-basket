# 03 - Arquitectura del Pipeline, Contratos de Datos y Especificación Matemática

## 1. Flujo General de Datos (Fases 4 y 5)
El sistema opera de forma asíncrona sobre un corpus de $M = 10$ videos `.mp4` (resolución $1920 \times 1080$, $30\text{ FPS}$) y ejecuta dos ramas de extracción que convergen en un módulo de alineación y análisis estadístico:

1. **Rama A — Extracción automática (MediaPipe Pose / BlazePose en Python):**
   - Carga asíncrona del video `.mp4`.
   - Detección cuadro a cuadro (enfoque *Top-Down*) de coordenadas 2D $(x, y)$ para:
     - **Codo:** Hombro ($P_1$), Codo ($P_2$), Muñeca ($P_3$).
     - **Rodilla:** Cadera ($P_1$), Rodilla ($P_2$), Tobillo ($P_3$).
   - Cálculo angular vectorial frame a frame y exportación a `.csv` con identificador de fotograma ($i$).

2. **Rama B — Referencia manual (Kinovea v2025.2 + Python):**
   - Calibración espacial usando la línea lateral de tiro libre (medida real desde la línea de fondo hasta la línea de tiro libre).
   - Ubicación de la herramienta "Ángulo" sobre las mismas tríadas ($P_1, P_2, P_3$) y seguimiento cuadro a cuadro asistido con corrección manual ante oclusiones (ej. pantaloneta ocultando la rodilla).
   - Exportación desde Kinovea (`Archivo -> Exportar .csv`) de las coordenadas $(x, y)$ de los tres puntos por articulación.
   - Cálculo de los ángulos de referencia en Python aplicando la misma función vectorial del producto escalar.

3. **Convergencia — Sincronización y Cálculo de Métricas:**
   - Filtrado de la serie de MediaPipe al rango exacto de fotogramas útiles exportados por Kinovea.
   - Construcción de un DataFrame en `pandas` por cada lanzamiento.
   - Cálculo de `MAE`, `RMSE`, `ICC(2,1)` con `pingouin`, matriz resumen (media y desviación estándar de los 10 tiros) y generación de gráficos.
   
4. **Capa de Exposición y Visualización (API + React)**
   - Python expone los resultados vía API REST local (por ejemplo, `FastAPI`) para ser consumidos por el cliente React.

---

## 2. Contratos de Datos y Esquemas `.csv`

### A. Entrada desde Kinovea (`kinovea_raw.csv`)
* **Contenido:** Coordenadas bidimensionales $(x, y)$ por fotograma para cada uno de los tres puntos anatómicos de la articulación evaluada (punto proximal $P_1$, vértice $P_2$ y punto distal $P_3$), exportadas directamente desde Kinovea v2025.2.
* **Regla de transformación:** Los ángulos no se toman directamente como texto visual, sino que se calculan en Python a partir de estas coordenadas mediante la función vectorial compartida.

### B. Regla de Alineación Temporal (Sincronización de Filas)
* **Problema:** MediaPipe procesa automáticamente desde el primer fotograma del video, generando tablas con mayor cantidad de filas que el segmento específico digitalizado en Kinovea.
* **Contrato de filtrado:** Ambas tablas deben incluir identificadores temporales de fotograma ($i$). Si MediaPipe genera los fotogramas $1\text{–}30$ y Kinovea cubre el rango útil $20\text{–}30$, el módulo de sincronización debe filtrar MediaPipe descartando los fotogramas $1\text{–}19$ para garantizar longitud idéntica ($N$ filas) en ambos conjuntos.

### C. Tabla Sincrónica por Lanzamiento (`pandas.DataFrame`)
Se genera una estructura tabular individual para cada uno de los $10$ lanzamientos y cada articulación (codo y rodilla), con una fila por fotograma alineado:

| Columna | Tipo / Unidad | Definición |
| :--- | :--- | :--- |
| `Frame (i)` | Entero (`int`) | Índice entero del fotograma a una tasa fija de $30\text{ FPS}$. |
| `Tiempo (s)` | Flotante (`float`) | Estampa temporal continua calculada como $t_i = \frac{i}{30}$. |
| `theta_MediaPipe (°)` | Flotante (`float`) | Ángulo 2D calculado en Python desde los puntos clave de MediaPipe Pose. |
| `theta_Kinovea (°)` | Flotante (`float`) | Ángulo 2D calculado con el producto escalar desde las coordenadas de Kinovea. |
| `Diferencia (Δθ)` | Flotante (`float`) | Discrepancia residual puntual: $\Delta\theta_i = \theta_{mp,i} - \theta_{kin,i}$. |

### D. Salidas Consolidadas
* **Matriz resumen global:** Tabla con los valores de `MAE`, `RMSE` e `ICC(2,1)` por lanzamiento, más su media y desviación estándar sobre los $10$ tiros.
* **Gráficos comparativos:** Curvas de trayectoria angular ($\theta_{MediaPipe}$ vs. $\theta_{Kinovea}$ en el tiempo) y diagramación de errores angulares por video.

### E. Contrato JSON para el Frontend (API -> React)
- `metadata`: identificador del lanzamiento, articulación (`codo` / `rodilla`) y total de fotogramas alineados (N).

- `series`: arreglo de objetos con `frame`, `tiempo`, `theta_mediapipe`, `theta_kinovea` y `delta_theta`.

- `metricas`: `mae`, `rmse`, `icc`, `ic_95`, `p_valor` y `clasificacion_koo_li`.

- `resumen_global`: media y desviación estándar sobre los 10 lanzamientos.

---

## 3. Especificación Matemática de las Funciones en Python

### A. Definición de Vértices y Vectores
Para cada articulación, dados el punto proximal $P_1(x_1, y_1)$, el vértice $P_2(x_2, y_2)$ y el punto distal $P_3(x_3, y_3)$:

$$\vec{v}_1 = P_1 - P_2, \qquad \vec{v}_2 = P_3 - P_2$$

### B. Cálculo del Ángulo Articular ($\theta$)
Aplicado de forma idéntica a las coordenadas de MediaPipe y Kinovea mediante el producto escalar:

$$\theta = \arccos\left(\frac{\vec{v}_1 \cdot \vec{v}_2}{\|\vec{v}_1\| \cdot \|\vec{v}_2\|}\right) \cdot \left(\frac{180^\circ}{\pi}\right)$$

*(Nota de implementación: proteger el cociente en el rango $[-1.0, 1.0]$ antes de aplicar $\arccos$ para evitar errores numéricos por punto flotante y validar normas distintas de cero).*

### C. Error Medio Absoluto (`MAE`)
Cuantifica la exactitud promedio global en grados sin considerar la dirección del sesgo a lo largo de $N$ fotogramas:

$$MAE = \frac{1}{N} \sum_{i=1}^{N} \left|\theta_{i,\text{MediaPipe}} - \theta_{i,\text{Kinovea}}\right|$$

### D. Raíz del Error Cuadrático Medio (`RMSE`)
Penaliza cuadráticamente las desviaciones atípicas producidas por pérdidas momentáneas o ruido durante fases rápidas:

$$RMSE = \sqrt{\frac{1}{N} \sum_{i=1}^{N} \left(\theta_{\text{MediaPipe},i} - \theta_{\text{Kinovea},i}\right)^2}$$

### E. Coeficiente de Correlación Intraclase `ICC(2,1)`
Evalúa el acuerdo absoluto y la intercambiabilidad entre ambos métodos:

$$ICC(2,1) = \frac{MS_B - MS_E}{MS_B + (k - 1)MS_E + \frac{k}{n}(MS_R - MS_E)}$$

* **Implementación obligatoria:** Función `intraclass_corr` de la librería `pingouin` en Python.
* **Parámetros metodológicos:**
  * Modelo: Efectos aleatorios de dos vías — `ICC(2,1)`.
  * Tipo de evaluación: Acuerdo absoluto (*Absolute Agreement*).
  * Unidad de observación: Medición única (*Single Measurement*).
  * Reporte: Estimador puntual, intervalo de confianza del $95\%$ y $p$-valor ($p < 0.05$).
* **Escala de interpretación (Koo & Li):**
  * $< 0.50$: Pobre
  * $0.50 - 0.75$: Moderado
  * $0.75 - 0.90$: Bueno
  * $> 0.90$: Excelente
* **Regla de interpretación conjunta:** Dado que `ICC(2,1)` es sensible a la autocorrelación de fotogramas consecutivos y a la varianza del rango de movimiento, debe interpretarse siempre en conjunto con `MAE` y `RMSE`.

---

## 4. Stack Tecnológico y Restricciones de Implementación
* **Bloque:** Backend.
* **Lenguaje:** Python + servidor ligero con `fastapi` + `uvicorn`.
* **Librerías especificadas en la metodología:** `mediapipe` (MediaPipe Pose / BlazePose), `pandas` (estructuración tabular sincrónica) y `pingouin` (`intraclass_corr`). *(Para la lectura de `.mp4` y graficación se emplearán utilidades estándar compatibles en Python, manteniendo el enfoque asíncrono).* 
* **Hardware objetivo:** Laptop personal sin tarjeta gráfica dedicada (GPU).
* **Prohibición expresa en código:** No incluir temporizadores de latencia, cálculo de FPS de inferencia, perfiles de memoria ni captura en vivo.

* **Bloque:** Frontend.
* **Lenguaje:** React.
* **Librerías especificadas en la metodología:** graficación con `Recharts` o `Chart.js`.
> **Restricciones:** **toda lógica matemática y estadística reside exclusivamente en Python**; React solo renderiza el JSON.

---

## 5. Decisiones Arquitectónicas (ADRs) y Reglas Operativas

Las decisiones estructurales del sistema se documentan individualmente en [docs/ADR/README.md](../ADR/README.md):

| ID | Decisión | Alcance | Enlace |
| :--- | :--- | :--- | :--- |
| `ADR-001` | Migración a FastAPI + `BackgroundTasks` + polling (2 s) | `Núcleo obligatorio` | [ADR-001](../ADR/ADR-001-backend-fastapi-background-tasks.md) |
| `ADR-002` | Renderizado del esqueleto en `<canvas>` overlay en React | `Núcleo obligatorio` | [ADR-002](../ADR/ADR-002-renderizado-esqueleto-canvas-react.md) |
| `ADR-003` | Persistencia híbrida (SQLite JSON + carpeta local de videos) | `Núcleo obligatorio` | [ADR-003](../ADR/ADR-003-persistencia-historial-y-videos.md) |
| `ADR-004` | Stack de UI (Tailwind + Recharts + Shadcn UI + Zustand) | `Ampliación voluntaria` | [ADR-004](../ADR/ADR-004-stack-ui-tailwind-y-estado-sincronizado.md) |

### Contratos tácticos y soporte de artefactos Kinovea
- **Compatibilidad de entrada Kinovea (alcance exclusivo Kinovea):** el backend acepta de forma flexible `.json` (exportación nativa), `.csv` (exportación tabular) y `.kva` (proyecto XML) de Kinovea. El cálculo angular/estadístico funciona con `.json` o `.csv`, mientras que `.kva` certifica el rango exacto de frames y aporta la calibración/píxeles de pantalla para proyectar tríadas calibradas (`cm`) sobre el `<canvas>`.
- **Contrato por fotograma (`GET /analysis/{id}`):** acordar propiedades exactas (`frame_index`, `timestamp`, `landmarks` con `x, y, z, visibility`, `kinovea_points` opcional normalizado `[0, 1]`, `calculated_angles`, `status_badge`).
- **Normalización de FPS:** confirmar si BlazePose procesa FPS nativos o aplica *downsampling* fijo a `30 FPS`.
- **Umbrales de `status_badge`:** fijar los valores numéricos exactos en Python (ej. `visibility < 0.65` → `LOW_CONFIDENCE` / badge amarillo de oclusión).
