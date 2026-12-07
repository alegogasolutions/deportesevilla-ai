
# SDD 02 — Requisitos (v2.0)

## 1. Introducción

Este documento recoge los requisitos funcionales y no funcionales
de DeporteSevilla AI, junto con su correspondencia con la
implementación desarrollada.

Se conservan los identificadores originales RF01 a RF11 para
mantener la trazabilidad entre la especificación inicial,
el desarrollo y las pruebas de aceptación.

## 2. Requisitos funcionales

### RF01 — Interfaces de usuario

Requisito original:
Recibir consultas en CLI y Streamlit con un mismo contrato.

Implementación:

- Interfaz de línea de comandos mediante cli_agentes.py.
- Interfaz gráfica mediante app.py y Streamlit.
- Utilización del mismo grafo multiagente.
- Estado compartido definido mediante EstadoAgentes.
- Entrada de preguntas e imágenes opcionales.
- Presentación de respuestas y fuentes.
- Aprobación y rechazo desde ambas interfaces.

Estado: implementado.

### RF02 — Arquitectura multiagente

Requisito original:
Supervisor que delegue en al menos dos especialistas.

Implementación:

- Supervisor encargado del enrutamiento.
- Agente documental especializado en RAG y tarifas.
- Agente de servicios especializado en HTTP, cálculo y visión.
- Coordinación mediante LangGraph.
- Comunicación mediante un estado compartido.
- Colaboración entre especialistas para calcular presupuestos.

Estado: implementado.

### RF03 — Sistema RAG completo

Requisito original:
RAG completo: dos formatos, carga, limpieza, chunks, embeddings,
Chroma persistente, top-k, respuesta con fuentes y abstención.

Implementación:

- Procesamiento de documentos PDF y Markdown.
- Extracción y preparación de texto documental.
- Fragmentación en bloques de 1000 caracteres.
- Solapamiento de 200 caracteres.
- Generación local de embeddings multilingües.
- Almacenamiento persistente mediante ChromaDB.
- Recuperación semántica y léxica mediante BM25.
- Fusión de resultados mediante Reciprocal Rank Fusion.
- Priorización de términos deportivos.
- Recuperación configurable mediante top-k.
- Generación contextualizada mediante Gemini.
- Referencias a documentos y páginas.
- Abstención ante la ausencia de documentos recuperados.

La base de conocimiento utilizada durante la validación contiene
350 fragmentos procedentes de tres documentos.

Estado: implementado.

Limitación:
La recuperación de fuentes no garantiza por sí sola la exactitud
de todas las afirmaciones generadas ni la abstención en todos
los casos de contexto insuficiente.

### RF04 — Herramienta HTTP externa

Requisito original:
Herramienta HTTP externa con fallback local, independiente del RAG.

Implementación:

- Consultas HTTP mediante Requests.
- Integración con la API del Censo de Instalaciones Deportivas
  de Andalucía.
- Filtrado de instalaciones deportivas de Sevilla.
- Búsqueda mediante términos deportivos.
- Agrupación de registros por instalación.
- Control de tiempos de espera.
- Gestión de errores de conexión.
- Gestión de respuestas HTTP incorrectas.
- Gestión de respuestas JSON inválidas.
- Respuesta local de respaldo ante errores del servicio.
- Funcionamiento independiente del sistema RAG.

Estado: implementado con limitaciones.

Limitación:
El fallback local informa de la indisponibilidad del servicio,
pero no proporciona datos desde una fuente alternativa.

### RF05 — Herramienta auxiliar determinista

Requisito original:
Herramienta auxiliar determinista.

Implementación:

- Calculadora económica mediante Python.
- Utilización del tipo Decimal.
- Validación de importes y cantidades.
- Redondeo monetario a dos decimales.
- Recuperación documental de la tarifa AS6.
- Cálculo de presupuestos de alquiler de pistas de pádel.
- Validación de duración, modalidad e iluminación.
- Aplicación de límites de duración y bloques de facturación.

Las operaciones económicas se realizan mediante código Python
y no mediante cálculos generados por el modelo de lenguaje.

Estado: implementado.

### RF06 — Herramienta multimodal

Requisito original:
Herramienta multimodal imagen a texto.

Implementación:

- Análisis de imágenes mediante Google Gemini.
- Interpretación de elementos deportivos visibles.
- Compatibilidad con JPG, JPEG, PNG y WEBP.
- Tamaño máximo de archivo de 10 MB.
- Validación de existencia, extensión y tamaño.
- Gestión de errores temporales del servicio.
- Integración con el agente de servicios.
- Disponibilidad desde CLI y Streamlit.

