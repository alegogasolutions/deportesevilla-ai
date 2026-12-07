
from unittest.mock import patch

from google.genai import errors

from src.tools.rag_ask import consultar_documentos


DOCUMENTO_PRUEBA = {
    "texto": "DeporteSevilla AI es un asistente deportivo.",
    "fuente": "informacion_proyecto.md",
    "pagina": 1
}


def test_consulta_real():

    pregunta = "¿Qué es DeporteSevilla AI?"

    resultado = consultar_documentos(pregunta)

    assert resultado["estado"] == "ok"

    assert isinstance(resultado["respuesta"], str)
    assert resultado["respuesta"].strip()

    assert resultado["fuentes"]

    assert any(
        fuente["documento"] == "informacion_proyecto.md"
        for fuente in resultado["fuentes"]
    )

    print("[OK] Consulta RAG real.")

    print("\nRespuesta:")
    print(resultado["respuesta"])

    print("\nFuentes:")

    for fuente in resultado["fuentes"]:
        print(
            f"- {fuente['documento']}, "
            f"página {fuente['pagina']}"
        )


def test_pregunta_vacia():

    with patch(
        "src.tools.rag_ask.buscar_documentos"
    ) as recuperar, patch(
        "src.tools.rag_ask.generar_respuesta"
    ) as generar:

        resultado = consultar_documentos("")

        recuperar.assert_not_called()
        generar.assert_not_called()

    assert resultado["estado"] == "error"
    assert resultado["fuentes"] == []
    assert resultado["respuesta"] == "La pregunta está vacía."

    print("[OK] Pregunta vacía controlada.")


def test_pregunta_espacios():

    with patch(
        "src.tools.rag_ask.buscar_documentos"
    ) as recuperar, patch(
        "src.tools.rag_ask.generar_respuesta"
    ) as generar:

        resultado = consultar_documentos("   ")

        recuperar.assert_not_called()
        generar.assert_not_called()

    assert resultado["estado"] == "error"
    assert resultado["fuentes"] == []

    print("[OK] Pregunta con espacios controlada.")


def test_sin_documentos():

    with patch(
        "src.tools.rag_ask.buscar_documentos",
        return_value=[]
    ), patch(
        "src.tools.rag_ask.generar_respuesta"
    ) as generar:

        resultado = consultar_documentos(
            "Consulta de prueba"
        )

        generar.assert_not_called()

    assert resultado["estado"] == "sin_resultados"
    assert resultado["fuentes"] == []

    assert resultado["respuesta"] == (
        "No se encontró información documental."
    )

    print("[OK] Ausencia de documentos controlada.")


def test_generacion_controlada():

    pregunta = "¿Qué es DeporteSevilla AI?"

    documentos = [DOCUMENTO_PRUEBA]

    respuesta_simulada = (
        "Es un asistente deportivo basado en IA."
    )

    with patch(
        "src.tools.rag_ask.buscar_documentos",
        return_value=documentos
    ) as recuperar, patch(
        "src.tools.rag_ask.generar_respuesta",
        return_value=respuesta_simulada
    ) as generar:

        resultado = consultar_documentos(pregunta)

        recuperar.assert_called_once_with(
            pregunta,
            top_k=8
        )

        generar.assert_called_once_with(
            pregunta,
            documentos
        )

    assert resultado["estado"] == "ok"
    assert resultado["respuesta"] == respuesta_simulada

    assert resultado["fuentes"] == [
        {
            "documento": "informacion_proyecto.md",
            "pagina": 1
        }
    ]

    print("[OK] Generación RAG controlada.")


