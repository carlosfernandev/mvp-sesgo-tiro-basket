# Anexo E: Matriz de Triangulación de Hallazgos

Consolidación de la evidencia de campo proveniente de las entrevistas ([Anexo B](./ANEXO-B-tabulacion-entrevistas.md)), el cuestionario digital ([Anexo C](./ANEXO-C-tabulacion-cuestionario.md)) y el modelado de procesos ([Anexo D](./ANEXO-D-procesos-as-is-to-be.md)), conforme a la [Guía 01 — Sección 6](../../Guia-01-Elicitacion/04-triangulacion.md).

---

## E1. Matriz de Triangulación (Sección 6.1)

| Hallazgo | Entrevistas (Anexo B) | Cuestionario (Anexo C, $n=3$) | Proceso AS-IS (Anexo D) | Fuerza | Tipo de aporte |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **H1.** Evaluación visual en cancha sin trazabilidad cuantitativa entre sesiones | `3 de 3` (`E1`, `E2`, `E3`) reportan corrección basada en observación directa y pérdida de trazabilidad semanal; `2 de 3` (`E1`, `E3`) señalan falta de tiempo en grupos numerosos. | `100 %` usa video *"casi nunca (mensual)"* (ítem 4); `0 %` lleva registro postural semanal (ítem 5). | Pasos `2` y `4` (observación a simple vista y memoria sin ficha angular; `0` mediciones registradas). | **Alta** (3 fuentes) | **Falencia** |
| **H2.** Dificultad para percibir postura articular en fases rápidas y necesidad de medición sin sensores | `3 de 3` reportan dificultad en la fase de liberación/codo y valoran revisar grabaciones; `E3` enfatiza captura sin sensores adheridos al cuerpo. | Ítem 10 promedio `4,00` (`66,7 %` de acuerdo en objetividad angular sin hardware); ítem 12 prioriza *"posición de los codos"* y *"brazo estirado"*; ítem 8 alcanza `5,00` en jugador con menor experiencia. | Pasos `2`, `3` y `5` (errores no detectados en tiempo real y dudas al aplicar feedback verbal). | **Alta** (3 fuentes) | **Necesidad** |
| **H3.** Necesidad de tablero visual claro con curvas angulares y métricas de confiabilidad | `E2` pide revisar movimientos de codo y rodilla por tiro; `E3` exige confiabilidad métrica integrada sin exportar manualmente a herramientas externas. | Ranking ítem 11: 1.º tabla por fotograma (`1,67`), 2.º gráfica temporal (`2,00`), 3.º métricas de consistencia/error (`2,67`; `2,00` en jugadores con 4–7 años). | Paso `5` del AS-IS (ausencia de evidencia visual/numérica comparativa; atendido en TO-BE pasos `5` y `6`). | **Media** (3 fuentes, piloto $n=3$) | **Idea de solución** |

> **Nota metodológica (C2.1):** Todos los hallazgos cuentan con respaldo en las `3` fuentes previstas (entrevistas, cuestionario y AS-IS). Se deja constancia de que el cuestionario tiene muestra piloto $n=3$ (rol deportista), por lo que las restricciones estadísticas del estudio (`MAE`, `RMSE`, `ICC(2,1)` con Koo & Li) se trazan adicionalmente a restricciones metodológicas declaradas (`RM-01` a `RM-05`) en [PARTE-A-requerimientos-consolidados.md](../PARTE-A-requerimientos-consolidados.md).

---

## E2. Tabla Resumen de Hallazgos y Salto a Requerimientos (Secciones 6.3 y 7.1)

| Código | Hallazgo | Evidencia resumida | Tipo | Requerimientos preliminares asociados |
| :---: | :--- | :--- | :---: | :--- |
| **H1** | Evaluación visual sin trazabilidad cuantitativa entre sesiones | Entrevistas `3/3`; Cuestionario `0 %` registro semanal; AS-IS pasos 2 y 4 | Falencia | **RF-01**, **RF-07**, **RNF-01** |
| **H2** | Dificultad en postura articular rápida y necesidad de captura sin marcadores | Entrevistas `3/3`; Cuestionario ítem 10 (`4,00`); AS-IS pasos 2, 3 y 5 | Necesidad | **RF-02**, **RF-03**, **RF-04**, **RNF-04** |
| **H3** | Demanda de visualización clara de ángulos y confiabilidad métrica | Entrevistas `E2, E3`; Ranking tabla (`1,67`) y gráfica (`2,00`); TO-BE paso 6 | Idea de solución | **RF-08**, **RF-09**, **RNF-05** |