Estado: implementado.

Limitación:
La descripción generada no constituye una certificación
de seguridad, identidad o cumplimiento normativo.

### RF07 — Control de herramientas e iteraciones

Requisito original:
Allowlist y límites de pasos en Python.

Implementación:

- Conjunto cerrado de herramientas implementadas en Python.
- Invocación explícita de herramientas desde los agentes.
- Enrutamiento controlado mediante reglas deterministas.
- Ausencia de ejecución arbitraria de herramientas
  seleccionadas por el modelo generativo.
- Límite máximo de cuatro iteraciones.
- Comprobación del límite en el supervisor y los especialistas.
- Límite adicional de recursión en la configuración del grafo.
- Finalización controlada cuando se alcanza el límite.

Constante de control:

    MAX_ITERACIONES = 4

Estado: implementado mediante restricciones explícitas en código.

Limitación:
No existe una allowlist centralizada como componente
independiente. Las herramientas permitidas están determinadas
por las llamadas explícitas y las rutas del grafo.

### RF08 — Trazabilidad de ejecución

Requisito original:
Trazas de decisiones y llamadas de herramientas.

Implementación:

- Identificación del agente seleccionado.
- Trazas de ejecución de los nodos.
- Registro del estado de las herramientas.
- Contador de iteraciones.
- Identificación de fuentes documentales recuperadas.
- Información sobre errores de servicios externos.
- Registro del resultado de la revisión humana.
- Visualización de información de ejecución en las interfaces.

Estado: implementado con limitaciones.

Limitación:
No existe un sistema persistente de auditoría estructurada
de todas las decisiones y llamadas de herramientas.

### RF09 — Gestión del estado y memoria

Requisito original:
MemorySaver y thread_id por conversación.

Implementación:

- Estado compartido mediante EstadoAgentes.
- Utilización de TypedDict.
- Checkpoints mediante MemorySaver.
- Identificadores thread_id independientes.
- Conservación del estado durante la interrupción humana.
- Reanudación del grafo mediante Command.
- Aislamiento entre ejecuciones con distintos identificadores.

Estado: implementado.

Limitación:
La memoria se mantiene durante la ejecución de la aplicación.
No existe persistencia permanente después de reiniciar el proceso
ni un historial conversacional acumulativo entre consultas
independientes.

### RF10 — Human-in-the-Loop

Requisito original:
HITL obligatorio antes de aplicar; aprobación y rechazo.

Implementación:

- Interrupción del grafo mediante interrupt().
- Presentación de la respuesta propuesta.
- Presentación de las fuentes recuperadas.
- Solicitud de aprobación o rechazo.
- Reanudación mediante Command(resume=decision).
- Conservación de la respuesta cuando se aprueba.
- Sustitución de la respuesta final cuando se rechaza.
- Eliminación de las fuentes y del presupuesto del resultado
  final rechazado.
- Integración en CLI y Streamlit.

Las respuestas con resultado técnicamente correcto requieren
revisión humana antes de finalizar.

Los errores, las consultas inválidas y los límites alcanzados
pueden finalizar sin solicitar aprobación.

Estado: implementado.

Limitación:
El proyecto no realiza acciones externas de reserva, pago
o modificación de datos. La aprobación se aplica al resultado
propuesto por el sistema.

### RF11 — Documentación y pruebas

Requisito original:
Documentación, pruebas e informe de decisiones.

Implementación:

- README.md con instrucciones de instalación y ejecución.
- Especificaciones SDD.
- Informe de decisiones técnicas.
- Archivo requirements.txt con dependencias directas fijadas.
- Archivo .env.example sin credenciales.
- Archivo .gitignore.
- Pruebas unitarias.
- Pruebas de integración.
- Pruebas con servicios reales y simulados.
- Validación manual de CLI y Streamlit.
- Validación de dependencias en un entorno independiente.

Resultados de las pruebas automatizadas:

- Número de archivos de pruebas: 19.
- Número total de pruebas: 144.
- Pruebas superadas en el entorno original: 144.
- Pruebas superadas en el entorno independiente: 144.
- Errores en las ejecuciones finales: 0.

Estado: en proceso de cierre documental y validación final.

## 3. Requisitos no funcionales

### RNF01 — Modularidad

Requisito original:
UI separada de lógica y herramientas.

Implementación:

- Separación entre interfaces, agentes y herramientas.
- Módulos independientes para carga, fragmentación,
  embeddings, indexación y recuperación.
- Cliente Gemini centralizado para generación de texto.
- Herramientas especializadas en src/tools/.
- Pruebas independientes de los componentes.

