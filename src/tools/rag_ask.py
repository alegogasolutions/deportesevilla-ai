
from google.genai import errors

from src.retrieve import buscar_documentos
from src.generate import generar_respuesta


def consultar_documentos(pregunta: str) -> dict:
    """
    Consulta documentos mediante RAG.

    Devuelve una respuesta, las fuentes y
    el estado de la operación.
    """

    if not pregunta.strip():
        return {
            "respuesta": "La pregunta está vacía.",
            "fuentes": [],
            "estado": "error"
        }

    try:
        documentos = buscar_documentos(pregunta, top_k=8)

        if not documentos:
            return {
                "respuesta": (
                    "No se encontró información documental."
                ),
                "fuentes": [],
                "estado": "sin_resultados"
            }

        fuentes = sorted({
            (doc["fuente"], doc["pagina"])
            for doc in documentos
        })

        fuentes_formateadas = [
            {
                "documento": fuente,
                "pagina": pagina
            }
            for fuente, pagina in fuentes
        ]

        respuesta = generar_respuesta(
            pregunta,
            documentos
        )

        return {
            "respuesta": respuesta,
            "fuentes": fuentes_formateadas,
            "estado": "ok"
        }

    except errors.ServerError as error:
        if error.code in (503, 504):
            return {
                "respuesta": (
                    "He encontrado documentos relacionados, "
                    "pero Gemini no está disponible "
                    "temporalmente. Inténtalo más tarde."
                ),
                "fuentes": (
                    fuentes_formateadas
                    if "fuentes_formateadas" in locals()
                    else []
                ),
                "estado": "servicio_no_disponible"
            }

        raise
