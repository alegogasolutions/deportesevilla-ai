
# SDD 01 — Producto (v2.0)

## Propósito

DeporteSevilla AI es un asistente educativo multiagente para consultas
sobre instalaciones, tarifas, abonos y normativa deportiva municipal
de Sevilla capital.

El sistema combina inteligencia artificial generativa, recuperación
documental RAG, servicios externos, cálculos deterministas, análisis
multimodal y supervisión humana.

Su finalidad es facilitar el acceso a información deportiva mediante
lenguaje natural, proporcionando respuestas trazables y revisables.

## Usuarios

- Ciudadanía que busca información pública sobre servicios deportivos.
- Personas interesadas en consultar instalaciones deportivas de Sevilla.
- Usuarios que desean obtener presupuestos orientativos de alquiler
  de pistas de pádel.
- Personas interesadas en interpretar imágenes de instalaciones deportivas.
- Estudiantes y docentes interesados en sistemas multiagente.

## Dentro del alcance

- Consultas documentales mediante RAG con fuentes y referencias a páginas.
- Recuperación semántica y léxica de información documental.
- Procesamiento de documentos PDF y Markdown.
- Abstención ante la ausencia de información documental recuperada.
- Búsqueda de instalaciones mediante una fuente externa oficial.
- Gestión de errores HTTP mediante una respuesta de respaldo.
- Recuperación documental de tarifas de alquiler de pistas de pádel.
- Cálculo determinista de presupuestos mediante la tarifa AS6.
- Validación de duración, modalidad e iluminación.
- Análisis multimodal de imágenes deportivas.
- Coordinación de un supervisor y dos agentes especializados.
- Colaboración entre agentes mediante un estado compartido.
- Control de iteraciones mediante código Python.
- Interrupción del flujo para la revisión humana.
- Aprobación o rechazo de respuestas propuestas.
- Interacción mediante CLI y una interfaz gráfica Streamlit.

## Fuera del alcance

- Realización de reservas reales.
- Procesamiento de pagos.
- Modificación de datos municipales.
- Confirmación de disponibilidad en tiempo real.
- Garantía de vigencia actual de tarifas y normativa.
- Aplicación automática de descuentos y bonificaciones.
- Cálculo de presupuestos para modalidades distintas del pádel.
- Certificación de seguridad o cumplimiento normativo de instalaciones.
- Sustitución de los servicios oficiales de información municipal.

## Restricciones

- Uso exclusivamente educativo.
- Utilización de fuentes públicas.
- Prohibición de incorporar secretos al repositorio Git.
- RAG nuevo equivalente en magnitud al PB1, como requisito del proyecto.
- Dependencia de la disponibilidad de los servicios externos.
- Límite máximo de cuatro iteraciones, controlado mediante Python.
- Presupuestos basados en la documentación económica de 2021,
  cuya vigencia actual no está verificada.
- Memoria de ejecución temporal mediante LangGraph.
- Análisis de imágenes limitado a los formatos JPG, JPEG, PNG y WEBP.
- Tamaño máximo de imagen de 10 MB.
- Revisión humana de las respuestas con resultado técnicamente correcto.

## Interfaces de usuario

### CLI

Interfaz de línea de comandos que permite introducir consultas,
proporcionar rutas de imágenes y aprobar o rechazar respuestas.

### Streamlit

Interfaz gráfica que permite introducir consultas, adjuntar imágenes,
visualizar respuestas, consultar fuentes y realizar la revisión humana.

## Criterios generales de calidad

- Modularidad del código.
- Trazabilidad documental.
- Reproducibilidad de la instalación.
- Gestión controlada de errores.
- Precisión en las operaciones económicas.
- Transparencia sobre las limitaciones del sistema.
- Supervisión humana de los resultados.
- Validación mediante pruebas automatizadas.

## Estado de implementación

Las funcionalidades principales han sido implementadas y validadas
mediante 144 pruebas automatizadas superadas tanto en el entorno
original como en un entorno virtual independiente.

El proyecto no constituye un servicio oficial del Ayuntamiento
de Sevilla.
