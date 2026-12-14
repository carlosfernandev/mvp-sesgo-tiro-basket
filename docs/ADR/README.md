# Registro de Decisiones Arquitectónicas (ADR)

> **Fuentes / Referencias:** [02-requisitos.md](../CONTEXTO/02-requisitos.md), [03-arquitectura-y-contratos.md](../CONTEXTO/03-arquitectura-y-contratos.md), [decisiones-tecnicas.md](../decisiones-tecnicas.md)

Este directorio documenta las decisiones estructurales (costosas de revertir) del prototipo antes de convertirlas en *issues* de implementación.

## Convención de índice y alcance

- Cada archivo sigue la plantilla [000-template.md](./000-template.md) y clasifica el alcance como **`Núcleo obligatorio`** o **`Ampliación voluntaria`**.
- **Regla de doble índice:** todo `ADR-00X` debe figurar en este catálogo y referenciarse en el documento de arquitectura correspondiente ([03-arquitectura-y-contratos.md](../CONTEXTO/03-arquitectura-y-contratos.md) o `docs/SAD/05-decisiones-arquitectonicas-adr.md` si se crea la carpeta `SAD/`).
- Las definiciones tácticas de contratos JSON, umbrales numéricos (`visibility < 0.65`), normalización a 30 FPS y virtualización de tablas no son ADRs: pertenecen a [03-arquitectura-y-contratos.md](../CONTEXTO/03-arquitectura-y-contratos.md) y [04-plan-de-tareas.md](../CONTEXTO/04-plan-de-tareas.md).

## Catálogo de ADRs

| ID | Título | Estado | Alcance | Archivo |
| :--- | :--- | :--- | :--- | :--- |
| `ADR-001` | Migración a FastAPI con BackgroundTasks y polling | Aceptado | `Núcleo obligatorio` | [ADR-001-backend-fastapi-background-tasks.md](./ADR-001-backend-fastapi-background-tasks.md) |
| `ADR-002` | Renderizado del esqueleto mediante canvas superpuesto en React | Aceptado | `Núcleo obligatorio` | [ADR-002-renderizado-esqueleto-canvas-react.md](./ADR-002-renderizado-esqueleto-canvas-react.md) |
| `ADR-003` | Persistencia de historial de análisis y archivos de video | Aceptado | `Núcleo obligatorio` | [ADR-003-persistencia-historial-y-videos.md](./ADR-003-persistencia-historial-y-videos.md) |
| `ADR-004` | Stack de UI sobre Tailwind CSS y estado compartido `activeFrame` | Aceptado | `Ampliación voluntaria` | [ADR-004-stack-ui-tailwind-y-estado-sincronizado.md](./ADR-004-stack-ui-tailwind-y-estado-sincronizado.md) |
