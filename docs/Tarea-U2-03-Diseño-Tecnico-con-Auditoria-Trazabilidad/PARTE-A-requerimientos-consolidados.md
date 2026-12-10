# Parte A: Consolidación de Requerimientos (Anexo F y Resumen)

Consolidación del catálogo definitivo de requerimientos para el proyecto **Evaluación de concordancia angular 2D entre MediaPipe y Kinovea en tiro libre de baloncesto**, siguiendo la [Tarea U2_03 (Parte A)](./Tarea-U2-03-Diseño-Tecnico-con-Auditoria-Trazabilidad/INSTRUCCIONES/01-instrucciones-requerimientos-diseño.md) y la [Guía 02 (sección 3.1)](./Tarea-U2-03-Diseño-Tecnico-con-Auditoria-Trazabilidad/Guia-02-diseño-tecnico/02-requerimientos-a-modulos.md).

---

## 1. Separación de Orígenes (Trazabilidad C2.1 y C2.4)

De acuerdo con el criterio **C2.4** del acta de auditoría (*"cada requerimiento nace de un hallazgo o de una restricción declarada"*), los requerimientos se trazan a dos fuentes complementarias:

### 1.1 Hallazgos de campo (a confirmar con [Anexo A](./ANEXO-A-instrumentos-elicitacion.md))
*Nota: Los valores cuantitativos entre corchetes `[...]` se completan al tabular las entrevistas (Anexo B) y el cuestionario (Anexo C).*

| Código | Hallazgo (enunciado base) | Fuentes previstas | Fuerza esperada | Tipo de aporte |
| :--- | :--- | :--- | :---: | :--- |
| **H1** | La evaluación de la mecánica de tiro libre en cancha se realiza únicamente por observación visual y verbal, sin mediciones objetivas de ángulos articulares entre sesiones. | Entrevistas (Entrenadores/Preparador) + Cuestionario (ítems 5, 6, 7) | **Alta** | Falencia |
| **H2** | El seguimiento de la postura de tiro no puede depender de marcadores físicos o sensores adheridos al cuerpo porque alteran la naturalidad del gesto y son inviables operativamente en grupos de 20–30 deportistas. | Entrevistas (Entrenadores/Deportistas) + Cuestionario (ítem 9) | **Alta** | Necesidad / Restricción |
| **H3** | El cuerpo técnico requiere visualizar de forma clara la evolución temporal de codo y rodilla y las métricas de concordancia sin interpretar archivos crudos de coordenadas. | Entrevistas (Entrenadores/Preparador) + Cuestionario (ranking ítem 11) | **Media** | Idea de solución |

### 1.2 Restricciones metodológicas y técnicas declaradas (protocolo de investigación)
Derivadas de [01-alcance.md](./CONTEXTO/01-alcance.md), [02-requisitos.md](./CONTEXTO/02-requisitos.md) y el objetivo específico 3:

| Código | Restricción / Precondición metodológica | Origen |
| :--- | :--- | :--- |
| **RM-01** | Análisis estrictamente 2D en plano sagital derecho (hombro–codo–muñeca y cadera–rodilla–tobillo) con MediaPipe Pose (*Top-Down*), sin reconstrucción 3D, sin *Bottom-Up* y sin evaluar efectividad de enceste. | Protocolo de estudio / OE1 |
| **RM-02** | Procesamiento asíncrono (*offline* / posprocesamiento) sobre videos `.mp4` (1920×1080, 30 FPS) en CPU sin GPU dedicada; prohibida la captura en tiempo real y las métricas de latencia o FPS computacional. | Restricción operativa / OE2 |
| **RM-03** | Referencia manual calculada en Python mediante la misma función vectorial sobre coordenadas `(x, y)` exportadas desde Kinovea v2025.2 (no usar ángulos textuales de Kinovea) y alineación exacta por índice `Frame (i)`. | Integridad matemática / OE1–OE3 |
| **RM-04** | Evaluación de concordancia mediante `MAE`, `RMSE` e `ICC(2,1)` (acuerdo absoluto, medición única, IC 95%, $p < 0.05$) con `pingouin.intraclass_corr` bajo la escala de Koo & Li (2016). | Diseño estadístico / OE3 |
| **RM-05** | Protección de datos personales del deportista menor de edad (Sub-18) conforme al consentimiento informado y anonimización de archivos. | Ética / LOPDP |

> **Precondición metodológica humana (fuera del alcance de software):** Antes de comparar métodos, el evaluador único realiza dos digitalizaciones manuales en Kinovea sobre un mismo video separadas por al menos 48 horas y verifica $ICC \ge 0.80$ para validar la fiabilidad intraevaluador de la referencia humana.

---

