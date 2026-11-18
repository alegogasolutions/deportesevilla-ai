# SDD 02 — Requisitos

- RF01: recibir consultas en CLI y Streamlit con un mismo contrato.
- RF02: supervisor que delegue en al menos dos especialistas.
- RF03: RAG completo: dos formatos, carga, limpieza, chunks, embeddings, Chroma persistente, top-k, respuesta con fuentes y abstención.
- RF04: herramienta HTTP externa con fallback local, independiente del RAG.
- RF05: herramienta auxiliar determinista.
- RF06: herramienta multimodal imagen a texto.
- RF07: allowlist y límites de pasos en Python.
- RF08: trazas de decisiones y llamadas de herramientas.
- RF09: MemorySaver y thread_id por conversación.
- RF10: HITL obligatorio antes de aplicar; aprobación y rechazo.
- RF11: documentación, pruebas e informe de decisiones.

## No funcionales
- Modularidad: UI separada de lógica y herramientas.
- Seguridad: credenciales solo en variables de entorno.
- Reproducibilidad: instalación e indexación documentadas.
- Robustez: no inventar datos de fuentes; gestionar fallos de red y LLM.
