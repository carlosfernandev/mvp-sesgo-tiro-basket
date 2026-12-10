### 2[3] - requerimientos-a-modulos

## 3. De requerimientos a módulos

Un módulo no se inventa: es un grupo de requerimientos que comparten datos, actores o una etapa del proceso TO-BE. Si un módulo no tiene requerimientos, sobra; si un requerimiento no tiene módulo, falta diseño.

### 3.1 Consolidar y priorizar los requerimientos

Partan de la tabla hallazgo $\rightarrow$ requerimiento de la guía U2_02 (sección 6.3) y complétenla:

1. **Redacción:** "El sistema debe + verbo + objeto + condición". Un requerimiento por fila, verificable.
2. **No funcionales:** agreguen al menos 3 o 4, cada uno medible (rendimiento, seguridad, usabilidad, disponibilidad). No: "El sistema será rápido". Sí: "Las consultas responderán en menos de 3 segundos con 50 usuarios concurrentes".
3. **Prioridad MOSCOW:** Must (debe, sin esto no hay solución), Should (debería), Could (podría), Won't (no se hará en este proyecto). Los Must deben atender los hallazgos de fuerza alta.
4. **Criterio de aceptación:** cómo se sabrá que el requerimiento está cumplido. Formato sugerido: Dado [contexto], cuando [acción], entonces [resultado].



| Código | Requerimiento | Hallazgo | Prioridad | Criterio de aceptación |
| --- | --- | --- | --- | --- |
| **RF-01** | El sistema debe registrar solicitudes en un formulario único y asignar un código automático | H1 | Must | Dado un usuario autenticado, cuando envía el formulario completo, entonces recibe un código único y la solicitud queda en estado "Registrada" |
| **RF-04** | El sistema debe notificar al solicitante cada cambio de estado | H2 | Must | Cuando el jefe aprueba o rechaza, el solicitante recibe un correo en menos de 1 minuto |
| **RF-07** | El sistema debe generar un reporte mensual por estado y tiempo de atención | H3 | Should | El reporte muestra el total por estado y el tiempo promedio, exportable a PDF |
| **RNF-02** | Las contraseñas se almacenarán cifradas con un algoritmo de hash seguro |  | Must | Revisión de la base de datos: ninguna contraseña en texto plano

 |

Ejemplo ilustrativo, el mismo caso de la U2_02.

### 3.2 Agrupar en módulos

Usen el proceso TO-BE como guía: normalmente cada carril o etapa sugiere un módulo. Agreguen siempre un módulo transversal de seguridad y administración (usuarios, roles, auditoría).

Matriz requerimiento $\rightarrow$ módulo (va completa en el anexo; en el cuerpo, un resumen):

| Módulo | Requerimientos | Actores | Etapa del TO-BE |
| --- | --- | --- | --- |
| **M1 Gestión de solicitudes** | RF-01, RF-02, RF-03 | Usuario, Secretaría | Pasos 1 y 2 |
| **M2 Aprobación y notificaciones** | RF-04, RF-05, RF-06 | Jefe, Sistema | Paso 3 |
| **M3 Reportes** | RF-07, RF-08 | Jefe | Cierre |
| **M4 Seguridad y administración** | RF-09, RNF-01, RNF-02 | Administrador | Transversal

 |

Por cada módulo, en el cuerpo: un párrafo con su propósito, qué hallazgo atiende y qué datos usa.