def test_fuentes_duplicadas():

    documentos = [
        DOCUMENTO_PRUEBA.copy(),
        DOCUMENTO_PRUEBA.copy(),
        DOCUMENTO_PRUEBA.copy()
    ]

    with patch(
        "src.tools.rag_ask.buscar_documentos",
        return_value=documentos
    ), patch(
        "src.tools.rag_ask.generar_respuesta",
        return_value="Respuesta simulada"
    ):

        resultado = consultar_documentos(
            "Consulta de prueba"
        )

    assert resultado["estado"] == "ok"
    assert len(resultado["fuentes"]) == 1

    assert resultado["fuentes"][0] == {
        "documento": "informacion_proyecto.md",
        "pagina": 1
    }

    print("[OK] Fuentes duplicadas eliminadas.")


def test_ordenacion_fuentes():

    documentos = [
        {
            "texto": "Fragmento del reglamento.",
            "fuente": "reglamento_imd.pdf",
            "pagina": 19
        },
        {
            "texto": "Fragmento de la ordenanza.",
            "fuente": "ordenanza_precios.pdf",
            "pagina": 10
        },
        {
            "texto": "Otro fragmento del reglamento.",
            "fuente": "reglamento_imd.pdf",
            "pagina": 5
        }
    ]

    with patch(
        "src.tools.rag_ask.buscar_documentos",
        return_value=documentos
    ), patch(
        "src.tools.rag_ask.generar_respuesta",
        return_value="Respuesta simulada"
    ):

        resultado = consultar_documentos(
            "Consulta de prueba"
        )

    assert resultado["estado"] == "ok"

    assert resultado["fuentes"] == [
        {
            "documento": "ordenanza_precios.pdf",
            "pagina": 10
        },
        {
            "documento": "reglamento_imd.pdf",
            "pagina": 5
        },
        {
            "documento": "reglamento_imd.pdf",
            "pagina": 19
        }
    ]

    print("[OK] Fuentes ordenadas correctamente.")


def test_gemini_no_disponible():

    error_simulado = errors.ServerError(
        503,
        {
            "error": {
                "code": 503,
                "message": "Servicio no disponible",
                "status": "UNAVAILABLE"
            }
        }
    )

    with patch(
        "src.tools.rag_ask.buscar_documentos",
        return_value=[DOCUMENTO_PRUEBA]
    ), patch(
        "src.tools.rag_ask.generar_respuesta",
        side_effect=error_simulado
    ):

        resultado = consultar_documentos(
            "Consulta de prueba"
        )

    assert resultado["estado"] == (
        "servicio_no_disponible"
    )

    assert "Gemini no está disponible" in (
        resultado["respuesta"]
    )

    assert resultado["fuentes"] == [
        {
            "documento": "informacion_proyecto.md",
            "pagina": 1
        }
    ]

    print("[OK] Error 503 controlado.")
    print("  Fuentes documentales conservadas.")


def test_gemini_timeout():

    error_simulado = errors.ServerError(
        504,
        {
            "error": {
                "code": 504,
                "message": "Tiempo de espera agotado",
                "status": "DEADLINE_EXCEEDED"
            }
        }
    )

    with patch(
        "src.tools.rag_ask.buscar_documentos",
        return_value=[DOCUMENTO_PRUEBA]
    ), patch(
        "src.tools.rag_ask.generar_respuesta",
        side_effect=error_simulado
    ):

        resultado = consultar_documentos(
            "Consulta de prueba"
        )

    assert resultado["estado"] == (
        "servicio_no_disponible"
    )

    assert resultado["fuentes"] == [
        {
            "documento": "informacion_proyecto.md",
            "pagina": 1
        }
    ]

    print("[OK] Error 504 controlado.")
    print("  Fuentes documentales conservadas.")


def main():

    print("\n=== PRUEBAS DE HERRAMIENTA RAG ===\n")

    test_consulta_real()
    test_pregunta_vacia()
    test_pregunta_espacios()
    test_sin_documentos()
    test_generacion_controlada()
    test_fuentes_duplicadas()
    test_ordenacion_fuentes()
    test_gemini_no_disponible()
    test_gemini_timeout()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 9/9")


if __name__ == "__main__":
    main()
