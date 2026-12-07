
from uuid import uuid4
from unittest.mock import patch

from langgraph.types import Command

from src.graph import crear_grafo


PREGUNTA = "¿Qué indica el reglamento del IMD?"

RESPUESTA = (
    "Respuesta documental de prueba sobre "
    "el reglamento del IMD."
)

FUENTES = [
    {
        "documento": "reglamento_imd.pdf",
        "pagina": 19
    }
]


def crear_estado(pregunta=PREGUNTA):

    return {
        "pregunta": pregunta,
        "agente_actual": "ninguno",
        "respuesta": "",
        "fuentes": [],
        "estado_herramienta": "",
        "iteraciones": 0
    }


def crear_configuracion():

    return {
        "configurable": {
            "thread_id": str(uuid4())
        },
        "recursion_limit": 10
    }


def resultado_documental():

    return {
        "estado": "ok",
        "respuesta": RESPUESTA,
        "fuentes": [
            fuente.copy()
            for fuente in FUENTES
        ]
    }


def test_interrupcion_grafo():

    grafo = crear_grafo()
    configuracion = crear_configuracion()

    with patch(
        "src.graph.consultar_documentos",
        return_value=resultado_documental()
    ):

        resultado = grafo.invoke(
            crear_estado(),
            config=configuracion
        )

    assert "__interrupt__" in resultado
    assert len(resultado["__interrupt__"]) == 1

    assert resultado["estado_herramienta"] == "ok"
    assert resultado["agente_actual"] == "documental"
    assert resultado["iteraciones"] == 2

    assert "aprobado" not in resultado
    assert "estado_revision" not in resultado

    estado_guardado = grafo.get_state(
        configuracion
    )

    assert "revision_humana" in estado_guardado.next

    print("[OK] Grafo interrumpido antes de publicar.")


def test_contenido_interrupcion():

    grafo = crear_grafo()
    configuracion = crear_configuracion()

    with patch(
        "src.graph.consultar_documentos",
        return_value=resultado_documental()
    ):

        resultado = grafo.invoke(
            crear_estado(),
            config=configuracion
        )

    interrupcion = resultado["__interrupt__"][0].value

    assert interrupcion["tipo"] == "aprobacion"
    assert interrupcion["pregunta"] == PREGUNTA
    assert interrupcion["agente"] == "documental"

    assert interrupcion["respuesta_propuesta"] == (
        RESPUESTA
    )

    assert interrupcion["fuentes"] == FUENTES

    assert interrupcion["mensaje"] == (
        "¿Apruebas esta respuesta?"
    )

    print("[OK] Contenido de la solicitud de aprobación.")


def test_persistencia_estado():

    grafo = crear_grafo()
    configuracion = crear_configuracion()

    with patch(
        "src.graph.consultar_documentos",
        return_value=resultado_documental()
    ):

        grafo.invoke(
            crear_estado(),
            config=configuracion
        )

    estado_guardado = grafo.get_state(
        configuracion
    )

    valores = estado_guardado.values

    assert valores["pregunta"] == PREGUNTA
    assert valores["respuesta"] == RESPUESTA
    assert valores["fuentes"] == FUENTES

    assert valores["agente_actual"] == "documental"
    assert valores["iteraciones"] == 2

    assert "revision_humana" in estado_guardado.next

    print("[OK] Estado pendiente conservado en memoria.")


def test_aprobacion():

    grafo = crear_grafo()
    configuracion = crear_configuracion()

    with patch(
        "src.graph.consultar_documentos",
        return_value=resultado_documental()
    ):

        resultado = grafo.invoke(
            crear_estado(),
            config=configuracion
        )

    assert "__interrupt__" in resultado

    resultado_final = grafo.invoke(
        Command(resume="aprobar"),
        config=configuracion
    )

    assert resultado_final["aprobado"] is True

    assert resultado_final["estado_revision"] == (
        "aprobada"
    )

    assert resultado_final["respuesta"] == RESPUESTA
    assert resultado_final["fuentes"] == FUENTES

    assert resultado_final["iteraciones"] == 2

    assert "__interrupt__" not in resultado_final

    assert grafo.get_state(configuracion).next == ()

    print("[OK] Aprobación conserva respuesta y fuentes.")


def test_rechazo():

    grafo = crear_grafo()
    configuracion = crear_configuracion()

    with patch(
        "src.graph.consultar_documentos",
        return_value=resultado_documental()
    ):

        resultado = grafo.invoke(
            crear_estado(),
            config=configuracion
        )

    assert "__interrupt__" in resultado

    resultado_final = grafo.invoke(
        Command(resume="rechazar"),
        config=configuracion
    )

    assert resultado_final["aprobado"] is False

    assert resultado_final["estado_revision"] == (
        "rechazada"
    )

    assert resultado_final["respuesta"] == (
        "La respuesta ha sido rechazada "
        "por el revisor humano."
    )

    assert resultado_final["fuentes"] == []
    assert resultado_final["presupuesto"] == {}
    assert resultado_final["iteraciones"] == 2

    assert "__interrupt__" not in resultado_final

    assert grafo.get_state(configuracion).next == ()

    print("[OK] Rechazo descarta respuesta y fuentes.")


