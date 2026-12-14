# ADR-003: Persistencia de historial de análisis y archivos de video

- **Estado:** Aceptado
- **Fecha:** 2026-12-14
- **Clasificación de alcance:** `Núcleo obligatorio`
- **Fuentes / Referencias:** [02-requisitos.md](../CONTEXTO/02-requisitos.md) (`RF-03`, `RF-07`, `RNF-01`, `RNF-04`), [decisiones-tecnicas.md](../decisiones-tecnicas.md)

## Contexto

Actualmente el prototipo guarda resultados por sesión como carpetas sueltas en `data/processed/<sid>/` (`angulos_tiro.csv`, `comparacion_codo.csv`, `metricas_codo.json`), mientras los videos subidos por la web se mantienen solo en RAM y se pierden al reiniciar. Al migrar a FastAPI con ejecución en segundo plano (`ADR-001`) y soporte de historial en la interfaz, se necesita persistir el estado de los trabajos (`PENDING`, `COMPLETED`, `FAILED`), los metadatos de cada análisis y las rutas o retención de los videos.

## Decisión

Adoptar una **persistencia híbrida local**:

1. **Base de datos SQLite** (archivo local en volumen persistente, con columna JSON para los fotogramas/resultados) para almacenar trabajos, metadatos de video (`fps`, total de fotogramas, fecha, estado) e historial de análisis consultable sin escanear el sistema de archivos.
2. **Almacenamiento en disco local** (carpeta dedicada bajo volumen montado en Docker) para los archivos `.mp4` subidos, manteniendo las exportaciones `.csv` / `.json` cuando se requiera trazabilidad tabular (`RF-07`), con una política explícita de retención/limpieza para respetar `RNF-04` (privacidad audiovisual).

*(Nota: si el proyecto escala a múltiples usuarios concurrentes, el esquema SQLAlchemy/SQLModel con columna JSON permite migrar a PostgreSQL `JSONB` sin cambiar la lógica de negocio.)*

## Alternativas evaluadas

| Alternativa | Ventajas | Desventajas | Decisión |
| :--- | :--- | :--- | :--- |
| **SQLite (columna JSON) + carpeta local de videos** | Cero servicios extra en `docker compose`, consultas rápidas de historial y estado de jobs, y migración directa a PostgreSQL si se requiere luego. | Escritura concurrente limitada (suficiente para evaluador único según `02-requisitos.md`). | **Elegida (para MVP)** |
| **PostgreSQL (`JSONB`) + volumen local** | Mejor concurrencia y consultas nativas sobre `JSONB`. | Añade un contenedor de base de datos, credenciales y migraciones para un MVP monousuario local. | **Alternativa futura** |
| **Solo archivos en `data/processed/` (estado actual)** | Sin esquema de BD ni migraciones. | Difícil consultar estados de jobs en curso, filtrar historial o evitar colisiones y escaneos de directorio. | **Descartada** |

## Consecuencias y mitigaciones

- **(+) Positivas:** El historial de análisis y el estado de los jobs sobreviven a reinicios del backend; desaparece el escaneo manual de subdirectorios en cada `GET`.
- **(-) Riesgos:** Los videos `.mp4` contienen imagen del deportista (`RNF-04`), por lo que acumularlos indefinidamente aumenta riesgo de privacidad y consumo de disco.
- **Mitigaciones:** Guardar solo identificadores anónimos de sesión (sin nombres personales), mantener los archivos fuera de carpetas públicas y definir una política de limpieza manual o por antigüedad (TTL) desde el backend.

## Criterios de verificación

- **P01:** Tras reiniciar el contenedor `backend`, `GET /analysis/{id}` y el listado del historial siguen devolviendo los análisis completados previamente.
- **P02:** Los datos de prueba y videos no exponen información de identidad personal del jugador en rutas o respuestas JSON (`RNF-04`).
