# SDD 04 — Criterios de aceptación

- CA01: indexar corpus con al menos dos formatos y metadatos `source`.
- CA02: pregunta in-corpus devuelve respuesta fundamentada y fuente.
- CA03: pregunta fuera de corpus provoca abstención explícita.
- CA04: cada una de las cuatro categorías de herramientas funciona aisladamente.
- CA05: herramienta no permitida es bloqueada por código Python.
- CA06: error HTTP activa fallback local o error controlado.
- CA07: `MAX_STEPS` y `MAX_ITER` detienen bucles de forma controlada.
- CA08: una consulta produce traza del supervisor, especialistas y herramientas.
- CA09: el grafo se detiene antes de `aplicar` esperando decisión humana.
- CA10: aprobación establece `done=True`; rechazo mantiene `done=False` y admite revisión.
- CA11: mismo `thread_id` conserva estado dentro del proceso.
- CA12: CLI y Streamlit usan el mismo contrato de aplicación.
- CA13: ninguna clave privada aparece en Git.