## 2. Catálogo Consolidado de Requerimientos (Anexo F)

### 2.1 Requerimientos Funcionales (RF)

| Código | Requerimiento | Origen | Prioridad | Criterio de aceptación (Dado / Cuando / Entonces) |
| :--- | :--- | :--- | :---: | :--- |
| **RF-01** | El sistema debe cargar de forma asíncrona archivos de video `.mp4` (1920×1080, 30 FPS) y archivos `.csv` exportados desde Kinovea desde el backend o la interfaz web local. | H1, RM-02 | **Must** | **Dado** un archivo `.mp4` válido en plano sagital y su `.csv` de Kinovea, **cuando** el evaluador los selecciona y envía para análisis, **entonces** el sistema los recibe en memoria/almacenamiento sin activar cámara web ni streaming y habilita el procesamiento asíncrono. |
| **RF-02** | El sistema debe preservar la indexación exacta de fotogramas (`Frame i`) y calcular la estampa temporal $t_i = i / 30$ para cada fotograma del video procesado. | RM-02, RM-03 | **Must** | **Dado** un video `.mp4` de $N$ fotogramas a 30 FPS, **cuando** el sistema extrae la secuencia temporal, **entonces** cada fila generada conserva su índice entero $i \in [0, N-1]$ y su tiempo $t_i = i / 30$ sin saltos ni reordenamientos. |
| **RF-03** | El sistema debe detectar las coordenadas 2D $(x, y)$ de hombro, codo, muñeca, cadera, rodilla y tobillo en cada fotograma utilizando MediaPipe Pose (BlazePose, enfoque *Top-Down*) sin marcadores físicos. | H2, RM-01 | **Must** | **Dado** un video `.mp4` en plano sagital derecho sin oclusiones severas, **cuando** se ejecuta la inferencia de pose, **entonces** el sistema registra las coordenadas 2D $(x, y)$ de los 6 puntos anatómicos por cada fotograma detectado. |
| **RF-04** | El sistema debe calcular los ángulos internos 2D de flexo-extensión de codo y rodilla mediante la misma función vectorial de producto escalar tanto para MediaPipe como para las coordenadas `(x, y)` de Kinovea. | RM-01, RM-03 | **Must** | **Dado** un conjunto de coordenadas 2D $(P_1, P_2, P_3)$ provenientes de MediaPipe o de Kinovea, **cuando** se invoca el cálculo angular, **entonces** el sistema aplica $\arccos(\text{clip}(\dots, -1, 1)) \cdot 180/\pi$ con la misma función y devuelve ángulos en $[0^\circ, 180^\circ]$ ignorando cualquier columna de ángulo textual de Kinovea. |
| **RF-05** | El sistema debe alinear las series de MediaPipe y Kinovea filtrando el rango exacto de índices `Frame (i)` antes de ejecutar cualquier cálculo de error o concordancia. | RM-03 | **Must** | **Dado** un par de tablas (MediaPipe con $N$ frames y Kinovea con un subrango $[i_{\text{ini}}, i_{\text{fin}}]$), **cuando** se ejecuta la alineación, **entonces** ambas series quedan con idéntica longitud e idénticos índices `Frame (i)`, rechazando la comparación si existe desajuste de rango. |
| **RF-06** | El sistema debe calcular las métricas `MAE`, `RMSE`, $\Delta\theta_i$ e `ICC(2,1)` (acuerdo absoluto, medición única, IC 95%, $p < 0.05$) con su clasificación de Koo & Li por lanzamiento y consolidar la matriz resumen del corpus ($M = 10$ tiros). | RM-04 | **Must** | **Dado** un par de series alineadas de codo y rodilla, **cuando** se ejecuta el módulo estadístico, **entonces** el sistema genera `MAE`, `RMSE`, `ICC(2,1)`, IC 95%, valor $p$ y la etiqueta de Koo & Li correspondiente, además de la media y desviación estándar agregada de los 10 lanzamientos. |
| **RF-07** | El sistema debe exportar las tablas sincrónicas por lanzamiento en formato `.csv` y las gráficas comparativas de trayectoria angular ($\theta_{\text{MediaPipe}}$ vs. $\theta_{\text{Kinovea}}$) en formato `.png`. | H1, H3, RM-04 | **Should** | **Dado** un procesamiento finalizado correctamente, **cuando** el evaluador solicita la exportación, **entonces** se generan los archivos `.csv` tabulados y las figuras `.png` con las curvas superpuestas por fotograma. |
| **RF-08** | El sistema debe mostrar en la interfaz web React las tablas sincrónicas, los indicadores (`MAE`, `RMSE`, `ICC(2,1)` con etiqueta Koo & Li), la matriz resumen global y las gráficas interactivas devueltas en JSON por Python. | H3, RM-04 | **Must** | **Dado** el JSON devuelto por el backend tras procesar un lanzamiento o el corpus, **cuando** la vista de resultados se renderiza en React, **entonces** muestra los valores numéricos, la clasificación de Koo & Li y las gráficas interactivas sin ejecutar cálculos estadísticos ni angulares en el navegador. |
| **RF-09** | El sistema debe permitir visualizar un video de retroalimentación anotado con el esqueleto 2D, los ángulos en vivo por fotograma y las fases del tiro libre para apoyar la explicación técnica al deportista. | H3 | **Could** | **Dado** un video `.mp4` procesado, **cuando** se habilita la opción de video anotado, **entonces** el sistema genera un `.mp4` con la superposición visual de los puntos anatómicos y los valores angulares sin modificar los datos métricos originales. |

