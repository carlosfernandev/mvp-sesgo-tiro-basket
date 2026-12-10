## 4. Arquitectura: tres vistas, cada una con su narrativa

Se recomienda el modelo C4, porque presenta la arquitectura en niveles de detalle crecientes que cualquier lector entiende, sin notación compleja. Para un anteproyecto bastan los tres primeros niveles. Como en los procesos, un diagrama sin narrativa no se evalúa.

| Vista | Qué muestra | Pregunta que responde | Narrativa mínima |
| --- | --- | --- | --- |
| **Nivel 1: Contexto** | El sistema como una caja, los actores que lo usan y los sistemas externos con que se comunica (correo, sistema académico, pasarela de pagos) | ¿Quién usa el sistema y con qué se conecta? | Un párrafo: actores, sistemas externos y qué intercambian |
| **Nivel 2: Contenedores** | Las piezas desplegables: aplicación web, API, base de datos, aplicación móvil, servicio de notificaciones | ¿De qué piezas está hecho y cómo se comunican? | Una línea por contenedor: tecnología, responsabilidad y protocolo (HTTPS, REST, SQL) |
| **Nivel 3: Componentes** | El interior del contenedor principal: controladores, servicios y repositorios por módulo | ¿Dónde vive cada módulo dentro del código? | Relación componente $\rightarrow$ módulo (M1 a M4) |

### 4.1 Recomendaciones

* **Estilo arquitectónico:** declárenlo y justifíquenlo en una línea (cliente-servidor en capas, MVC, API REST + SPA, microservicios). Para un proyecto de titulación, un monolito en capas bien organizado suele ser más defendible que microservicios.
* **Herramientas:** draw.io (tiene plantillas C4), Structurizr, PlantUML con C4-PlantUML o Mermaid.
* **Despliegue:** agreguen una línea o un diagrama simple de dónde correrá (servidor de la institución, nube, contenedores Docker). El tribunal suele preguntar por esto.
* **Integraciones:** si el sistema se conecta con otro existente, indiquen cómo (API, base compartida, archivo) y quién lo autoriza. Es un riesgo de factibilidad.

### 4.2 Modelo de narrativa (nivel 2)

> El sistema se compone de cuatro contenedores. La aplicación web (React) ofrece las interfaces de los módulos M1 a M3 a usuarios, secretaría y jefatura. La API REST (Node.js con Express) concentra la lógica de negocio y la seguridad (M4), y se comunica con la base de datos (PostgreSQL) mediante un ORM. El servicio de notificaciones envía correos a través del servidor SMTP institucional cuando cambia el estado de una solicitud (RF-04). Todos los contenedores se despliegan con Docker en un servidor de la institución.

Ejemplo ilustrativo; las tecnologías se justifican en la sección 7 de esta guía.
