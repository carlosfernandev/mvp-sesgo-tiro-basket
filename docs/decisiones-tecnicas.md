## 1. Arquitectura de Datos y Contrato API (Backend <-> Frontend)

Antes de crear issues de endpoints o componentes visuales, define estas reglas de intercambio de información:
• Migración a FastAPI + BackgroundTasks: Descartar Celery/Redis. Al subir un video (POST /videos), FastAPI guarda el archivo, registra el estado PENDING y lanza BlazePose en un hilo secundario.
• Mecanismo de consulta (Polling vs. SSE): Para videos de pocos segundos, definir polling ligero cada 2 segundos (GET /jobs/{id}/status) hasta recibir COMPLETED.
• Payload único de resultados: Como el video dura menos de 1 minuto (máximo ~1,800 frames), el endpoint GET /analysis/{id} devolverá un solo JSON completo con metadatos del video (FPS exactos, total de frames) y el arreglo de frames procesados.
• Estructura del JSON por frame: Acordar de antemano las propiedades exactas para no modificar la tabla ni los gráficos después:
	• frame_index, timestamp, landmarks (coordenadas X, Y, Z y visibilidad de las articulaciones seleccionadas), calculated_angles y status_badge (ej. OPTIMAL, LOW_CONFIDENCE, ANOMALY).

## 2. Decisiones del Pipeline de Visión por Computadora (Python / BlazePose)

• Estrategia de renderizado del esqueleto: Decidir si Python generará un nuevo video con las líneas dibujadas (burn-in) o si React dibujará las trayectorias en un <canvas> superpuesto al video original. (Recomendación: <canvas> en React; ahorra almacenamiento, evita recodificar video en el servidor y permite encender/apagar articulaciones en vivo).
• Normalización de FPS: Definir si BlazePose procesará todos los frames nativos del video (ej. 60 FPS) o si se hará downsampling fijo a 30 FPS para estandarizar las gráficas y reducir el tiempo de espera.
• Reglas de negocio para los Badges: Establecer los umbrales numéricos exactos en Python que asignan cada etiqueta a la celda de la tabla (ej. visibility < 0.65 = Badge amarillo de Oclusión).

## 3. Arquitectura de UI y Estado en React (Tailwind CSS)

• Estrategia de migración de CSS a Tailwind: Decidir si se hará una migración progresiva (conviviendo CSS puro y Tailwind mediante prefijos o archivos separados) o un reemplazo por pantalla (empezando por el layout principal h-screen).
• Librería de componentes y gráficos: Elegir oficialmente el stack sobre Tailwind antes de crear tareas de UI (ej. Shadcn UI para tablas, badges y modales + Recharts o Chart.js para las curvas de trayectoria).
• Estado global de sincronización (activeFrame): Definir qué herramienta manejará el estado compartido entre el reproductor <video>, el gráfico y la tabla (Context API o Zustand) para que al hacer clic en una fila de la tabla, el video salte al segundo exacto (frame / fps).
• Virtualización de la tabla: Decidir si la tabla de frames usará renderizado estándar (suficiente para < 1,000 filas con filtros) o virtualización con TanStack Table para garantizar fluidez sin lag.

## 4. Almacenamiento y Persistencia del Historial

• Base de datos para el historial: Elegir dónde se guardarán los metadatos de análisis previos y los resultados JSON (ej. SQLite o PostgreSQL con columna JSONB para guardar los frames sin crear millones de filas relacionales).
• Gestión de archivos de video: Definir la carpeta local (o bucket) donde residirán los videos subidos y si existirá una política de limpieza automática tras cierto tiempo.

Checklist rápido para pasar a redactar Issues

Una vez tomadas estas decisiones, tus issues se dividirán naturalmente en 4 épicas limpias:
1. Épica Backend: Setup de FastAPI, esquema de BD, endpoint de subida + BackgroundTasks con BlazePose.
2. Épica Setup Frontend: Configuración de Tailwind CSS, tema oscuro y componentes base (Badges, Table, Dropzone).
3. Épica Workspace & Sincronización: Reproductor de video + <canvas> overlay sincronizado con gráficos y tabla de frames.
4. Épica Historial & Cola: Barra lateral de tareas, polling de estados y carga de análisis previos.