### 2.2 Requerimientos No Funcionales Medibles (RNF)

| Código | Requerimiento | Origen | Prioridad | Criterio de verificación / umbral medible |
| :--- | :--- | :--- | :---: | :--- |
| **RNF-01** | El sistema debe ejecutar el procesamiento completo (inferencia MediaPipe, cálculo angular y estadística) en modo *offline* sobre CPU estándar sin requerir GPU dedicada ni conexión a cámara en vivo. | RM-02 | **Must** | **Dado** un entorno local sin GPU dedicada y sin dispositivos de captura activos, **cuando** se procesa el corpus de 10 videos `.mp4`, **entonces** el 100 % de las ejecuciones finaliza sin errores de hardware ni llamadas a APIs de streaming/webcam. |
| **RNF-02** | El sistema debe garantizar una tolerancia de cero fotogramas desalineados (`0 frames` de desfase) entre las series de MediaPipe y Kinovea antes de calcular cualquier métrica de concordancia. | RM-03 | **Must** | **Dado** cualquier par de series sometidas al módulo estadístico, **cuando** se valida la precondición de alineación, **entonces** la diferencia entre los conjuntos de índices `Frame (i)` es vacía ($\text{desfase} = 0$); ante cualquier discrepancia, el cálculo se aborta con error controlado. |
| **RNF-03** | El sistema debe garantizar reproducibilidad determinista del cálculo angular y de `ICC(2,1)` con una variación máxima de $10^{-6}$ entre ejecuciones repetidas sobre las mismas entradas `.mp4` y `.csv`. | RM-03, RM-04 | **Must** | **Dado** un mismo par de archivos de entrada ejecutado dos veces consecutivas, **cuando** se comparan los resultados de `MAE`, `RMSE` e `ICC(2,1)`, **entonces** la diferencia absoluta entre ambas corridas es $\le 10^{-6}$. |
| **RNF-04** | El sistema debe anonimizar el 100 % de los registros exportados (`.csv`, `.json`, `.png` y vistas del tablero) utilizando exclusivamente identificadores codificados de sesión/sujeto sin exponer nombres ni datos personales del menor. | RM-05 | **Must** | **Dado** el conjunto total de salidas generadas por el sistema, **cuando** se inspeccionan encabezados, rutas de salida y cuerpo JSON/CSV, **entonces** el 0 % de los archivos contiene nombres propios, cédulas o datos identificativos directos del deportista. |
| **RNF-05** | La interfaz web de resultados debe permitir que al menos el 80 % de los participantes evaluados (entrenadores/evaluadores) interprete correctamente los indicadores `MAE`, `RMSE` e `ICC(2,1)` y la curva angular sin asistencia técnica adicional. | H3 | **Should** | **Dado** el prototipo navegable presentado en la validación con usuarios (C1.6), **cuando** los participantes responden la prueba de comprensión sobre una sesión analizada, **entonces** $\ge 80\%$ identifica correctamente la concordancia y la diferencia angular mostrada. |

---

## 3. Lista de verificación de Parte A (según Tarea U2_03)

- [x] Todos los requerimientos siguen el formato `El sistema debe + verbo + objeto + condición`.
- [x] Existen al menos 4 RNF medibles (5 definidos: `RNF-01` a `RNF-05`, respetando la exclusión de latencia/FPS computacional).
- [x] Priorización **MoSCoW** aplicada; todos los hallazgos de fuerza alta (`H1`, `H2`) y restricciones críticas tienen al menos un requerimiento `Must`.
- [x] Todos los requerimientos `Must` cuentan con criterio de aceptación en formato **Dado / Cuando / Entonces**.
- [ ] **Pendiente del usuario:** reemplazar los valores entre corchetes `[...]` de `H1–H3` con los conteos y porcentajes reales una vez aplicadas las entrevistas y el cuestionario del [Anexo A](./ANEXO-A-instrumentos-elicitacion.md).
