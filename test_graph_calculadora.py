
from uuid import uuid4

from langgraph.types import Command

from src.graph import crear_grafo


def test_graph_calculadora():
    grafo = crear_grafo()

    estado_inicial = {
        "pregunta": "Calcula el presupuesto de 2 horas de pádel con luz.",
        "agente_actual": "ninguno",
        "respuesta": "",
        "fuentes": [],
        "estado_herramienta": "",
        "iteraciones": 0
    }

    configuracion = {
        "configurable": {
            "thread_id": str(uuid4())
        },
        "recursion_limit": 10
    }

    # 1. Ejecutar el grafo hasta la revisión humana
    resultado = grafo.invoke(
        estado_inicial,
        config=configuracion
    )

    # 2. Comprobar la interrupción HITL
    assert "__interrupt__" in resultado
    assert resultado["__interrupt__"]

    # 3. Comprobar la colaboración entre agentes
    assert resultado["agente_actual"] == "servicios"
    assert resultado["tipo_consulta"] == "presupuesto"
    assert resultado["estado_herramienta"] == "ok"
    assert resultado["tarifa"]["codigo"] == "AS6"

    # 4. Comprobar el presupuesto
    presupuesto = resultado["presupuesto"]

    assert presupuesto["estado"] == "ok"
    assert presupuesto["duracion_minutos"] == 120
    assert presupuesto["iluminacion"] is True
    assert presupuesto["bloques"] == 4
    assert presupuesto["total"] == "16.00"
    assert presupuesto["moneda"] == "EUR"
    assert presupuesto["vigencia_verificada"] is False

    # 5. Comprobar las fuentes documentales
    assert {
        "documento": "ordenanza_precios.pdf",
        "pagina": 10
    } in resultado["fuentes"]

    assert {
        "documento": "reglamento_imd.pdf",
        "pagina": 19
    } in resultado["fuentes"]

    # 6. Aprobar la respuesta y reanudar el grafo
    resultado_final = grafo.invoke(
        Command(resume="aprobar"),
        config=configuracion
    )

    # 7. Comprobar el resultado final
    assert resultado_final["estado_herramienta"] == "ok"
    assert resultado_final["aprobado"] is True
    assert resultado_final["estado_revision"] == "aprobada"
    assert resultado_final["iteraciones"] == 3
    assert "16.00 €" in resultado_final["respuesta"]
    assert not resultado_final.get("__interrupt__")

    print("\n=== PRUEBA DE INTEGRACIÓN SUPERADA ===")
    print("Agente:", resultado_final["agente_actual"])
    print("Estado:", resultado_final["estado_herramienta"])
    print("Revisión:", resultado_final["estado_revision"])
    print("Presupuesto:", presupuesto["total"], "EUR")
    print("Iteraciones:", resultado_final["iteraciones"])


if __name__ == "__main__":
    test_graph_calculadora()
