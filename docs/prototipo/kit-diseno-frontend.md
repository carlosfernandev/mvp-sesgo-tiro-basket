# Reglas de Diseño Frontend y Kit de Diseño

Estándar visual y de arquitectura de interfaz para el cliente web en **React** (`frontend/src/`), alineado a [01-alcance.md](../CONTEXTO/01-alcance.md), [03-arquitectura-y-contratos.md](../CONTEXTO/03-arquitectura-y-contratos.md) y `frontend/src/styles.css`.

---

## 1. Reglas Estrictas de Frontend

1. **Presentación pura (cero lógica matemática o estadística):** React consume y renderiza únicamente el JSON devuelto por el backend Python (`FastAPI`). Prohibido calcular ángulos vectoriales, `MAE`, `RMSE`, `ICC(2,1)` o `t_i = i/30` en TypeScript.
2. **Prohibido tiempo real y métricas de rendimiento:** No solicitar permisos de cámara web (`getUserMedia`), no implementar streaming en vivo y no mostrar indicadores de latencia (ms), tiempos de inferencia o FPS de procesamiento.
3. **Anonimización estricta (`RNF-04`):** Mostrar únicamente códigos de sesión y sujeto (`S01_T01`), nunca nombres propios ni datos personales del deportista.
4. **Precisión visual en datos numéricos:** Toda tabla o lectura de fotograma (`Frame i`), tiempo (`s`), ángulos (`°`) y métricas debe usar `font-variant-numeric: tabular-nums` para alinear columnas.
5. **Accesibilidad base:** Navegación por pestañas con `aria-current="page"`, regiones etiquetadas con `aria-label` y contraste mínimo AA sobre fondo claro.

---

## 2. Kit de Diseño (Design Tokens)

### Paleta de colores
| Token | Hex | Uso |
| :--- | :---: | :--- |
| `--bg-app` | `#f9fafb` | Fondo general de la aplicación |
| `--bg-surface` | `#ffffff` | Tarjetas, paneles, tablas y gráficas |
| `--text-primary` | `#111827` | Títulos, valores numéricos y texto principal |
| `--text-muted` | `#4b5563` | Metadatos de sesión, subtítulos y unidades |
| `--border-base` | `#d1d5db` | Bordes de botones, listas y controles |
| `--border-subtle` | `#e5e7eb` | Divisores internos de tablas y `chart-wrap` |
| `--accent-primary` | `#2563eb` | Estado activo, foco, serie **MediaPipe** |
| `--accent-reference` | `#d97706` | Serie de referencia **Kinovea** |
| `--status-error` | `#b91c1c` | Mensajes de error y desfase de alineación |
| `--status-success` | `#15803d` | Validación correcta / Koo & Li *Bueno–Excelente* |

### Tipografía y escala
- **Familia:** `system-ui, -apple-system, "Segoe UI", sans-serif`
- **Contenedor máximo:** `1100px` centrado, `padding: 1.5rem`
- **Layout maestro-detalle:** `grid-template-columns: 280px 1fr` (colapsa a `1fr` en `<= 800px`)
- **Radios:** `8px` en tarjetas, botones, video y gráficas; `12px` en estados vacíos (`empty-state`)

### Badges de clasificación Koo & Li (`ICC(2,1)`)
| Rango `ICC(2,1)` | Etiqueta | Color de fondo / texto |
| :---: | :--- | :--- |
| `< 0.50` | Pobre | `#fee2e2` / `#991b1b` |
| `0.50 – 0.75` | Moderado | `#fef3c7` / `#92400e` |
| `0.75 – 0.90` | Bueno | `#dbeafe` / `#1e40af` |
| `> 0.90` | Excelente | `#dcfce7` / `#166534` |
