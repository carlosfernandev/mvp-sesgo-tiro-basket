# Índice: Guía 02 (U2_03) — Diseño técnico detallado de la solución

Navegación rápida de la **Guía U2_03** (*Diseño técnico detallado de la solución*), referencia principal para la **Parte B** (y consolidación de la **Parte A**) de la Tarea U2_03.

- **Índice superior:** [docs/Tarea-U2-03-Diseño-Tecnico-con-Auditoria-Trazabilidad/INDEX.md](../INDEX.md)
- **Documentos relacionados:** [Instrucciones Tarea U2_03](../INSTRUCCIONES/INDEX.md) | [Guía 01 — Elicitación](../Guia-01-Elicitacion/INDEX.md)

## Archivos del directorio

| Archivo | Secciones | Entregable en Tarea U2_03 | Contenido principal |
| :--- | :---: | :--- | :--- |
| [01-proposito-ruta.md](./01-proposito-ruta.md) | 1–2 | General | Propósito, entradas desde U2_02, qué va en cuerpo vs. anexos (6–10 págs. + Anexos F–J) y ruta de 7 pasos. |
| [02-requerimientos-a-modulos.md](./02-requerimientos-a-modulos.md) | 3 | **Parte A** y **B1** | Formato de requerimientos (`El sistema debe...`), RNF medibles, MoSCoW, Dado/Cuando/Entonces y agrupación en módulos (incluye módulo transversal de seguridad). |
| [03-arquitectura.md](./03-arquitectura.md) | 4 | **B2** | Modelo C4 (Niveles 1 Contexto, 2 Contenedores y 3 Componentes) con narrativa obligatoria, estilo arquitectónico, despliegue e integraciones. |
| [04-modelo-datos.md](./04-modelo-datos.md) | 5 | **B3** | Derivación desde artefactos AS-IS/TO-BE, modelo conceptual (cuerpo), modelo lógico/diccionario (Anexo H) y nota de protección de datos (LOPDP). |
| [05-prototipo.md](./05-prototipo.md) | 6 | **B4** | 3 a 5 pantallas clave asociadas a requerimientos Must y tareas TO-BE, párrafo explicativo y enlace navegable (Anexo I). |
| [06-decisiones-y-variantes.md](./06-decisiones-y-variantes.md) | 7–8 | **B5** y variantes | Tabla de decisiones técnicas (alternativas + criterio), factibilidad técnica en 3 líneas y variantes por tipo de proyecto (web/móvil, **datos/IA**, API, IoT, videojuegos). |
| [06-trazabilidad-y-estructura-doc.md](./06-trazabilidad-y-estructura-doc.md) | 9–10 | **B6** y cierre | Matriz de trazabilidad punta a punta (sin huecos en Must), presentación ejecutiva, estructura de **Anexos F–J** y checklist *Antes de entregar* (10.3). |

## Nota para este proyecto (`mvp-sesgo-tiro-basket`)

- Según [06-decisiones-y-variantes.md (sección 8)](./06-decisiones-y-variantes.md), al tratarse de un proyecto de **Datos, analítica o inteligencia artificial** (MediaPipe + Kinovea + análisis estadístico), se refuerza el flujo de datos, calidad/preparación y métricas objetivo, y el prototipo de pantallas se enfoca en el tablero/interfaz de resultados.
- Todo requerimiento **Must** debe quedar trazado sin huecos desde el hallazgo hasta el objetivo específico en [06-trazabilidad-y-estructura-doc.md](./06-trazabilidad-y-estructura-doc.md).
