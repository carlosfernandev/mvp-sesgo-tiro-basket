## 5. Procesos: actual, sugerido y el aporte del cambio

Todo proceso se presenta en tres piezas obligatorias: proceso actual (AS-IS) con su narrativa, proceso sugerido (TO-BE) con su narrativa y un párrafo que justifica el aporte del nuevo frente al anterior. Un diagrama sin narrativa no se evalúa.

### 5.1 Notación y herramientas

* **Notación:** BPMN 2.0 con carriles (swimlanes), uno por actor o rol. Elementos mínimos: evento de inicio y fin, tareas, compuertas de decisión, flujos y artefactos de datos (formularios, Excel, correo).
* **Herramientas sugeridas:** Bizagi Modeler, draw.io (diagrams.net) o Camunda Modeler.
* Nombren las tareas con verbo en infinitivo + objeto: "Registrar solicitud", "Aprobar requerimiento".

### 5.2 Proceso actual (AS-IS)

Se modela como ocurre realmente, según las entrevistas, no como dice el manual. Marquen en el diagrama (con color o anotación numerada) los puntos de dolor: reprocesos, esperas, registros duplicados, decisiones sin criterio claro.

Narrativa del AS-IS (una tabla o párrafos numerados que sigan el diagrama):

| N.º | Actor | Actividad | Herramienta o registro | Problema detectado | Evidencia |
| --- | --- | --- | --- | --- | --- |
| 1 | Usuario | Entrega la solicitud en físico | Formato impreso | Debe acudir en persona | E4, H2 |
| 2 | Secretaría | Registra en cuaderno y luego en Excel | Cuaderno, Excel | Registro duplicado | H1 (3 de 4) |
| 3 | Jefe | Revisa y aprueba | Correo | Espera promedio de 5 días | E3, cuestionario ítem 6 |

Cierren con dos o tres líneas de métricas del proceso actual si las tienen: tiempo de ciclo, número de pasos, número de registros manuales.

### 5.3 Proceso sugerido (TO-BE)

Se modela con la solución propuesta incorporada. Marquen con otro color las tareas nuevas, automatizadas o eliminadas. El sistema que proponen aparece como un carril o como participante.

Narrativa del TO-BE, con la misma estructura, cambiando la última columna por "Mejora frente al AS-IS":

| N.º | Actor | Actividad | Herramienta | Mejora frente al AS-IS |
| --- | --- | --- | --- | --- |
| 1 | Usuario | Registra la solicitud en línea | Módulo web | Elimina el traslado físico |
| 2 | Sistema | Asigna código y notifica | Base de datos | Elimina el registro duplicado (H1) |
| 3 | Jefe | Aprueba desde una bandeja con alertas | Módulo de aprobación | Reduce la espera; deja trazabilidad (H2) |

### 5.4 Párrafo de aporte

Un solo párrafo, de 5 a 8 líneas, que responda: qué cambia, qué falencia resuelve (con el código del hallazgo), y en qué medida (pasos, tiempos o registros antes y después). Debe enlazarse con los objetivos específicos del anteproyecto.

> **Modelo:** El proceso propuesto reduce de 9 a 6 las actividades y elimina los dos registros manuales identificados en el proceso actual (H1). Al centralizar la solicitud en un módulo web, el usuario externo puede conocer el estado sin acudir ni llamar, atendiendo la necesidad de seguimiento expresada por el 68% de los encuestados (H2). La bandeja de aprobación con alertas busca reducir la espera de 5 a 2 días, valor que se verificará en la fase de validación. Estos cambios responden directamente al objetivo específico 2.

Si la mejora es una estimación, díganlo y señalen cómo la medirán en la validación (Unidad 2, tema 4).