Estado: implementado.

### RNF02 — Seguridad

Requisito original:
Credenciales solo en variables de entorno.

Implementación:

- Configuración de credenciales mediante variables de entorno.
- Carga local mediante python-dotenv.
- Exclusión de archivos .env mediante .gitignore.
- Archivo .env.example sin secretos.
- Exclusión de entornos virtuales.
- Exclusión del índice vectorial generado.
- Exclusión de imágenes subidas por usuarios.
- Validación de entradas.
- Restricción de herramientas disponibles.
- Control de iteraciones.

Estado: implementado.

Limitación:
La aplicación educativa no incorpora autenticación,
autorización avanzada ni una auditoría exhaustiva de seguridad.

### RNF03 — Reproducibilidad

Requisito original:
Instalación e indexación documentadas.

Implementación:

- Python 3.10.11 como versión validada.
- Dependencias directas con versiones fijadas.
- Instrucciones para crear un entorno virtual.
- Configuración documentada de variables de entorno.
- Instrucciones para generar el índice vectorial.
- Instrucciones de ejecución de CLI y Streamlit.
- Instrucciones para ejecutar pytest.
- Validación mediante pip check.
- Validación de 144 pruebas en un entorno virtual independiente.

Estado: parcialmente validado.

Limitación:
La validación independiente ha reutilizado los documentos,
el índice vectorial y la configuración local existentes.

Queda pendiente comprobar la instalación completa desde
una copia nueva del repositorio y la regeneración del índice.

Las dependencias transitivas no están completamente fijadas.

### RNF04 — Robustez

Requisito original:
No inventar datos de fuentes; gestionar fallos de red y LLM.

Implementación:

- Recuperación de información documental antes de generar.
- Instrucciones para utilizar el contexto recuperado.
- Abstención cuando no se recuperan documentos.
- Cálculos económicos deterministas.
- Validación de parámetros de presupuestos.
- Gestión de errores HTTP.
- Control de tiempos de espera.
- Reintentos limitados ante determinados errores temporales.
- Modelo generativo alternativo configurado.
- Gestión de determinados errores de Gemini.
- Supervisión humana de los resultados.

Estado: implementado con limitaciones.

Limitación:
Los mecanismos anteriores reducen el riesgo de errores,
pero no garantizan la ausencia de alucinaciones ni la gestión
de todos los posibles fallos externos.

La vigencia actual de la documentación económica y normativa
no está verificada.

## 4. Matriz de trazabilidad

| ID | Requisito | Componentes principales | Estado |
|---|---|---|---|
| RF01 | Interfaces | cli_agentes.py, app.py, state.py | Implementado |
| RF02 | Multiagente | graph.py, state.py | Implementado |
| RF03 | RAG | load.py, chunk.py, embed.py, index.py, retrieve.py, generate.py, rag_ask.py | Implementado |
| RF04 | HTTP y fallback | http_client.py, instalaciones.py | Con limitaciones |
| RF05 | Cálculo determinista | calculadora.py, tarifas.py, presupuesto.py, parametros_presupuesto.py | Implementado |
| RF06 | Multimodal | vision.py, gemini_client.py | Implementado |
| RF07 | Control de ejecución | graph.py, cli_agentes.py, app.py | Restricciones en código |
| RF08 | Trazabilidad | graph.py, state.py, interfaces y herramientas | Con limitaciones |
| RF09 | Memoria | graph.py, state.py | Implementado |
| RF10 | HITL | graph.py, cli_agentes.py, app.py | Implementado |
| RF11 | Documentación y pruebas | README.md, specs/, entregables/, test_*.py, tests/ | En cierre |
| RNF01 | Modularidad | src/, src/tools/, interfaces | Implementado |
| RNF02 | Seguridad | .gitignore, .env.example, validaciones | Implementado |
| RNF03 | Reproducibilidad | requirements.txt, README.md, main.py | Parcialmente validado |
| RNF04 | Robustez | RAG, herramientas, Gemini y HITL | Con limitaciones |

## 5. Validación

Los requisitos se validan mediante pruebas automatizadas,
pruebas de integración y comprobaciones manuales.

La ejecución satisfactoria de las 144 pruebas constituye
evidencia del funcionamiento de los casos evaluados, pero
no garantiza una cobertura completa del código ni la ausencia
de errores en situaciones no contempladas.

Los criterios específicos de aceptación se documentan en:

[SDD 04 — Criterios de aceptación](04_criterios_aceptacion.md)

Las decisiones técnicas y sus justificaciones se documentan en:

[Informe de decisiones](../entregables/informe_decisiones.md)
