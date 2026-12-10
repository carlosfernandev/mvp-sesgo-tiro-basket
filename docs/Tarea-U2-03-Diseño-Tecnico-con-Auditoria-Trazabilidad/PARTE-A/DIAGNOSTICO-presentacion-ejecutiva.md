# Diagnóstico y Presentación Ejecutiva de Resultados (Cuerpo del Anteproyecto)

Sección redactada para el cuerpo del anteproyecto conforme a la [Guía 01 — Secciones 7, 8.1 y 9](../Guia-01-Elicitacion/05-presentacion-ejecutiva.md), articulando la evidencia de los **Anexos A–E** con los requerimientos de la [Parte A](./PARTE-A-requerimientos-consolidados.md).

---

## 1. Metodología del Levantamiento de Información

El diagnóstico de campo se ejecutó el **9 de diciembre de 2026** mediante dos técnicas complementarias orientadas exclusivamente al análisis de la **mecánica del tiro libre** (fluidez y posicionamiento articular de codo y rodilla, sin evaluar efectividad de enceste). En primer lugar, se aplicaron **3 entrevistas semiestructuradas presenciales** segmentadas por rol con consentimiento informado y codificación anónima: **E1** Entrenador de baloncesto (`8 min 33 s`), **E2** Deportista (`2 min 21 s`) y **E3** Preparador físico (`6 min 12 s`) (ver guion en [Anexo A](./ANEXOS/ANEXO-A-guion-entrevista-cuestionario.md), transcripciones y matriz de codificación en [Anexo B](./ANEXOS/ANEXO-B-tabulacion-entrevistas.md)).

De forma complementaria, se aplicó un **cuestionario digital en Google Forms** (`12` ítems con escalas de frecuencia, Likert 1–5, ranking y pregunta abierta) obteniendo una muestra piloto de $n = 3$ participantes del rol Deportista / Jugador (ver base tabulada y cruces en [Anexo C](./ANEXOS/ANEXO-C-tabulacion-cuestionario.md)). Finalmente, las observaciones se contrastaron con el modelado **BPMN 2.0** del proceso actual y propuesto ([Anexo D](./ANEXOS/ANEXO-D-procesos-as-is-to-be.md)) mediante la matriz de triangulación ([Anexo E](./ANEXOS/ANEXO-E-matriz-triangulacion.md)).

---

## 2. Tabla Resumen de Hallazgos

### Exhibición 1. La evaluación visual sin trazabilidad y la falta de medición angular sin sensores concentran los hallazgos de fuerza alta

| Código | Hallazgo | Evidencia (fuente y fuerza) | Tipo | Implicación para la propuesta |
| :---: | :--- | :--- | :---: | :--- |
| **H1** | Evaluación visual en cancha sin trazabilidad cuantitativa entre sesiones | Entrevistas `3/3`; Cuestionario `0 %` registro semanal ($n=3$); AS-IS pasos 2 y 4 (**Alta**, 3 fuentes) | Falencia | Ingesta asíncrona y registro tabular exportable (`RF-01`, `RF-07`) |
| **H2** | Dificultad para percibir postura articular en fases rápidas y necesidad de captura sin marcadores | Entrevistas `3/3`; Cuestionario ítem 10 promedio `4,00` (`66,7 %` acuerdo, $n=3$); AS-IS pasos 2, 3 y 5 (**Alta**, 3 fuentes) | Necesidad | Detección MediaPipe *Top-Down* y cálculo vectorial compartido 2D (`RF-02`, `RF-03`, `RF-04`) |
| **H3** | Demanda de tablero visual claro con curvas angulares y métricas de confiabilidad | Entrevistas (`E2`, `E3`); Ranking ítem 11: tabla (`1,67`), gráfica (`2,00`); TO-BE paso 6 (**Media**, 3 fuentes, piloto $n=3$) | Idea de solución | Tablero React con curvas, tabla sincrónica y `MAE`/`RMSE`/`ICC(2,1)` (`RF-08`, `RF-09`) |

---

## 3. Desarrollo de los Hallazgos

### H1. Evaluación visual en cancha sin trazabilidad cuantitativa entre sesiones
Los tres entrevistados coinciden en que la corrección de la mecánica de tiro libre descansa en la observación directa y la repetición en cancha, lo que impide sostener un seguimiento semanal consistente, especialmente en grupos numerosos (`2 de 3`). En el cuestionario ($n = 3$), el `100 %` reporta usar video solo *"casi nunca (mensual)"* y `0 %` lleva un registro postural semanal. **Aporta:** falencia de registro objetivo entre sesiones *(ver [Anexo B](./ANEXOS/ANEXO-B-tabulacion-entrevistas.md) y [Anexo D](./ANEXOS/ANEXO-D-procesos-as-is-to-be.md))*.

> **Voz de los actores (`2 de 3` en limitación de tiempo/escala; `3 de 3` en pérdida de trazabilidad):** *"Tengo bastantes alumnos y no tengo el tiempo suficiente como para cogerme solo a uno, a dos o a tres"* (**E1**) · *"Donde se pierde mayor consistencia en la trazabilidad es el trabajo entre semana, cuando no se está llevando realmente un seguimiento"* (**E3**).

#### Exhibición 2. El proceso propuesto pasa de cero mediciones angulares semanales a series cuadro a cuadro alineadas sobre diez lanzamientos

