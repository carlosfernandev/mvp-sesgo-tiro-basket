# Anexo H: Modelo Lógico y Diccionario de Datos

Detalle lógico/tabular y diccionario de atributos de las entidades del sistema, derivado del modelo conceptual de la [Parte B (B3)](../PARTE-B-diseno-tecnico.md#b3-modelo-de-datos-y-protección-de-datos-guía-02-sección-5) y alineado a la [Guía 02 — Sección 5](../../Guia-02-diseño-tecnico/04-modelo-datos.md).

---

## H1. Modelo Lógico / Tabular (Persistencia en archivos y estructuras `pandas`)

Dado el enfoque *offline* y analítico del prototipo, las entidades se materializan mediante directorios codificados (`data/raw`, `data/processed`), tablas tabulares en `pandas.DataFrame` (`.csv`) y respuestas estructuradas `JSON` hacia React:

- **`SUJETO` (`codigo_sujeto` PK):** Identificador anónimo del deportista (`S01`), categoría (`Sub-18`) y lateralidad (`Diestro`).
- **`SESION_LANZAMIENTO` (`id_sesion` PK, `codigo_sujeto` FK):** Identificador único de lanzamiento (`T01`–`T10`), rutas locales al `.mp4` y al `.csv` de Kinovea, tasa `fps` (`30`) y `total_frames_alineados` ($N$).
- **`REGISTRO_FOTOGRAMA` (`id_sesion` FK, `frame_i`, `articulacion` PK compuesta):** Tabla sincrónica por lanzamiento (`angulos_tiro.csv` / JSON `series`).
- **`RESULTADO_CONCORDANCIA` (`id_resultado` PK, `id_sesion` FK, `id_corpus` FK):** Métricas calculadas por lanzamiento y articulación (`mae`, `rmse`, `icc_2_1`, `ic_95`, `p_valor`, `clasificacion_koo_li`).
- **`RESUMEN_CORPUS` (`id_corpus` PK):** Matriz resumen global de los $M = 10$ lanzamientos (media y desviación estándar de `MAE`, `RMSE` e `ICC(2,1)`).

---

## H2. Diccionario de Datos

| Entidad | Atributo | Tipo | Obligatorio | Descripción | Requerimiento |
| :--- | :--- | :--- | :---: | :--- | :---: |
| `SUJETO` | `codigo_sujeto` | `VARCHAR(16)` | Sí | Código anónimo del deportista (sin nombre ni cédula). | `RNF-04` |
| `SUJETO` | `categoria` | `VARCHAR(16)` | Sí | Categoría deportiva (`Sub-18`). | `RM-01` |
| `SUJETO` | `lateralidad` | `ENUM` | Sí | Lateralidad del tirador (`Diestro`). | `RM-01` |
| `SESION_LANZAMIENTO` | `id_sesion` | `VARCHAR(32)` | Sí | Identificador anónimo de la sesión/tiro. | `RF-01`, `RNF-04` |
| `SESION_LANZAMIENTO` | `fps` | `INTEGER` | Sí | Tasa fija de fotogramas del video (`30`). | `RF-02` |
| `SESION_LANZAMIENTO` | `total_frames_alineados` | `INTEGER` | Sí | Cantidad exacta $N$ de filas tras alinear MediaPipe y Kinovea. | `RF-05`, `RNF-02` |
| `REGISTRO_FOTOGRAMA` | `frame_i` | `INTEGER` | Sí | Índice entero exacto del fotograma (`Frame i`). | `RF-02`, `RF-05` |
| `REGISTRO_FOTOGRAMA` | `tiempo_s` | `FLOAT` | Sí | Estampa temporal calculada como $t_i = i / 30$. | `RF-02` |
| `REGISTRO_FOTOGRAMA` | `articulacion` | `ENUM` | Sí | Articulación evaluada (`codo`, `rodilla`). | `RF-03`, `RF-04` |
| `REGISTRO_FOTOGRAMA` | `theta_mediapipe` | `FLOAT` | Sí | Ángulo 2D en grados $[0^\circ, 180^\circ]$ desde MediaPipe Pose. | `RF-04` |
| `REGISTRO_FOTOGRAMA` | `theta_kinovea` | `FLOAT` | Sí | Ángulo 2D en grados $[0^\circ, 180^\circ]$ desde coordenadas `(x,y)` de Kinovea. | `RF-04`, `RM-03` |
| `REGISTRO_FOTOGRAMA` | `delta_theta` | `FLOAT` | Sí | Discrepancia puntual $\Delta\theta_i = \theta_{\text{MediaPipe}, i} - \theta_{\text{Kinovea}, i}$. | `RF-06` |
| `RESULTADO_CONCORDANCIA` | `mae` | `FLOAT` | Sí | Error Absoluto Medio en grados. | `RF-06`, `RNF-03` |
| `RESULTADO_CONCORDANCIA` | `rmse` | `FLOAT` | Sí | Raíz del Error Cuadrático Medio en grados. | `RF-06`, `RNF-03` |
| `RESULTADO_CONCORDANCIA` | `icc_2_1` | `FLOAT` | Sí | Coeficiente `ICC(2,1)` (acuerdo absoluto, medición única). | `RF-06`, `RNF-03` |
| `RESULTADO_CONCORDANCIA` | `ic_95` | `VARCHAR(32)` | Sí | Intervalo de confianza del 95 % de `ICC(2,1)`. | `RF-06` |
| `RESULTADO_CONCORDANCIA` | `p_valor` | `FLOAT` | Sí | Significancia estadística ($p < 0.05$). | `RF-06` |
| `RESULTADO_CONCORDANCIA` | `clasificacion_koo_li` | `ENUM` | Sí | Etiqueta Koo & Li (`Pobre`, `Moderado`, `Bueno`, `Excelente`). | `RF-06`, `RF-08` |
| `RESUMEN_CORPUS` | `total_lanzamientos` | `INTEGER` | Sí | Número de tiros consolidados ($M = 10$). | `RF-06` |
| `RESUMEN_CORPUS` | `mae_media` / `mae_sd` | `FLOAT` | Sí | Media y desviación estándar de `MAE` en los $10$ tiros. | `RF-06`, `RF-08` |
| `RESUMEN_CORPUS` | `rmse_media` / `rmse_sd` | `FLOAT` | Sí | Media y desviación estándar de `RMSE` en los $10$ tiros. | `RF-06`, `RF-08` |
| `RESUMEN_CORPUS` | `icc_media` / `icc_sd` | `FLOAT` | Sí | Media y desviación estándar de `ICC(2,1)` en los $10$ tiros. | `RF-06`, `RF-08` |
