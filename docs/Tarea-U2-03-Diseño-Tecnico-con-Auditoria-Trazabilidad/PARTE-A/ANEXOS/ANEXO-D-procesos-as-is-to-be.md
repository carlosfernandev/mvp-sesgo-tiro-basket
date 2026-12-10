# Anexo D: Procesos Actual (AS-IS) y Propuesto (TO-BE)

Modelado de procesos en notación **BPMN 2.0** con carriles por actor, narrativas paso a paso y párrafo de aporte, conforme a la [Guía 01 — Sección 5](../../Guia-01-Elicitacion/03-procesos.md) y alineado a [01-alcance.md](../../../CONTEXTO/01-alcance.md).

---

## D1. Proceso Actual (AS-IS): Evaluación y corrección visual en cancha

El diagrama refleja cómo opera actualmente el entrenamiento de tiro libre en el club según las entrevistas ([Anexo B](./ANEXO-B-tabulacion-entrevistas.md)) y el cuestionario ([Anexo C](./ANEXO-C-tabulacion-cuestionario.md)). Los nodos resaltados en rojo indican los puntos de dolor detectados.

```mermaid
flowchart LR
    subgraph Deportista ["Deportista (Sub-18)"]
        A1(["Inicio: Sesión de entrenamiento"]) --> A2["Ejecutar serie de tiros libres"]
        A2 --> A5["Aplicar corrección por repetición"]
        A5 --> A6{"¿Persiste error<br/>en liberación?"}
        A6 -- "Sí (fatiga / duda)" --> A2
        A6 -- "No" --> A7(["Fin de práctica"])
    end

    subgraph Entrenador ["Entrenador / Formador"]
        A2 --> B1["Observar postura a simple vista en cancha"]
        B1 --> B2{"¿Detecta error<br/>en tiempo real?"}
        B2 -- "Sí" --> B3["Dar retroalimentación verbal inmediata"]
        B2 -- "No (fase rápida / grupo 20-30)" --> B4["Continuar con el grupo sin registro"]
        B3 --> A5
    end

    subgraph Preparador ["Preparador físico / Seguimiento"]
        B4 --> C1["Recordar evolución sin ficha angular"]
        C1 --> C2["Evaluar por porcentaje de enceste o percepción"]
    end

    style B1 fill:#ffe5e5,stroke:#c53030,stroke-width:2px
    style B4 fill:#ffe5e5,stroke:#c53030,stroke-width:2px
    style C1 fill:#ffe5e5,stroke:#c53030,stroke-width:2px
```

### Narrativa del proceso AS-IS

| N.º | Actor | Actividad | Herramienta o registro | Problema detectado | Evidencia |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | Deportista | Ejecutar serie de tiros libres en práctica grupal (2 sesiones/semana). | Balón y cancha | Sin medición objetiva de ángulos de codo y rodilla. | E1, E2, [01-alcance.md](../../../CONTEXTO/01-alcance.md) |
| **2** | Entrenador | Observar postura corporal y fluidez a simple vista en tiempo real. | Observación directa | Difícil detectar desviaciones pequeñas en la liberación rápida del balón con 20–30 alumnos. | E1 (P5, P7), H1, H2 |
| **3** | Entrenador | Dar retroalimentación verbal inmediata sobre codo o mano. | Comunicación verbal | Ante fatiga o falta de referencia visual, el jugador duda si corrigió el gesto. | E2 (P3, P4), Cuestionario ítem 8 |
| **4** | Entrenador / Preparador | Dar seguimiento semanal y valorar avance entre sesiones. | Memoria / porcentaje de enceste | Pérdida de trazabilidad entre semana; no hay registro angular estructurado (`0 %` semanal). | E3 (P4), Cuestionario ítem 5 |
| **5** | Deportista | Repetir el lanzamiento intentando mantener la postura indicada. | Repetición empírica | Sin evidencia visual o numérica de comparación entre intentos. | E2 (P6, P7), H2 |

**Métricas del proceso actual:** `5` pasos operativos; `0` mediciones angulares objetivas registradas; `0 %` de uso semanal de registros estructurados de postura en la muestra encuestada; uso de video limitado a *"casi nunca (mensual)"* (`100 %` en ítem 4).

---

## D2. Proceso Sugerido (TO-BE): Análisis cinemático 2D asíncrono y tablero comparativo

El proceso propuesto incorpora la captura pasiva con teléfono celular (sin marcadores) y el procesamiento asíncrono en Python (MediaPipe + Kinovea) con visualización en React. Los nodos resaltados en azul corresponden a actividades nuevas o automatizadas.

