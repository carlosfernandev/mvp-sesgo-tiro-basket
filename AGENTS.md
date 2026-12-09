# AGENTS.md — Reglas Globales para el Desarrollo del Prototipo

## 1. Contexto y Propósito
Este proyecto implementa un prototipo asíncrono en Python para estimar ángulos bidimensionales (2D) de codo y rodilla en videos `.mp4` de tiro libre de baloncesto (plano sagital derecho, 1920x1080, 30 FPS) mediante MediaPipe Pose (BlazePose) y evaluar su concordancia métrica frente a coordenadas exportadas desde Kinovea v2025.2.

## 2. Stack Tecnológico Permitido
- **Lenguaje:** Backend con Python 3.x y FastAPI (ejecución local en CPU, sin requerir GPU dedicada).
- **Librerías principales:**
  - `mediapipe` (MediaPipe Pose / BlazePose, enfoque *Top-Down*).
  - `opencv-python` (lectura asíncrona de fotogramas `.mp4`).
  - `numpy` (cálculo vectorial).
  - `pandas` (estructuración tabular sincrónica y exportación `.csv`).
  - `pingouin` (función `intraclass_corr` para `ICC(2,1)`).
  - `matplotlib` / `seaborn` (curvas de trayectoria angular y gráficos de error).
  
- **Lenguaje:** Frontend con React (ejecución local en CPU, sin requerir GPU dedicada).
- **Librerías principales:***`Recharts` o `Chart.js`.

## 3. Reglas Estrictas ("Qué NO hacer")
1. **Prohibido el procesamiento en tiempo real:** No implementar captura por cámara web en vivo ni *streaming*.
2. **Prohibido medir rendimiento computacional:** No añadir temporizadores de latencia en milisegundos, tiempos de inferencia, cálculo de FPS de procesamiento ni perfilado de consumo de memoria.
3. **Prohibido el enfoque Bottom-Up o reconstrucción 3D:** Trabajar únicamente con inferencia *Top-Down* monocular 2D en plano sagital.
4. **No usar ángulos textuales directos de Kinovea:** Calcular los ángulos de Kinovea en Python a partir de las coordenadas `(x, y)` exportadas en `.csv`, aplicando exactamente la misma función vectorial que en MediaPipe.
5. **No comparar tablas sin alinear fotogramas:** Ningún cálculo de `MAE`, `RMSE` o `ICC(2,1)` debe ejecutarse si las series de MediaPipe y Kinovea no comparten el mismo rango exacto de índices `Frame (i)`.
6. **Cero lógica de cálculo angular o estadístico en el frontend**: React actúa exclusivamente como capa de presentación del JSON devuelto por Python

## 4. Contratos Matemáticos Obligatorios
- **Tríadas articulares (jugador diestro):**
  - Codo: Hombro ($P_1$), Codo ($P_2$ vértice), Muñeca ($P_3$).
  - Rodilla: Cadera ($P_1$), Rodilla ($P_2$ vértice), Tobillo ($P_3$).
- **Fórmula angular (producto escalar):**
  $$\vec{v}_1 = P_1 - P_2, \quad \vec{v}_2 = P_3 - P_2$$
  $$\theta = \arccos\left(\text{clip}\left(\frac{\vec{v}_1 \cdot \vec{v}_2}{\|\vec{v}_1\| \cdot \|\vec{v}_2\|}, -1.0, 1.0\right)\right) \cdot \frac{180}{\pi}$$
- **Estampa temporal:** $t_i = i / 30$.
- **Diferencia puntual:** $\Delta\theta_i = \theta_{\text{MediaPipe}, i} - \theta_{\text{Kinovea}, i}$.
- **Concordancia estadística:** `pingouin.intraclass_corr` configurado para `ICC(2,1)` (efectos aleatorios de dos vías, acuerdo absoluto, medición única, IC 95%, $p < 0.05$).

## 5. Flujo de Trabajo y Verificación
- Implementar y probar un módulo a la vez siguiendo `04_plan_tareas.md`.
- Toda función matemática y de alineación debe superar pruebas unitarias con datos sintéticos antes de procesar el corpus real de 10 videos.
