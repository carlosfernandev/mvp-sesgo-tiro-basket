# ADR-004: Stack de UI sobre Tailwind CSS y estado compartido `activeFrame`

- **Estado:** Aceptado
- **Fecha:** 2026-12-14
- **Clasificación de alcance:** `Ampliación voluntaria`
- **Fuentes / Referencias:** [02-requisitos.md](../CONTEXTO/02-requisitos.md) (`RF-09`), [decisiones-tecnicas.md](../decisiones-tecnicas.md), [frontend/package.json](../../frontend/package.json)

## Contexto

El frontend actual (`frontend/package.json`) utiliza React 18, TypeScript, Vite y Recharts, con hojas de estilo CSS propias. Para implementar el *workspace* de análisis sincronizado (reproductor `<video>`, `<canvas>` overlay, gráficas de trayectoria y tabla de fotogramas) de forma mantenible, `decisiones-tecnicas.md` plantea estandarizar el sistema de estilos, la librería de componentes/gráficos y el manejo del estado de sincronización (`activeFrame`).

## Decisión

1. **Estilos y migración:** Migrar progresivamente de CSS puro a **Tailwind CSS** (empezando por el layout principal tipo *workbench* y nuevos componentes, conviviendo temporalmente con estilos existentes).
2. **Gráficos:** Mantener **Recharts** (ya instalado en `frontend/package.json`) para las curvas de trayectoria angular y gráficos de error, evitando duplicar librerías con Chart.js.
3. **Componentes base:** Adoptar **Shadcn UI** (o primitivos equivalentes sobre Tailwind) para tablas, *badges* de estado y modales.
4. **Estado compartido (`activeFrame`):** Centralizar el fotograma activo, el estado de reproducción y los filtros de articulación con **Zustand** (o **Context API** si el estado permanece acotado a una sola vista) para sincronizar `<video>`, `<canvas>`, gráfica y tabla sin *prop drilling*.

## Alternativas evaluadas

| Alternativa | Ventajas | Desventajas | Decisión |
| :--- | :--- | :--- | :--- |
| **Tailwind (migración progresiva) + Recharts + Shadcn UI + Zustand** | Aprovecha Recharts ya instalado, acelera UI consistente en tema oscuro y evita re-renders innecesarios al actualizar `activeFrame` en tiempo real. | Añade configuración de Tailwind/Shadcn y una dependencia ligera (`zustand`). | **Elegida** |
| **Reemplazo total inmediato (Big Bang) de CSS** | Elimina CSS legado de una sola vez. | Bloquea entregas incrementales y aumenta el riesgo de regresiones visuales en vistas ya funcionales. | **Descartada** |
| **Solo CSS puro + Context API** | Cero dependencias nuevas. | Mayor costo de mantenimiento de variantes/badges y posible cascada de re-renders en Context al cambiar `activeFrame` a 30 FPS. | **Descartada** |

## Consecuencias y mitigaciones

- **(+) Positivas:** Separación clara entre estado de sincronización frame a frame y componentes visuales; menor esfuerzo para construir tablas, badges de oclusión y layout responsivo.
- **(-) Riesgos:** Convivencia temporal de CSS tradicional y utilidades de Tailwind durante la transición; sobrecarga si se virtualiza la tabla sin necesitarlo aún.
- **Mitigaciones:** Mantener las tablas estándar mientras el volumen por tiro sea `< 1,000` filas (con filtros) y evaluar TanStack Table solo si se detecta degradación en clips largos. Confirmar en el backend que **cero** lógica matemática o estadística se traslade al frontend (`AGENTS.md`).

## Criterios de verificación

- **P01:** Al hacer clic en una fila de la tabla de fotogramas o en un punto del gráfico Recharts, el reproductor `<video>` salta al instante `frame / fps` y el `<canvas>` dibuja el esqueleto correspondiente.
- **P02:** El build de producción (`npm run build` / `tsc --noEmit && vite build`) compila sin errores de tipos ni conflictos de estilos.
