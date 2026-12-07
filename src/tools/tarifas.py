
import re
from decimal import Decimal

from src.retrieve import buscar_documentos


def consultar_tarifa_padel() -> dict:
    """
    Recupera y extrae la tarifa AS6 de los
    documentos indexados mediante RAG.

    No utiliza importes ficticios ni respuestas
    generadas por Gemini.
    """

    pregunta = (
        "Tarifa AS6 pistas de pádel alquiler "
        "precio entrenamiento competición "
        "suplemento de luz"
    )

    documentos = buscar_documentos(
        pregunta,
        top_k=8
    )

    patron = re.compile(
        r"\bAS6\s+Pistas de p[áa]del\s*"
        r"\(m[íi]nimo\s+(\d+)\s+hora[s]?\s+alquiler\)"
        r"\s+(\d+)\s*[’'′]\s+"
        r"(\d+,\d{2})\s+"
        r"(\d+,\d{2})\s+"
        r"(\d+,\d{2})\s+"
        r"(\d+,\d{2})",
        re.IGNORECASE
    )

    tarifas = set()
    fuentes = set()

    for documento in documentos:

        if documento["fuente"] != "ordenanza_precios.pdf":
            continue

        coincidencia = patron.search(
            documento["texto"]
        )

        if not coincidencia:
            continue

        valores = coincidencia.groups()

        tarifas.add(valores)

        fuentes.add((
            documento["fuente"],
            documento["pagina"]
        ))

    if not tarifas:
        return {
            "estado": "sin_resultados",
            "mensaje": (
                "No se ha podido recuperar y validar "
                "la tarifa AS6."
            ),
            "fuentes": []
        }

    if len(tarifas) > 1:
        return {
            "estado": "error",
            "mensaje": (
                "Se han encontrado tarifas AS6 "
                "contradictorias."
            ),
            "fuentes": []
        }

    (
        minimo_horas,
        unidad_minutos,
        entrenamiento,
        competicion,
        luz_entrenamiento,
        luz_competicion
    ) = next(iter(tarifas))

    def convertir_importe(valor):
        return str(
            Decimal(valor.replace(",", "."))
        )

    return {
        "estado": "ok",
        "codigo": "AS6",
        "deporte": "padel",
        "unidad_minutos": int(unidad_minutos),
        "minimo_minutos": int(minimo_horas) * 60,
        "precio_entrenamiento": convertir_importe(
            entrenamiento
        ),
        "precio_competicion": convertir_importe(
            competicion
        ),
        "luz_entrenamiento": convertir_importe(
            luz_entrenamiento
        ),
        "luz_competicion": convertir_importe(
            luz_competicion
        ),
        "anio_documento": 2021,
        "vigencia_verificada": False,
        "fuentes": [
            {
                "documento": fuente,
                "pagina": pagina
            }
            for fuente, pagina in sorted(fuentes)
        ]
    }
