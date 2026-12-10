# U2_03 Guía UIC 1: diseño técnico detallado de la solución

## 1. Propósito y entregable

Esta guía convierte lo que demostraron en la guía U2_02 (Elicitación y presentación de la información) en una solución diseñada: cada decisión de diseño debe poder rastrearse hasta un requerimiento, y cada requerimiento hasta un hallazgo. En el sílabo corresponde al tema 2 de la Unidad 2: diseño técnico detallado de la solución según el tipo de proyecto. (U2_02 y U2_03 son números de guía, no de tema del sílabo.)

Punto de partida, que ya tienen:

* La tabla hallazgo $\rightarrow$ requerimiento preliminar (guía U2_02, sección 6.3).
* El proceso sugerido (TO-BE) con su narrativa (guía U2_02, sección 5.3).
* Los objetivos específicos del anteproyecto.

Se mantiene la misma regla: **el documento argumenta, los anexos prueban.**

| Dónde | Qué va | Qué NO va |
| --- | --- | --- |
| **Cuerpo del documento** | Módulos con sus requerimientos, vistas de arquitectura con narrativa, modelo de datos resumido, 3 a 5 pantallas clave, tabla de decisiones técnicas, matriz de trazabilidad | Definiciones de libro (qué es MVC, qué es una API), capturas de todas las pantallas, código |
| **Anexos** | Catálogo completo de requerimientos, diagramas en tamaño original, diccionario de datos, prototipo completo (con enlace), historias de usuario | Diagramas que no se mencionan en el cuerpo |

**Entregable:** la sección de diseño técnico del anteproyecto (6 a 10 páginas) más los anexos F a J descritos en la sección 10. Continúa la numeración de anexos de la U2_02 (A a E).

**Resultado de aprendizaje que se trabaja:** RA2, sustentar la coherencia y factibilidad de la propuesta mediante decisiones técnicas acordes con sus objetivos.

---

## 2. Ruta de trabajo

El diseño avanza en siete pasos. Los requerimientos priorizados y los módulos son la base; arquitectura, datos y prototipo se trabajan en paralelo sobre esa base.

### Cada pieza del diseño nace de un requerimiento

```mermaid
flowchart TD
    E["<b>Entrada: guía U2_02</b><br/>Hallazgos H1, H2, H3<br/>Proceso TO-BE y RF preliminar"] --> P1["<b>1. Requerimientos</b><br/>MoSCoW y no funcionales<br/>Criterios de aceptación"]
    P1 --> P2["<b>2. Módulos</b><br/>Grupos de requerimientos<br/>Ligados a etapas del TO-BE"]
    P2 --> P3["<b>3. Arquitectura</b><br/>Vistas C4 con narrativa<br/>Estilo y despliegue"]
    P2 --> P4["<b>4. Modelo de datos</b><br/>Desde artefactos del proceso<br/>Diccionario y protección"]
    P2 --> P5["<b>5. Prototipo</b><br/>3 a 5 pantallas clave<br/>Una por tarea del TO-BE"]
    P3 --> P6["<b>6. Decisiones técnicas</b><br/>Alternativas y criterio<br/>Factibilidad técnica"]
    P4 --> P6
    P5 --> P6
    P6 --> P7["<b>7. Matriz de trazabilidad</b><br/>Del hallazgo a la pantalla<br/>Sin huecos en los Must"]

    style E fill:#ffffff,stroke:#999999,stroke-dasharray: 5 5
    style P7 fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px

```

*ruta del diseño técnico 7 pasos*

La matriz de trazabilidad (paso 7) es el control de calidad de todo el diseño: si un requerimiento Must no llega hasta una pantalla o vista técnica, el diseño está incompleto.