```mermaid
flowchart LR
    subgraph Deportista ["Deportista (Sub-18)"]
        T1(["Inicio: Tiro libre en plano sagital"]) --> T2["Ejecutar 10 tiros libres sin sensores"]
        T2 --> T8["Revisar curva angular y postura antes de siguiente práctica"]
        T8 --> T9(["Fin del ciclo"])
    end

    subgraph Evaluador ["Evaluador / Entrenador"]
        T2 --> E1["Grabar video .mp4 (1920x1080, 30 FPS)"]
        E1 --> E2["Digitalizar referencia manual en Kinovea (.csv)"]
        E1 --> E3["Cargar .mp4 y .csv en interfaz React"]
        E2 --> E3
        E3 --> E4["Interpretar métricas y explicar ajuste al deportista"]
        E4 --> T8
    end

    subgraph Sistema ["Sistema (Backend Python + React)"]
        E3 --> S1["Preservar frames y detectar 6 keypoints (MediaPipe Top-Down)"]
        S1 --> S2["Calcular ángulos 2D de codo y rodilla (función compartida)"]
        S2 --> S3["Alinear series por índice exacto Frame (i)"]
        S3 --> S4["Calcular MAE, RMSE e ICC(2,1) Koo & Li"]
        S4 --> S5["Renderizar tabla, curvas comparativas y video anotado"]
        S5 --> E4
    end

    style S1 fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px
    style S2 fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px
    style S3 fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px
    style S4 fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px
    style S5 fill:#e6f0ff,stroke:#2b6cb0,stroke-width:2px
```

### Narrativa del proceso TO-BE

| N.º | Actor | Actividad | Herramienta | Mejora frente al AS-IS |
| :---: | :--- | :--- | :--- | :--- |
| **1** | Deportista | Ejecutar la serie de tiros libres sin marcadores físicos ni sensores. | Cancha / balón | Mantiene naturalidad del gesto motor sin equipamiento invasivo (H2). |
| **2** | Evaluador | Grabar el tiro libre en plano sagital derecho (1920×1080, 30 FPS) y digitalizar referencia manual. | Celular (captura pasiva) + Kinovea v2025.2 | Separa la captura del análisis sin interrumpir el entrenamiento grupal (E1, H1). |
| **3** | Evaluador | Cargar el `.mp4` y el `.csv` de Kinovea desde la interfaz web local. | Frontend React (RF-01) | Centraliza las entradas en un único flujo asíncrono sin scripts dispersos (E3). |
| **4** | Sistema | Detectar coordenadas 2D con MediaPipe (*Top-Down*) y calcular ángulos de codo y rodilla con la misma función vectorial que Kinovea. | Backend Python + MediaPipe + NumPy (RF-02 a RF-04) | Elimina la subjetividad visual y garantiza equivalencia matemática entre métodos. |
| **5** | Sistema | Alinear fotogramas por índice `Frame (i)` y calcular `MAE`, `RMSE` e `ICC(2,1)` (Koo & Li). | Pandas + Pingouin (RF-05, RF-06) | Cuantifica la confiabilidad de la medición automática frente a Kinovea (E3, RM-04). |
| **6** | Sistema / Entrenador | Mostrar tabla por fotograma, curvas comparativas y métricas en React para retroalimentar al jugador. | React + Recharts/Chart.js (RF-08, RF-09) | Entrega evidencia visual y numérica clara antes de la siguiente sesión (E2, H3). |

---

## D3. Párrafo de Aporte (Sección 5.4)

El proceso propuesto reemplaza la evaluación exclusivamente visual y sin registros entre sesiones (H1) por un flujo asíncrono de análisis cinemático 2D que pasa de `0` mediciones angulares objetivas en el AS-IS a series temporales alineadas cuadro a cuadro de codo y rodilla sobre `10` lanzamientos por sesión. Al operar sobre video convencional de teléfono celular sin marcadores ni sensores adheridos al cuerpo (H2), preserva la naturalidad del gesto técnico en grupos numerosos sin interrumpir el entrenamiento en cancha. Además, la unificación del cálculo vectorial y la validación estadística mediante `MAE`, `RMSE` e `ICC(2,1)` bajo la escala de Koo & Li aportan la confiabilidad métrica requerida antes de usar las curvas comparativas como apoyo visual para el entrenador y el deportista (H3). Estas mejoras se verificarán en la fase de evaluación experimental del prototipo y responden directamente a los **Objetivos Específicos 2 y 3** del anteproyecto.