def test_decision_no_valida():

    grafo = crear_grafo()
    configuracion = crear_configuracion()

    with patch(
        "src.graph.consultar_documentos",
        return_value=resultado_documental()
    ):

        resultado = grafo.invoke(
            crear_estado(),
            config=configuracion
        )

    assert "__interrupt__" in resultado

    resultado_final = grafo.invoke(
        Command(resume="decision_invalida"),
        config=configuracion
    )

    assert resultado_final["aprobado"] is False

    assert resultado_final["estado_revision"] == (
        "rechazada"
    )

    assert resultado_final["fuentes"] == []

    assert resultado_final["respuesta"] == (
        "La respuesta ha sido rechazada "
        "por el revisor humano."
    )

    assert "__interrupt__" not in resultado_final

    print("[OK] Decisión no válida rechazada por defecto.")


def test_aislamiento_conversaciones():

    grafo = crear_grafo()

    configuracion_1 = crear_configuracion()
    configuracion_2 = crear_configuracion()

    pregunta_1 = "¿Qué indica el reglamento del IMD?"
    pregunta_2 = "¿Qué establece la ordenanza de precios?"

    respuesta_1 = "Respuesta de la primera conversación."
    respuesta_2 = "Respuesta de la segunda conversación."

    fuentes_1 = [
        {
            "documento": "reglamento_imd.pdf",
            "pagina": 19
        }
    ]

    fuentes_2 = [
        {
            "documento": "ordenanza_precios.pdf",
            "pagina": 10
        }
    ]

    with patch(
        "src.graph.consultar_documentos",
        side_effect=[
            {
                "estado": "ok",
                "respuesta": respuesta_1,
                "fuentes": fuentes_1
            },
            {
                "estado": "ok",
                "respuesta": respuesta_2,
                "fuentes": fuentes_2
            }
        ]
    ):

        resultado_1 = grafo.invoke(
            crear_estado(pregunta_1),
            config=configuracion_1
        )

        resultado_2 = grafo.invoke(
            crear_estado(pregunta_2),
            config=configuracion_2
        )

    assert "__interrupt__" in resultado_1
    assert "__interrupt__" in resultado_2

    final_1 = grafo.invoke(
        Command(resume="aprobar"),
        config=configuracion_1
    )

    assert final_1["aprobado"] is True
    assert final_1["respuesta"] == respuesta_1
    assert final_1["fuentes"] == fuentes_1

    # La segunda conversación sigue pendiente.

    estado_2 = grafo.get_state(
        configuracion_2
    )

    assert "revision_humana" in estado_2.next

    assert estado_2.values["pregunta"] == pregunta_2
    assert estado_2.values["respuesta"] == respuesta_2
    assert estado_2.values["fuentes"] == fuentes_2

    final_2 = grafo.invoke(
        Command(resume="rechazar"),
        config=configuracion_2
    )

    assert final_2["aprobado"] is False
    assert final_2["fuentes"] == []

    # El rechazo de la segunda conversación
    # no modifica la primera.

    estado_1 = grafo.get_state(
        configuracion_1
    )

    assert estado_1.values["aprobado"] is True
    assert estado_1.values["respuesta"] == respuesta_1
    assert estado_1.values["fuentes"] == fuentes_1

    print("[OK] Conversaciones aisladas por thread_id.")


def test_reanudacion_sin_repetir_rag():

    grafo = crear_grafo()
    configuracion = crear_configuracion()

    with patch(
        "src.graph.consultar_documentos",
        return_value=resultado_documental()
    ) as rag:

        resultado = grafo.invoke(
            crear_estado(),
            config=configuracion
        )

        assert "__interrupt__" in resultado

        rag.assert_called_once_with(PREGUNTA)

        resultado_final = grafo.invoke(
            Command(resume="aprobar"),
            config=configuracion
        )

        rag.assert_called_once_with(PREGUNTA)

    assert resultado_final["aprobado"] is True
    assert resultado_final["respuesta"] == RESPUESTA
    assert resultado_final["iteraciones"] == 2

    print("[OK] Reanudación sin repetir la herramienta RAG.")


def main():

    print("\n=== PRUEBAS DE HUMAN-IN-THE-LOOP ===\n")

    test_interrupcion_grafo()
    test_contenido_interrupcion()
    test_persistencia_estado()
    test_aprobacion()
    test_rechazo()
    test_decision_no_valida()
    test_aislamiento_conversaciones()
    test_reanudacion_sin_repetir_rag()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 8/8")


if __name__ == "__main__":
    main()