| Indicador de proceso | AS-IS (Actual) | TO-BE (Propuesto) | Evidencia / Fuente |
| :--- | :---: | :---: | :--- |
| Mediciones angulares objetivas | `0` (solo apreciación visual) | Codo y rodilla por cada `Frame (i)` | [Anexo D](./ANEXOS/ANEXO-D-procesos-as-is-to-be.md) |
| Uso de registro estructurado semanal | `0 %` en muestra piloto ($n=3$) | `100 %` exportado en `.csv` y JSON | [Anexo C](./ANEXOS/ANEXO-C-tabulacion-cuestionario.md) |
| Invasividad en el deportista | Sin sensores en cancha | Sin marcadores físicos (video celular) | `E3`, `RM-01` |

*Lectura:* El cambio elimina la dependencia exclusiva de la memoria semanal sin interrumpir la práctica grupal; la concordancia del cálculo se verificará mediante `MAE`, `RMSE` e `ICC(2,1)`.

---

### H2. Dificultad para percibir postura articular en fases rápidas y necesidad de captura sin marcadores
Todos los entrevistados (`3 de 3`) reportan que en el instante rápido de liberación del balón resulta complejo detectar o corregir con precisión la posición de codo, mano y estabilidad corporal. En el cuestionario ($n = 3$, ítem 10), el `66,7 %` está de acuerdo (promedio `4,00`, $s = 1,00$) en que las mediciones cuantitativas de ángulos sin hardware especializado mejorarían la objetividad del seguimiento, y el jugador con menor experiencia (`1–3 años`) reportó acuerdo máximo (`5,00`) en que el feedback solo verbal genera dudas. **Aporta:** necesidad de estimación 2D sin marcadores y comparación matemática rigurosa *(ver [Anexo B](./ANEXOS/ANEXO-B-tabulacion-entrevistas.md) y [Anexo C](./ANEXOS/ANEXO-C-tabulacion-cuestionario.md))*.

---

### H3. Demanda de tablero visual claro con curvas angulares y métricas de confiabilidad
Mientras **E2** destaca la utilidad de revisar en video los movimientos de codo y rodilla para identificar qué ajustar, **E3** recalca que toda herramienta sin sensores debe demostrar **confiabilidad en sus mediciones** e integrar los resultados sin pasos manuales dispersos. En la priorización del cuestionario ($n = 3$), los participantes ordenaron los formatos de mayor a menor utilidad con una clara preferencia por datos tabulares y curvas comparativas. **Aporta:** idea de solución centrada en un tablero analítico con curvas, tabla sincrónica e indicadores `MAE`/`RMSE`/`ICC(2,1)`.

#### Exhibición 3. Las tablas cuadro a cuadro y las curvas temporales encabezan las preferencias de visualización del tablero

| Puesto | Formato de salida evaluado (Ítem 11, $n=3$, $1=$ más útil) | Posición promedio | Implicación de diseño |
| :---: | :--- | :---: | :--- |
| **1.º** | Tabla de ángulo de codo y rodilla fotograma a fotograma | **1,67** | Priorizar `DatasetTable` con `Frame (i)` y $\Delta\theta_i$ |
| **2.º** | Gráfica temporal comparando la curva angular | **2,00** | Priorizar `AngleChart` superpuesta ($\theta_{\text{MediaPipe}}$ vs. $\theta_{\text{Kinovea}}$) |
| **3.º** | Indicadores de consistencia y error entre métodos | **2,67** | Incluir tarjetas `MAE`, `RMSE`, `ICC(2,1)` Koo & Li (`2,00` en 4–7 años) |
| **4.º** | Video reproducido con superposición de esqueleto | **3,67** | Mantener `VideoPlayer` anotado como apoyo complementario (`Could`) |

*Fuente: Cuestionario digital ([Anexo C](./ANEXOS/ANEXO-C-tabulacion-cuestionario.md), $n=3$). Lectura: las dos primeras opciones definen las vistas principales del tablero React en la Parte B.*

---

## 4. Conexión con Procesos y Requerimientos

El modelado completo de los procesos **AS-IS** y **TO-BE**, junto con sus narrativas paso a paso y el párrafo de aporte cuantificado, se detalla en el [Anexo D](./ANEXOS/ANEXO-D-procesos-as-is-to-be.md). A partir de la matriz de triangulación ([Anexo E](./ANEXOS/ANEXO-E-matriz-triangulacion.md)), los hallazgos `H1–H3` y las restricciones metodológicas declaradas `RM-01–RM-05` se traducen en el catálogo consolidado de requerimientos de la [Parte A](./PARTE-A-requerimientos-consolidados.md) (**Anexo F**).

---

## 5. Lista de Verificación (Guía 01, sección 9)

- [x] Cada técnica indica a quién se aplicó, cuántos ($n$) y cuándo.
- [x] Ningún gráfico del cuerpo es un pastel de Sí/No por pregunta.
- [x] Existe la tabla resumen de hallazgos con códigos `H1, H2, H3`.
- [x] Cada hallazgo tiene respaldo en `3` fuentes ([Anexo E](./ANEXOS/ANEXO-E-matriz-triangulacion.md)).
- [x] Cada hallazgo declara si aporta falencia, necesidad o idea de solución.
- [x] AS-IS y TO-BE tienen diagrama BPMN y narrativa paso a paso ([Anexo D](./ANEXOS/ANEXO-D-procesos-as-is-to-be.md)).
- [x] El párrafo de aporte cita hallazgos y cuantifica el cambio.
- [x] Los hallazgos se traducen en requerimientos ([Parte A](./PARTE-A-requerimientos-consolidados.md)).
- [x] Todos los anexos (`A–E`) están citados en el cuerpo y los entrevistados aparecen por código (`E1–E3`).
