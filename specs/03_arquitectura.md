# SDD 03 — Arquitectura

```mermaid
flowchart TD
 START --> supervisor
 supervisor -->|documentos| documental
 supervisor -->|instalaciones o imagen| instalaciones
 documental --> supervisor
 instalaciones --> supervisor
 supervisor -->|FINISH o límite| sintetizar
 sintetizar --> aplicar
 aplicar --> END
```

`aplicar` se interrumpe antes de ejecutarse (`interrupt_before=["aplicar"]`). Una decisión humana registrada determina aprobación (`done=True`) o rechazo (`done=False` y posibilidad de nueva petición). El LLM nunca determina `done` directamente.

## Herramientas previstas
- `rag_ask`: especialista documental, corpus oficial y ChromaDB.
- `consultar_instalaciones`: especialista instalaciones, HTTP con fallback local. Endpoint por validar.
- `hora_actual`: especialista instalaciones, determinista.
- `describir_imagen`: especialista instalaciones, imagen a texto.

## Estado previsto
`messages`, `consulta`, `next_agent`, `resultados`, `respuesta`, `plan`, `trazas`, `iteraciones`, `hitl_pending`, `aprobado`, `done`.

## Control
Allowlist en Python, `MAX_ITER` y `MAX_STEPS` configurables, traza por herramienta y supervisor, fallback determinista del supervisor.

## Persistencia
MemorySaver en proceso; `thread_id` constante durante la conversación y nuevo para nueva conversación. Persistencia entre reinicios queda fuera del MVP.
