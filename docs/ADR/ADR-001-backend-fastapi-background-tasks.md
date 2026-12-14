# ADR-001: Migración a FastAPI con BackgroundTasks y polling ligero

- **Estado:** Aceptado
- **Fecha:** 2026-12-14
- **Clasificación de alcance:** `Núcleo obligatorio`
- **Fuentes / Referencias:** [02-requisitos.md](../CONTEXTO/02-requisitos.md) (`RF-02`, `RF-08`, `RNF-01`), [03-arquitectura-y-contratos.md](../CONTEXTO/03-arquitectura-y-contratos.md), [decisiones-tecnicas.md](../decisiones-tecnicas.md)

## Contexto

El prototipo actual en `backend/src/api/app.py` ejecuta Flask de forma síncrona al subir un video (`POST /api/analizar`), bloqueando la petición HTTP hasta que BlazePose procesa todos los fotogramas y genera la salida. Además, `RNF-01` exige ejecución local en una laptop personal sin GPU dedicada y `03-arquitectura-y-contratos.md` ya contempla `FastAPI` como capa de exposición REST.

Para clips cortos de tiro libre (< 1 minuto, ~1,800 fotogramas máximo), la interfaz web necesita subir el video sin agotar *timeouts* HTTP, consultar el avance del procesamiento y recuperar el resultado completo en un solo *payload* JSON.

## Decisión

Migrar el servidor HTTP de **Flask** a **FastAPI** utilizando **`BackgroundTasks`** nativo de FastAPI/Starlette y **polling ligero** cada 2 segundos:

1. `POST /videos` guarda el archivo de entrada, registra el trabajo en estado `PENDING` y programa la ejecución de BlazePose en segundo plano mediante `BackgroundTasks`.
2. El cliente consulta `GET /jobs/{id}/status` cada ~2 segundos hasta recibir `COMPLETED` (o `FAILED`).
3. Una vez completado, `GET /analysis/{id}` devuelve un único JSON completo con los metadatos del video (FPS exactos, total de fotogramas) y el arreglo de fotogramas procesados.

Se descarta introducir colas distribuidas externas (Celery + Redis/RabbitMQ) y se descarta SSE/WebSockets para el MVP.

## Alternativas evaluadas

| Alternativa | Ventajas | Desventajas | Decisión |
| :--- | :--- | :--- | :--- |
| **FastAPI + `BackgroundTasks` + polling (2 s)** | Sin servicios externos (ni Redis ni broker), tipado nativo con Pydantic, documentación OpenAPI automática y fácil de correr en `docker compose` local. | Si el proceso del backend se reinicia mientras corre un job en memoria, ese trabajo en curso se pierde. | **Elegida** |
| **Flask síncrono (estado actual)** | Ya implementado y probado en el prototipo inicial. | Bloquea el hilo HTTP durante toda la inferencia de BlazePose; riesgo de timeout en el proxy/navegador con videos más largos. | **Descartada** |
| **FastAPI + Celery + Redis** | Persistencia de cola, reintentos y escalado multi-worker real. | Complejidad operativa innecesaria para un único evaluador (`RNF-01`) y videos < 1 minuto; añade contenedores y configuración extra. | **Descartada** |
| **FastAPI + SSE / WebSockets** | Notificación instantánea sin polling periódico. | Mayor complejidad de reconexión y manejo de estado en frontend respecto a un `GET` cada 2 s. | **Descartada** |

## Consecuencias y mitigaciones

- **(+) Positivas:** Arquitectura liviana de un solo contenedor backend, contratos HTTP validados con Pydantic y desacoplamiento entre la subida del video y el procesamiento CPU-bound de BlazePose.
- **(-) Riesgos:** El código actual de `backend/src/api/app.py` (rutas `/api/sesiones/*`, `/api/analizar`, CORS y `test_app.py`) deberá portarse a routers de FastAPI y `TestClient` de Starlette/httpx.
- **Mitigaciones:** Mantener intactos los módulos puros de `backend/src/core/` (`analisis_tiro.py`, `comparacion_kinovea.py`, `keypoints/`) para que la migración afecte únicamente la capa HTTP.

## Criterios de verificación

- **P01:** `POST /videos` responde inmediatamente (`202 Accepted` o `201`) con `job_id` y estado `PENDING` sin esperar a que termine BlazePose.
- **P02:** `GET /jobs/{id}/status` transiciona de `PENDING` a `COMPLETED` (o `FAILED` con detalle de error) sin colgar peticiones concurrentes.
- **P03:** `GET /analysis/{id}` devuelve el JSON completo con metadatos y arreglo de fotogramas alineable con el contrato de [03-arquitectura-y-contratos.md](../CONTEXTO/03-arquitectura-y-contratos.md).
