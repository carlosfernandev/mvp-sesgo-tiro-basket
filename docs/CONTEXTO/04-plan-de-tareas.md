# 04 - Plan Modular de Tareas para Desarrollo Agéntico

## Módulo 1: Núcleo Geométrico (`geometry.py`)
- **Objetivo:** Implementar la función única de cálculo angular 2D mediante producto escalar para cualquier tríada `(P1, P2, P3)`.
- **Entradas:** Coordenadas `(x, y)` de tres puntos anatómicos.
- **Salidas:** Ángulo interno $\theta$ en grados sexagesimales (`float`), con manejo seguro de división por cero o valores fuera de `[-1, 1]`.
- **Prueba unitaria sintética:**
  - Verificar que `P1=(0, 1)`, `P2=(0, 0)`, `P3=(1, 0)` retorne exactamente `90.0°`.
  - Verificar que puntos colineales opuestos `P1=(-1, 0)`, `P2=(0, 0)`, `P3=(1, 0)` retornen `180.0°`.

## Módulo 2: Extractor MediaPipe (`mediapipe_extractor.py`)
- **Objetivo:** Procesar de forma asíncrona un archivo `.mp4` (30 FPS) con MediaPipe Pose (`BlazePose`) y extraer las coordenadas `(x, y)` de hombro, codo, muñeca, cadera, rodilla y tobillo derechos por fotograma.
- **Entradas:** Ruta del video `.mp4`.
- **Salidas:** Archivo `.csv` con `Frame (i)`, coordenadas de las seis articulaciones y los ángulos calculados con `geometry.py` (`theta_MediaPipe_codo`, `theta_MediaPipe_rodilla`).
- **Prueba unitaria sintética:**
  - Verificar que el número de filas coincida con los fotogramas leídos, que `Frame (i)` sea secuencial y que las columnas no contengan formatos corruptos ante pérdida puntual de *landmark* (registrar `NaN` explícito).

## Módulo 3: Lector y Calculador de Kinovea (`kinovea_loader.py`)
- **Objetivo:** Leer el `.csv` exportado desde Kinovea v2025.2 con las coordenadas `(x, y)` de los tres puntos por articulación y calcular `theta_Kinovea_codo` y `theta_Kinovea_rodilla` usando `geometry.py`.
- **Entradas:** Ruta al archivo `.csv` exportado por Kinovea.
- **Salidas:** DataFrame normalizado con `Frame (i)` y los ángulos de referencia calculados vectorialmente.
- **Prueba unitaria sintética:**
  - Crear un `.csv` simulado de 5 fotogramas con coordenadas conocidas (ej. triángulo rectángulo en el fotograma 20 al 24) y validar que los ángulos calculados coincidan con los valores esperados.

## Módulo 4: Alineador Temporal (`synchronizer.py`)
- **Objetivo:** Filtrar el rango de fotogramas de la tabla de MediaPipe usando los identificadores `Frame (i)` presentes en la tabla de Kinovea para garantizar igualdad exacta de filas.
- **Entradas:** DataFrame de MediaPipe y DataFrame de Kinovea.
- **Salidas:** DataFrame unificado en `pandas` con el esquema obligatorio:
  `Frame (i)`, `Tiempo (s)` (`i / 30`), `theta_MediaPipe (°)`, `theta_Kinovea (°)` y `Diferencia (Δθ)`.
- **Prueba unitaria sintética:**
  - Simular una tabla de MediaPipe con fotogramas `1..30` y una tabla de Kinovea con fotogramas `20..30`. Verificar que la salida contenga exactamente `11` filas (`20..30`), descartando los fotogramas `1..19`, y que `Tiempo (s)` en `i=30` sea `1.0`.

## Módulo 5: Métricas Estadísticas y Visualización (`metrics_and_plots.py`)
- **Objetivo:** Calcular `MAE`, `RMSE` e `ICC(2,1)` por lanzamiento y articulación, generar la matriz resumen global (media y desviación estándar de los 10 tiros) y exportar gráficos comparativos.
- **Entradas:** Lista de los 10 DataFrames sincronizados (codo y rodilla).
- **Salidas:**
  - Tabla por lanzamiento con `MAE`, `RMSE`, `ICC(2,1)`, IC 95% y `p-valor`, clasificada según Koo & Li (`<0.50` pobre, `0.50–0.75` moderado, `0.75–0.90` bueno, `>0.90` excelente).
  - Matriz resumen global (media y desviación estándar sobre `M = 10` tiros).
  - Gráficos de curvas angulares ($\theta_{\text{MediaPipe}}$ vs. $\theta_{\text{Kinovea}}$) y distribución de errores angulares por video.
- **Prueba unitaria sintética:**
  - Con dos series idénticas (`theta_MediaPipe == theta_Kinovea`), verificar `MAE == 0.0`, `RMSE == 0.0` e `ICC(2,1) == 1.0`.
  - Con un sesgo constante de `+5.0°` en todos los fotogramas, verificar `MAE == 5.0` y `RMSE == 5.0`, comprobando que `ICC(2,1)` de acuerdo absoluto penaliza el sesgo sistemático.

## Módulo 6 — API Local (api.py):
Exponer *endpoints* para recibir el `.mp4` y `.csv` (o seleccionar el lote), ejecutar los módulos 1–5 y retornar el contrato JSON. *Prueba unitaria:* validar el código de estado `200` y el esquema JSON usando datos sintéticos.

## Módulo 7 — Interfaz Web (frontend):
Crear los componentes en React para carga de archivos, selector de lanzamiento/articulación, tarjetas de métricas (`MAE`, `RMSE`, `ICC(2,1)`), tabla sincrónica y gráfico comparativo de curvas angulares. *Prueba mínima:* verificar el renderizado correcto con un JSON *mock* antes de conectar con el *backend* real.
