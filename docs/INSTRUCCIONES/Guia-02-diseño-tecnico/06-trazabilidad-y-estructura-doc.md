## 9. Trazabilidad de punta a punta y presentación ejecutiva

La pieza que cierra el diseño es una sola tabla: la matriz de trazabilidad. Une la U2_02 con la U2_03 y demuestra que nada en el diseño es gratuito.

| Hallazgo | Requerimiento | Prioridad | Módulo | Componente o contenedor | Entidades | Pantalla | Objetivo específico |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **H1** Registro duplicado | RF-01 | Must | M1 | API: servicio de solicitudes | Solicitud, Usuario | Formulario de solicitud | OE3 |
| **H2** Sin seguimiento | RF-04 | Must | M2 | Servicio de notificaciones | Solicitud, Notificación | Mis solicitudes | OE3 |
| **H3** Reportes | RF-07 | Should | M3 | API: servicio de reportes | Solicitud | Tablero de reportes | OE3

 |

Ejemplo ilustrativo. Revisión rápida: una celda vacía en la fila de un requerimiento Must es un hueco de diseño que deben resolver antes de entregar.

### 9.1 Cómo presentar el diseño de forma ejecutiva

Las reglas de presentación ejecutiva de la guía U2_02 (sección 7 de esa guía) siguen vigentes (título-conclusión, máximo 3 o 4 exhibiciones en el cuerpo, el resto al anexo). Para el diseño, las exhibiciones que mejor funcionan son:

| Qué quieren mostrar | Forma recomendada | En lugar de |
| --- | --- | --- |
| Que la solución responde al diagnóstico | Matriz de trazabilidad (resumen en el cuerpo, completa en el anexo) | Lista de módulos sin origen |
| Cómo está construida | Vista C4 de contenedores con narrativa | Un diagrama de clases de 40 clases |
| El alcance del proyecto | Mapa de módulos con sus requerimientos agrupados por prioridad | Catálogo completo de requerimientos en el cuerpo |
| Cómo lo usarán los actores | 3 a 5 pantallas clave con la tarea del TO-BE que resuelven | Capturas de todas las pantallas |
| Por qué esas tecnologías | Tabla de decisiones | Logos de tecnologías

 |

**Título-conclusión aplicado al diseño.** No: "Arquitectura del sistema". Sí: "Cuatro contenedores separan la interfaz, la lógica, los datos y las notificaciones".

---

## 10. Estructura del documento y de los anexos

### 10.1 En el cuerpo del anteproyecto (sección de diseño técnico)

1. **Requerimientos priorizados:** resumen por módulo y prioridad, con referencia al catálogo completo (Anexo F).
2. **Módulos:** tabla resumen y un párrafo por módulo.
3. **Arquitectura:** estilo arquitectónico, vistas C4 de contexto y contenedores con narrativa, y despliegue.
4. **Modelo de datos:** modelo conceptual y nota sobre protección de datos.
5. **Prototipo:** 3 a 5 pantallas clave, cada una con su párrafo.
6. **Decisiones técnicas:** tabla de decisiones y factibilidad técnica.
7. **Matriz de trazabilidad (resumen)**.



### 10.2 Anexos (continúan la numeración de la U2_02)

| Anexo | Contenido |
| --- | --- |
| **F** | Catálogo completo de requerimientos funcionales y no funcionales, con prioridad y criterios de aceptación; historias de usuario si usan un marco ágil |
| **G** | Diagramas de arquitectura en tamaño original (C4 niveles 1 a 3, despliegue) y, según el tipo de proyecto, diagramas de secuencia o de flujo de datos |
| **H** | Modelo lógico o físico de datos y diccionario de datos |
| **I** | Prototipo: enlace navegable y capturas de todas las pantallas; observaciones de los actores si lo mostraron |
| **J** | Matriz de trazabilidad completa

 |

Como en la U2_02, cada anexo se cita en el cuerpo y un anexo que nadie cita sobra.

### 10.3 Antes de entregar

* [ ] Todo requerimiento Must tiene módulo, componente, entidades y pantalla (o vista técnica equivalente).
* [ ] Todo módulo y toda entidad se usan en al menos un requerimiento.
* [ ] Los requerimientos no funcionales son medibles.
* [ ] Cada diagrama tiene narrativa.
* [ ] Cada tecnología tiene alternativas y un criterio en la tabla de decisiones.
* [ ] Las exhibiciones del cuerpo tienen título-conclusión.
* [ ] Los anexos F a J están completos y citados.
