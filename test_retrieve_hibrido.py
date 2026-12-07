
import re
import math
from unittest.mock import patch, MagicMock

from src.retrieve import (
    buscar_documentos,
    tokenizar,
    obtener_terminos_prioritarios
)


PREGUNTA_PADEL = (
    "¿Cuál es la tarifa oficial por una hora "
    "de alquiler de una pista de pádel según "
    "la ordenanza de precios públicos del IMD "
    "de Sevilla? Indica las modalidades, "
    "condiciones, importes y páginas del documento."
)


def test_normalizacion_tokens():
    tokens = tokenizar(
        "PÁDEL, Fútbol y Natación."
    )

    assert tokens == [
        "padel",
        "futbol",
        "natacion"
    ]

    print("[OK] Normalización de tokens.")


def test_eliminacion_palabras_ignoradas():
    tokens = tokenizar(
        "¿Cuál es la tarifa de una pista de pádel?"
    )

    assert tokens == [
        "tarifa",
        "pista",
        "padel"
    ]

    print("[OK] Eliminación de palabras poco relevantes.")


def test_terminos_prioritarios():
    terminos = obtener_terminos_prioritarios(
        "Instalaciones de pádel, fútbol y natación"
    )

    assert terminos == {
        "padel",
        "futbol",
        "natacion"
    }

    print("[OK] Identificación de términos deportivos.")


def test_sin_terminos_prioritarios():
    terminos = obtener_terminos_prioritarios(
        "¿Qué derechos tienen las personas usuarias?"
    )

    assert terminos == set()

    print("[OK] Consulta sin términos deportivos.")


def test_recuperacion_tarifa_as6():
    resultados = buscar_documentos(
        PREGUNTA_PADEL,
        top_k=8
    )

    assert resultados
    assert len(resultados) <= 8

    encontrados = [
        documento
        for documento in resultados
        if re.search(
            r"\bAS6\s+Pistas de p[áa]del\b",
            documento["texto"],
            re.IGNORECASE
        )
        and documento["fuente"] == "ordenanza_precios.pdf"
        and documento["pagina"] == 10
    ]

    assert encontrados, (
        "La tarifa AS6 no aparece entre "
        "los ocho primeros resultados."
    )

    print("[OK] Tarifa AS6 recuperada correctamente.")

    for documento in encontrados:
        print("  Fuente:", documento["fuente"])
        print("  Página:", documento["pagina"])
        print("  Método:", documento["metodo"])
        print(
            "  Puntuación:",
            documento["puntuacion_hibrida"]
        )


def test_metodos_recuperacion():
    resultados = buscar_documentos(
        PREGUNTA_PADEL,
        top_k=8
    )

    assert resultados

    metodos_validos = {
        "semantico",
        "lexico",
        "hibrido",
        "coincidencia_directa"
    }

    for documento in resultados:

        metodo = documento["metodo"]

        assert metodo in metodos_validos

        if metodo in {"semantico", "hibrido"}:
            assert isinstance(
                documento["distancia"],
                (int, float)
            )
        else:
            assert documento["distancia"] is None

    print("[OK] Métodos y distancias coherentes.")


def test_puntuaciones_hibridas():
    resultados = buscar_documentos(
        PREGUNTA_PADEL,
        top_k=8
    )

    assert resultados

    for documento in resultados:

        puntuacion = documento["puntuacion_hibrida"]

        assert isinstance(puntuacion, (int, float))
        assert puntuacion > 0

    print("[OK] Puntuaciones híbridas válidas.")


def test_orden_resultados():
    resultados = buscar_documentos(
        PREGUNTA_PADEL,
        top_k=8
    )

    assert resultados

    puntuaciones = [
        documento["puntuacion_hibrida"]
        for documento in resultados
    ]

    assert puntuaciones == sorted(
        puntuaciones,
        reverse=True
    )

    print("[OK] Resultados ordenados por relevancia.")



def test_presencia_resultados_hibridos():

    coleccion = MagicMock()

    coleccion.count.return_value = 1

    texto = "Normativa de instalaciones deportivas"

    metadata = {
        "fuente": "reglamento_imd.pdf",
        "pagina": 1
    }

    coleccion.query.return_value = {
        "ids": [["fragmento_1"]],
        "documents": [[texto]],
        "metadatas": [[metadata]],
        "distances": [[0.15]]
    }

    coleccion.get.return_value = {
        "ids": ["fragmento_1"],
        "documents": [texto],
        "metadatas": [metadata]
    }

    with patch(
        "src.retrieve.obtener_coleccion",
        return_value=coleccion
    ), patch(
        "src.retrieve.generar_embeddings",
        return_value=[[0.1, 0.2, 0.3]]
    ) as embeddings, patch(
        "src.retrieve.BM25Okapi"
    ) as bm25:

        bm25.return_value.get_scores.return_value = [
            2.0
        ]

        resultados = buscar_documentos(
            "Normativa de instalaciones deportivas",
            top_k=1
        )

        embeddings.assert_called_once()
        coleccion.query.assert_called_once()
        coleccion.get.assert_called_once()
        bm25.return_value.get_scores.assert_called_once()

    assert len(resultados) == 1

    documento = resultados[0]

    assert documento["metodo"] == "hibrido"
    assert documento["distancia"] == 0.15
    assert documento["fuente"] == "reglamento_imd.pdf"
    assert documento["pagina"] == 1

    puntuacion_esperada = (
        1 / (60 + 1)
        + 1 / (60 + 1)
    )

    assert math.isclose(
        documento["puntuacion_hibrida"],
        puntuacion_esperada,
        rel_tol=1e-9
    )

    print("[OK] Combinación híbrida mediante RRF.")
    print(
        "  Puntuación obtenida:",
        documento["puntuacion_hibrida"]
    )
    print(
        "  Puntuación esperada:",
        puntuacion_esperada
    )



def main():
    print("\n=== PRUEBAS DE RECUPERACIÓN HÍBRIDA ===\n")

    test_normalizacion_tokens()
    test_eliminacion_palabras_ignoradas()
    test_terminos_prioritarios()
    test_sin_terminos_prioritarios()
    test_recuperacion_tarifa_as6()
    test_metodos_recuperacion()
    test_puntuaciones_hibridas()
    test_orden_resultados()
    test_presencia_resultados_hibridos()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 9/9")


if __name__ == "__main__":
    main()
