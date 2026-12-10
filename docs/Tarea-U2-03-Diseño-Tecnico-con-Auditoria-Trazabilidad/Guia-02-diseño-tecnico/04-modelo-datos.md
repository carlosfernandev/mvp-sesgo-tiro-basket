## 5. Modelo de datos: de los artefactos del proceso a las entidades

Las entidades ya están en su proceso: cada artefacto de datos del AS-IS (formulario, cuaderno, Excel, correo) es una pista de lo que el sistema debe guardar. El modelo de datos se construye desde ahí, no desde cero.

### 5.1 Pasos

1. Listar los artefactos del AS-IS y del TO-BE: "formato impreso de solicitud", "Excel de seguimiento", "correo de aprobación".
2. Extraer entidades y atributos: cada artefacto aporta sustantivos (Solicitud, Usuario, Aprobación) y campos (fecha, estado, observación).
3. Modelo conceptual (entidad-relación): entidades, relaciones y cardinalidades. Va en el cuerpo.
4. Modelo lógico o físico: tablas, claves primarias y foráneas, tipos de datos. Va en el anexo.
5. Diccionario de datos de las entidades principales. Va en el anexo.



### 5.2 Verificación cruzada

Revisen dos cosas antes de cerrar el modelo:

* Cada requerimiento tiene dónde guardar sus datos. RF-07 pide el "tiempo de atención": ¿están guardando la fecha de registro y la de cierre?
* Cada entidad es usada por al menos un módulo. Una tabla que ningún módulo lee ni escribe sobra.



### 5.3 Modelo de diccionario de datos

| Entidad | Atributo | Tipo | Obligatorio | Descripción | Requerimiento |
| --- | --- | --- | --- | --- | --- |
| Solicitud | codigo | VARCHAR(12) | Sí | Código único generado al registrar | RF-01 |
| Solicitud | estado | ENUM | Sí | Registrada, En revisión, Aprobada, Rechazada, Cerrada | RF-04 |
| Solicitud | fecha_registro | TIMESTAMP | Sí | Inicio del tiempo de atención | RF-07 |
| Solicitud | fecha_cierre | TIMESTAMP | No | Fin del tiempo de atención | RF-07

 |

Ejemplo ilustrativo. Si el proyecto usa una base NoSQL, reemplacen el modelo ER por la estructura de documentos o colecciones y justifiquen la elección en la sección 7 de esta guía.

**Protección de datos:** si guardan datos personales (cédula, correo, datos de salud), señalen cuáles son y cómo los protegen. En Ecuador rige la Ley Orgánica de Protección de Datos Personales; bastan dos o tres líneas que muestren que lo consideraron.
