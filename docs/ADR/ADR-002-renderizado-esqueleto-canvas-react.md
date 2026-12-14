# ADR-002: Renderizado del esqueleto mediante `<canvas>` superpuesto en React

- **Estado:** Aceptado
- **Fecha:** 2026-12-14
- **Clasificación de alcance:** `Núcleo obligatorio`
- **Fuentes / Referencias:** [02-requisitos.md](../CONTEXTO/02-requisitos.md) (`RF-09`, `RNF-01`, `RNF-04`), [decisiones-tecnicas.md](../decisiones-tecnicas.md)

## Contexto

El prototipo actual en `backend/src/api/app.py` recodifica un video MP4 anotado en memoria (`_render_feedback_mp4` con OpenCV + `ffmpeg` en H.264 fragmentado) cada vez que se analiza un tiro, o lo omite si se envía `?feedback=false`. Esta estrategia consume CPU y memoria en el servidor, duplica streams de video y acopla la visualización al renderizado estático (no permite encender/apagar articulaciones o cambiar estilos de forma interactiva).

## Decisión

Renderizar el esqueleto, los puntos clave y las trayectorias articulares en el cliente mediante un elemento **`<canvas>` superpuesto** al reproductor `<video>` original en React, utilizando las coordenadas 2D (`landmarks`) devueltas por el backend en el JSON de análisis.

El backend deja de recodificar videos anotados como mecanismo principal de visualización y entrega únicamente los datos numéricos (landmarks y ángulos por fotograma) junto al acceso al video fuente original.

Además, el sistema adopta **soporte flexible para artefactos de Kinovea** (`.json`, `.csv` y `.kva`, siendo Kinovea la única herramienta de referencia contemplada):
- **Capa MediaPipe:** landmarks 2D normalizados `[0, 1]` por fotograma.
- **Capa Kinovea (opcional en `<canvas>`):** coordenadas normalizadas `[0, 1]` de las tríadas digitalizadas, extraídas desde `.kva` (`<TrackPoint>` en píxeles de `ImageSize`, o calibración cuando el `.csv`/`.json` está en `cm`) o directamente desde `.json` cuando `dataUnit == "px"` (aplicando origen centrado `(width/2, height/2)` e inversión de eje Y). El `.kva` sigue siendo la fuente recomendada para certificar frames y alinear clips calibrados.

## Alternativas evaluadas

| Alternativa | Ventajas | Desventajas | Decisión |
| :--- | :--- | :--- | :--- |
| **`<canvas>` overlay en React** | Ahorra CPU y almacenamiento en servidor, evita recodificar MP4, permite encender/apagar articulaciones o ángulos en vivo y sincronizar con `activeFrame`. | Requiere alinear con precisión la relación de aspecto y el escalado de coordenadas `(x, y)` entre el `<video>` y el `<canvas>`. | **Elegida** |
| **Burn-in en servidor (OpenCV + ffmpeg)** | El navegador solo reproduce un MP4 estándar sin lógica de dibujo en cliente. | Costo alto de CPU/RAM en servidor, imposibilidad de ocultar/mostrar capas interactivamente y artefactos efímeros difíciles de persistir. | **Descartada** |
| **SVG superpuesto al `<video>`** | Declarativo en React y fácil de estilizar con CSS. | Menor fluidez durante reproducción continua frame a frame respecto a dibujo directo en `<canvas>` 2D. | **Descartada** |

## Consecuencias y mitigaciones

- **(+) Positivas:** Menor carga en el backend CPU-only (`RNF-01`), eliminación de la dependencia de recodificación H.264 para feedback visual y mayor interactividad en la UI de análisis (`RF-09`).
- **(-) Riesgos:** Desfase visual entre el esqueleto dibujado y el fotograma actual del `<video>` si el navegador aplica *letterboxing* o si los FPS del video difieren del índice de fotogramas.
- **Mitigaciones:** Normalizar coordenadas en el rango `[0, 1]` respecto al tamaño real del fotograma (`videoWidth` / `videoHeight`), usar `ResizeObserver` sobre el contenedor del `<video>` y sincronizar el redibujo mediante `requestAnimationFrame` o `timeupdate` con `frame = Math.round(currentTime * fps)`.

## Criterios de verificación

- **P01:** El `<canvas>` superpuesto mantiene alineados los puntos de hombro, codo, muñeca, cadera, rodilla y tobillo sobre el jugador al redimensionar la ventana.
- **P02:** El usuario puede activar o desactivar capas visuales (MediaPipe y, cuando exista entrada Kinovea, las tríadas de Kinovea) sin realizar nuevas peticiones al backend.
