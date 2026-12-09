# 01 - Alcance, Contexto y Reglas del Dominio

## 1. Propósito y Objetivos del Proyecto
**Título:** Evaluación de concordancia angular 2D entre MediaPipe y Kinovea en tiro libre de baloncesto.
**Línea de investigación:** Ciencia de datos, inteligencia artificial y sistemas inteligentes.

### Objetivo General
Desarrollar y evaluar un prototipo basado en MediaPipe para estimar los ángulos bidimensionales de codo y rodilla en videos del tiro libre de un deportista Sub-18 del Club Legacy, comparando sus mediciones angulares con una referencia manual obtenida en Kinovea.

### Objetivos Específicos
1. Definir el protocolo de captura y análisis del tiro libre, los ángulos articulares que se medirán y el procedimiento para obtener los ángulos de la referencia manual.
2. Desarrollar un prototipo que procese videos de tiro libre y calcule los ángulos articulares seleccionados.
3. Comparar las mediciones del prototipo con la referencia manual a través de una correlación intraclase y métricas de Error Absoluto Medio (MAE) y Error Cuadrático Medio (RMSE).

---

## 2. Contexto Operativo del Dominio
* **Entorno deportivo:** Club Legacy Basketball S.D. (Santo Domingo de los Tsáchilas, Ecuador), donde los entrenamientos de tiro se realizan dos veces por semana con retroalimentación exclusivamente visual y verbal del entrenador.
* **Sujeto de estudio:** Un deportista diestro de la categoría juvenil Sub-18, con mecánica de tiro consolidada y libre de lesiones músculo-esqueléticas activas en tren superior e inferior.
* **Infraestructura de operación:** El teléfono celular cumple únicamente una función pasiva de captura audiovisual en campo, mientras que el procesamiento cinemático se ejecuta de manera **asíncrona** en una laptop personal sin tarjeta gráfica dedicada (GPU).
* **Marco institucional:** El proyecto se alinea con el impulso hacia la tecnificación y gestión deportiva basada en datos en Ecuador (Ley Orgánica del Deporte, la Educación Física y la Recreación y Sistema Nacional de Información Deportiva, 2026).

---

## 3. Glosario de Términos del Dominio
* **Tiro libre en baloncesto:** Lanzamiento estático de precisión ejecutado sin interferencia defensiva a una distancia reglamentaria de 4.225 m horizontales desde la línea de tiro libre hasta el plano frontal del tablero o aro.
* **Estimación de postura sin marcadores (*Markerless*):** Técnica de visión por computador que rastrea automáticamente coordenadas espaciales $(x, y)$ de puntos anatómicos a partir de video, sin sensores ni marcadores físicos adheridos al deportista.
* **Keypoint / Landmark:** Unidad fundamental de representación anatómica en modelos de aprendizaje profundo; MediaPipe Pose (BlazePose) utiliza una topología de 33 puntos clave.
* **Enfoque Top-Down:** Paradigma de detección en dos etapas que aísla primero la región del sujeto (*bounding box*) y luego estima los puntos clave dentro de esa área, aprovechando que en el tiro libre solo hay un tirador en el encuadre.
* **Ángulos articulares objetivo:**
  * **Codo:** Hombro ($P_1$ proximal), Codo ($P_2$ vértice) y Muñeca ($P_3$ distal).
  * **Rodilla:** Cadera ($P_1$ proximal), Rodilla ($P_2$ vértice) y Tobillo ($P_3$ distal).
* **Referencia manual (Kinovea):** Goniometría digitalizada manualmente sobre el mismo video; constituye una referencia humana de comparación y **no** un *Gold Standard* optoelectrónico tridimensional.

---

## 4. Fronteras del Sistema y Reglas de Negocio ("Qué SÍ y Qué NO hacer")

### Lo que el prototipo SÍ debe hacer
1. Procesar de forma **asíncrona** (posprocesamiento) archivos de video en formato `.mp4` grabados en plano sagital derecho.
2. Extraer coordenadas 2D $(x, y)$ de las articulaciones de codo y rodilla mediante MediaPipe Pose (BlazePose).
3. Comparar las series temporales angulares contra las mediciones manuales de Kinovea mediante `MAE`, `RMSE` e `ICC(2,1)` de acuerdo absoluto.
4. Contar con una interfaz web local en **React** para cargar archivos de entrada y visualizar las tablas y curvas angulares procesadas por Python

### Restricciones Estrictas (Qué NO debe implementar el agente de desarrollo)
1. **Prohibido el procesamiento en tiempo real:** No implementar captura de cámara en vivo (*webcam/streaming*), análisis en tiempo real, ni medir consumo de memoria, latencias en milisegundos, tiempos de inferencia o tasa de refresco (FPS) computacional. La interfaz web tampoco debe aceder a la cámara web (webcam) ni mostrar indicadores de latencia o FPS en pantalla.
2. **Prohibido el hardware especializado o multi-cámara:** No incluir soporte para sensores inerciales, trajes *MoCap*, marcadores reflectivos, sistemas optoelectrónicos 3D ni sincronización multicámara.
3. **Prohibida la reconstrucción 3D o vistas múltiples:** El cálculo angular es estrictamente bidimensional (2D) en plano sagital; no procesar vistas frontales, traseras u oblicuas para el cálculo de ángulos.
4. **Prohibido evaluar la efectividad deportiva:** El sistema no debe detectar el aro, rastrear la trayectoria del balón ni registrar si el tiro encesta o falla.
5. **Prohibido usar enfoque Bottom-Up:** Descartar arquitecturas multipersona *Bottom-Up* para la inferencia de puntos clave.
6. **Criterio de rechazo de entrada:** Excluir videos con oclusiones severas del tirador, iluminación deficiente, presencia de personas ajenas moviéndose en el fondo o alteraciones mecánicas por lesión.
