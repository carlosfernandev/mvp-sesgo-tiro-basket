## 7. Decisiones técnicas justificadas

No basta con listar tecnologías. Cada tecnología es una decisión, y cada decisión necesita alternativas consideradas y un criterio. El tribunal casi siempre pregunta "¿por qué eligió X y no Y?".

### 7.1 Tabla de decisiones

| Decisión | Opción elegida | Alternativas consideradas | Criterio decisivo | Requerimiento o restricción relacionada |
| --- | --- | --- | --- | --- |
| **Base de datos** | PostgreSQL | MySQL, MongoDB | Datos relacionales con integridad referencial; la institución ya la usa | RF-01 a RF-07; infraestructura existente |
| **Frontend** | React | Angular, Vue | Experiencia previa del estudiante; amplia comunidad | Plazo del proyecto |
| **Notificaciones** | SMTP institucional | Servicio externo de correo | Sin costo; correo oficial | RF-04; presupuesto cero |
| **Despliegue** | Docker en servidor institucional | Nube pública | Requisito de la institución de mantener los datos en sus servidores | RNF-03; protección de datos

 |

*Ejemplo ilustrativo.*

### 7.2 Criterios válidos para decidir

* Ajuste a los requerimientos (tipo de datos, rendimiento, seguridad).
* Infraestructura o políticas de la institución donde se implantará.
* Costo y licenciamiento.
* Experiencia del equipo y curva de aprendizaje frente al plazo.
* Soporte, documentación y continuidad (¿quién lo mantendrá después?).



"Porque está de moda" o "porque es el mejor" no son criterios.

### 7.3 Factibilidad técnica en tres líneas

Cierren la sección confirmando que la solución es factible: el equipo domina o puede aprender las tecnologías en el plazo, la infraestructura está disponible y los accesos a datos o sistemas externos están autorizados (o señalen quién debe autorizarlos).

---

## 8. Variantes según el tipo de proyecto

El sílabo pide el diseño "según el tipo de proyecto". La estructura de las secciones 3 a 7 se mantiene; cambia el énfasis y algunos entregables:

| Tipo de proyecto | Qué se refuerza | Qué se reemplaza o agrega |
| --- | --- | --- |
| **Sistema web o móvil** | Prototipo de pantallas, roles y permisos, despliegue | Para móvil: plataforma (Android, iOS, híbrida) y funcionamiento sin conexión si aplica |
| **Datos, analítica o inteligencia artificial** | Fuentes de datos, calidad y preparación, métricas del modelo | El prototipo de pantallas se reduce al tablero o a la interfaz de resultados. Se agrega: diagrama del flujo de datos (origen, limpieza, almacenamiento, modelo, visualización), descripción del conjunto de datos y métrica objetivo (precisión, error, F1) |
| **Integración de sistemas o API** | Contratos de interfaz, sistemas involucrados, manejo de errores | Se agrega: diagrama de secuencia de los intercambios principales y especificación de endpoints (por ejemplo, OpenAPI); el prototipo de pantallas puede omitirse |
| **Internet de las cosas o hardware** | Dispositivos, sensores, comunicación | Se agrega: diagrama de bloques del hardware, protocolo de comunicación (MQTT, HTTP) y lista de componentes con costo |
| **Videojuegos o aplicaciones interactivas** | Mecánicas, flujo de pantallas o niveles | Se agrega: documento de diseño resumido (mecánicas, reglas, flujo de niveles); el modelo de datos puede ser mínimo

 |

Si su proyecto no encaja en ninguno, conserven las secciones 3 a 7 y acuerden con su tutor qué vista técnica reemplaza al prototipo o al modelo de datos.
