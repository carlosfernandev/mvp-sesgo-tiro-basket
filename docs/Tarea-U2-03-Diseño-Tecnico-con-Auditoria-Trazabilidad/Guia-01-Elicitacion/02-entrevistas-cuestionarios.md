## 3. Entrevistas: de la conversación a la matriz de hallazgos

Una entrevista bien tabulada no se resume pregunta por pregunta: se codifica por temas y se cuenta cuántos actores coinciden. Ese conteo es lo que convierte opiniones en evidencia.

### 3.1 Diseño del guion

1. Definan a quién entrevistar: al menos un actor por rol del proceso (quien solicita, quien ejecuta, quien aprueba, quien usa el resultado). Mínimo recomendado: 3 a 5 entrevistas.
2. Escriban 8 a 12 preguntas abiertas en tres bloques:
* **Proceso actual:** "Descríbame paso a paso cómo hace hoy...", "¿Qué herramientas o formatos usa?"
* **Dificultades:** "¿En qué paso se retrasa o se pierde información?", "Cuénteme la última vez que algo salió mal."
* **Expectativas:** "Si pudiera cambiar una sola cosa, ¿cuál sería?", "¿Qué información le gustaría tener y hoy no tiene?"


3. Eviten preguntas cerradas ($Sí/No$) e inducidas ("¿No cree que un sistema web ayudaría?").
4. Pidan siempre datos concretos: tiempos, frecuencias, volúmenes ("¿Cuántas solicitudes recibe por semana?").

### 3.2 Ejecución

* Soliciten consentimiento para grabar e identifiquen al entrevistado por código (E1, E2...) y rol, no por nombre.
* Registren fecha, duración y medio (presencial, Teams, Meet).
* Transcriban dentro de las 48 horas siguientes.

### 3.3 Tabulación: la matriz de codificación

Lean las transcripciones y marquen fragmentos que hablen de un mismo tema. Cada tema se convierte en un código (por ejemplo: registro manual, demora en aprobación, falta de trazabilidad). Luego armen la matriz:

| Código | E1 Secretaría | E2 Técnico | E3 Jefe | E4 Usuario | Coincidencia | Cita representativa |
| --- | --- | --- | --- | --- | --- | --- |
| Registro manual en Excel/papel | X | X | X |  | 3 de 4 | "Todo lo anoto en un cuaderno y luego lo paso a Excel" (E1) |
| Demora en aprobación | X |  | X | X | 3 de 4 | "Mi solicitud pasó dos semanas sin respuesta" (E4) |
| No se sabe el estado de la solicitud |  | X |  | X | 2 de 4 | "Tengo que llamar para preguntar" (E4) |

*Ejemplo ilustrativo; cada grupo construye la suya con sus propios códigos.*

### 3.4 Qué sale de la matriz

Cada fila con coincidencia alta (la mitad o más de los entrevistados) es un hallazgo candidato. En el documento se redacta así:

> **Hallazgo H1. El registro de solicitudes es manual y duplicado.** Tres de cuatro entrevistados (secretaría, técnico y jefatura) indican que la información se anota en papel y luego se transcribe a Excel, lo que duplica el trabajo y genera pérdidas. **Aporta:** falencia en el registro; necesidad de un repositorio único. *(Ver Anexo B, matriz de codificación.)*

La matriz completa y las transcripciones van al anexo; al cuerpo solo llega el hallazgo con su conteo, su cita y su aporte.

---

## 4. Cuestionarios: medir intensidad, no solo presencia

Un cuestionario aporta cuando mide cuánto afecta un problema y a quién, no solo si existe. Por eso se diseña para cruzar variables, no para contar "sí" y "no".

### 4.1 Diseño de ítems

* Partan de las entrevistas. Cada código con coincidencia alta se vuelve uno o dos ítems que lo miden en una población más amplia. Así el cuestionario confirma o descarta lo que dijeron pocos.
* Usen escalas en lugar de sí/no: personalice o use escalas de Likert.

| En lugar de... | Usen... |
| --- | --- |
| ¿El proceso es lento? $Sí/No$ | "El tiempo de respuesta a mi solicitud es aceptable" (1 Totalmente en desacuerdo a 5 Totalmente de acuerdo) |
| ¿Usa Excel? $Sí/No$ | "¿Con qué frecuencia debe volver a registrar la misma información?" (Nunca / Mensual / Semanal / Diaria) |
| ¿Le gustaría un sistema? $Sí/No$ | "Ordene de 1 a 5 qué función le sería más útil" (ranking) |
| ¿Hay demoras? $Sí/No$ | "¿Cuántos días tardó su última solicitud?" (dato numérico) |

* Incluyan 2 o 3 preguntas de perfil (rol, área, antigüedad, frecuencia de uso): permiten segmentar después.
* Cierren con una pregunta abierta: "¿Qué cambiaría del proceso actual?". Se tabula codificándola igual que una entrevista.
* Extensión: 10 a 15 ítems, menos de 7 minutos. Validen con 2 o 3 personas antes de enviarlo.

### 4.2 Tabulación

Exporten las respuestas (Google Forms o Microsoft Forms) a una hoja de cálculo con una fila por encuestado y una columna por ítem. Sobre esa base calculen:

1. Promedio y dispersión de cada ítem Likert (no solo porcentajes).
2. Porcentaje de desacuerdo (respuestas 1 y 2): es el indicador de la falencia.
3. Cruces por perfil: el mismo ítem por rol o área. Aquí suelen aparecer los hallazgos más valiosos ("el problema es grave para usuarios externos, no para el personal").
4. Ranking de funciones: posición promedio de cada opción. Esto prioriza los requerimientos.

### 4.3 Redacción del hallazgo

> **Hallazgo H2. La demora afecta sobre todo a los usuarios externos.** El 68% de los usuarios externos está en desacuerdo con que el tiempo de respuesta sea aceptable (promedio 1,9 de 5), frente al 25% del personal interno (promedio 3,4). El tiempo reportado de la última solicitud fue de 9 días en mediana. **Aporta:** necesidad de seguimiento visible para el solicitante; idea de solución: notificaciones de estado. *(Ver Anexo C.)*

*Cifras ilustrativas.* El cuerpo nunca dice "el 70% respondió sí": dice qué significa, para quién y qué implica para la propuesta.
