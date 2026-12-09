# 02 - Elicitación de Requisitos, Actores y Criterios de Validación

## 1. Actores y Responsabilidades del Dominio

| Actor | Perfil y Criterios | Responsabilidades en el Flujo |
| :--- | :--- | :--- |
| **Deportista (Unidad Humana)** | Jugador diestro de la categoría juvenil Sub-18 del Club Legacy Basketball S.D., con mecánica de tiro consolidada, coordinación fluida y libre de lesiones músculo-esqueléticas activas en tren superior e inferior. | Realizar el calentamiento previo (30 tiros libres en series de 15), esperar la señal de inicio y ejecutar 10 tiros libres intencionados y seguros desde la fase de preparación hasta el seguimiento del balón en el aire, sin fatiga física ni lesiones. |
| **Evaluador Único / Investigador** | Operador único responsable de la captura en campo, la digitalización en Kinovea y la ejecución del prototipo en Python (no interviene un segundo evaluador). | Verificar condiciones éticas (consentimiento), estandarizar el escenario de cancha, dar la señal de grabación, transferir los videos conservando metadatos, ejecutar la prueba de fiabilidad intraevaluador en Kinovea (v2025.2) y procesar el corpus de forma asíncrona. |

---

## 2. Requisitos Funcionales (RF)

### A. Pre-validación y Adquisición de Entradas (Fases 1–3)
* **RF-01 (Validación de fiabilidad intraevaluador):** Antes de comparar métodos, el evaluador debe realizar dos mediciones manuales en Kinovea sobre un mismo video separadas por al menos 48 horas y verificar un coeficiente $ICC \ge 0.80$ para validar la consistencia de la referencia humana.
* **RF-02 (Ingesta de corpus multimedia):** El sistema debe cargar de forma asíncrona archivos de video en formato `.mp4` correspondientes a $M = 10$ ejecuciones de tiro libre registradas a 30 FPS y resolución $1920 \times 1080$.
* **RF-03 (Preservación de secuencia temporal):** El sistema debe conservar la indexación exacta de fotogramas ($i$) y su estampa temporal ($t_i = i / 30$) a partir de los metadatos originales del video transferido vía USB o Google Drive.

### B. Procesamiento Base y Salidas Esperadas (Alcance del Prototipo)
* **RF-04 (Detección de puntos clave en plano sagital):** El prototipo debe aplicar MediaPipe Pose (BlazePose, enfoque *Top-Down*) sobre cada fotograma del video para extraer las coordenadas 2D $(x, y)$ de hombro, codo, muñeca, cadera, rodilla y tobillo.
* **RF-05 (Cálculo angular vectorial):** El sistema debe calcular los ángulos internos bidimensionales de flexo-extensión de codo (hombro–codo–muñeca) y rodilla (cadera–rodilla–tobillo) tanto para MediaPipe como para las coordenadas exportadas en `.csv` desde Kinovea.
* **RF-06 (Alineación por rango de fotogramas):** El sistema debe permitir filtrar el rango de fotogramas de MediaPipe mediante identificadores temporales para igualar la longitud de filas respecto al segmento útil digitalizado en Kinovea.
* **RF-07 (Cálculo de concordancia y exportación):** El sistema debe generar un DataFrame por lanzamiento, calcular $MAE$, $RMSE$ e $ICC(2,1)$ de acuerdo absoluto y medición única, y exportar tablas resumen (media y desviación estándar de los 10 tiros) junto con gráficos comparativos.
* **RF-08 (Carga desde interfaz web):** Permitir desde React seleccionar o cargar el video `.mp4` y el `.csv` exportado de Kinovea para disparar el procesamiento asíncrono en el *backend*.

* **RF-09 (Visualización de resultados):** Mostrar en React la tabla sincrónica por lanzamiento, las métricas (`MAE`, `RMSE`, `ICC(2,1)` con su clasificación de Koo & Li), la matriz resumen global de los 10 tiros y las gráficas interactivas de $\theta_{\text{MediaPipe}}$ vs. $\theta_{\text{Kinovea}}$.

---

## 3. Requisitos No Funcionales (RNF) y Restricciones Operativas

* **RNF-01 (Modo de ejecución asíncrono):** Todo el procesamiento de video y cálculo estadístico debe ejecutarse fuera de línea (*offline*/posprocesamiento) en una laptop personal sin GPU dedicada; el celular se restringe únicamente a captura audiovisual.
* **RNF-02 (Exclusión de métricas de rendimiento computacional):** El sistema no debe implementar monitoreo de latencia en milisegundos, tiempos de inferencia, consumo de memoria ni tasa de refresco (FPS) en tiempo real.
* **RNF-03 (No invasividad):** La adquisición de datos debe realizarse sin marcadores reflectivos, sensores inerciales ni trajes de captura adheridos al cuerpo del deportista.
* **RNF-04 (Privacidad y ética audiovisual):** Los archivos `.mp4` y registros derivados deben almacenarse de forma segura, garantizando la confidencialidad y anonimización de la identidad personal del jugador conforme al consentimiento informado firmado en presencia de su figura materna.
* **RNF-05 (Reproducibilidad estadística):** El cálculo de $ICC(2,1)$ debe implementarse mediante la función `intraclass_corr` de `pingouin` (IC 95%, $p < 0.05$) bajo los umbrales de Koo & Li ($<0.50$ pobre; $0.50\text{–}0.75$ moderado; $0.75\text{–}0.90$ bueno; $>0.90$ excelente).

---

## 4. Criterios de Aceptación para Videos de Entrada (Fases 2 y 3)

Un clip `.mp4` solo es aceptado en el corpus de $M = 10$ lanzamientos si cumple **todos** los criterios siguientes:

1. **Geometría de captura:** Cámara ubicada a 2 metros de la línea lateral derecha de tiro libre (jugador diestro), en plano sagital estricto y encuadrando el cuerpo completo del tirador.
2. **Parámetros digitales intactos:** Formato `.mp4`, resolución `1920 x 1080`, tasa fija de `30 FPS` y transferencia directa por USB o Google Drive (se rechazan videos recomprimidos por mensajería instantánea).
3. **Limpieza de escena:** Iluminación suficiente, contraste adecuado, ausencia total de personas ajenas moviéndose en el fondo y sin oclusiones severas de las articulaciones objetivo.
4. **Calibración espacial visible:** La línea lateral de tiro libre debe ser claramente visible en el plano del video para permitir la calibración métrica previa en Kinovea.
5. **Integridad del gesto motor:** Ejecución completa desde la fase de preparación hasta el seguimiento del balón en el aire, tras el calentamiento reglamentario de 30 tiros previos, sin importar si el balón encesta o falla.

> **Criterio de rechazo:** Cualquier grabación en plano frontal, trasero u oblicuo, con oclusiones severas, baja iluminación, terceros en el fondo o alteración mecánica por fatiga o lesión debe ser descartada del análisis.
