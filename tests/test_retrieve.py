
import math
from unittest.mock import patch, MagicMock

from src.retrieve import buscar_documentos


def test_pregunta_vacia():

    with patch(
        "src.retrieve.obtener_coleccion"
    ) as coleccion:

        resultados = buscar_documentos("")

        assert resultados == []

        coleccion.assert_not_called()

    print("[OK] Pregunta vacía controlada.")


def test_pregunta_espacios():

    with patch(
        "src.retrieve.obtener_coleccion"
    ) as coleccion:

        resultados = buscar_documentos("   ")

        assert resultados == []

        coleccion.assert_not_called()

    print("[OK] Pregunta con espacios controlada.")


def test_top_k_invalido():

    with patch(
        "src.retrieve.obtener_coleccion"
    ) as coleccion:

        for limite in [0, -1, -5]:

            resultados = buscar_documentos(
                "Instalaciones deportivas",
                top_k=limite
            )

            assert resultados == []

        coleccion.assert_not_called()

    print("[OK] Límites no positivos controlados.")


def test_coleccion_vacia():

    coleccion = MagicMock()
    coleccion.count.return_value = 0

    with patch(
        "src.retrieve.obtener_coleccion",
        return_value=coleccion
    ), patch(
        "src.retrieve.generar_embeddings"
    ) as embeddings:

        resultados = buscar_documentos(
            "Instalaciones deportivas"
        )

        assert resultados == []

        embeddings.assert_not_called()
        coleccion.query.assert_not_called()

    print("[OK] Colección vacía controlada.")


def test_busqueda_reglamento():

    resultados = buscar_documentos(
        "¿Qué normas regulan el uso "
        "de las instalaciones deportivas?",
        top_k=5
    )

    assert len(resultados) > 0

    assert any(
        doc["fuente"] == "reglamento_imd.pdf"
        for doc in resultados
    )

    print("[OK] Recuperación del reglamento.")


def test_busqueda_precios():

    resultados = buscar_documentos(
        "¿Qué precios públicos se aplican "
        "a los servicios deportivos?",
        top_k=5
    )

    assert len(resultados) > 0

    assert any(
        doc["fuente"] == "ordenanza_precios.pdf"
        for doc in resultados
    )

    print("[OK] Recuperación de la ordenanza.")


def test_resultados_con_fuentes():

    resultados = buscar_documentos(
        "¿Cómo se utilizan las instalaciones deportivas?"
    )

    assert len(resultados) > 0

    for documento in resultados:

        assert documento["texto"].strip()
        assert documento["fuente"]
        assert documento["pagina"] >= 1

        assert documento["metodo"] in {
            "semantico",
            "lexico",
            "hibrido",
            "coincidencia_directa"
        }

        if documento["metodo"] in {
            "semantico",
            "hibrido"
        }:

            assert isinstance(
                documento["distancia"],
                (int, float)
            )

            assert math.isfinite(
                documento["distancia"]
            )

        else:

            assert documento["distancia"] is None

        assert math.isfinite(
            documento["puntuacion_hibrida"]
        )

        assert documento["puntuacion_hibrida"] > 0

    print("[OK] Estructura y fuentes documentales.")


def test_limite_resultados():

    resultados = buscar_documentos(
        "Instalaciones deportivas",
        top_k=3
    )

    assert 0 < len(resultados) <= 3

    print("[OK] Límite máximo de resultados respetado.")


def test_resultado_unico():

    resultados = buscar_documentos(
        "Reglamento de instalaciones deportivas",
        top_k=1
    )

    assert len(resultados) == 1

    print("[OK] Recuperación de un único resultado.")


def main():

    print("\n=== PRUEBAS GENERALES DE RECUPERACIÓN ===\n")

    test_pregunta_vacia()
    test_pregunta_espacios()
    test_top_k_invalido()
    test_coleccion_vacia()
    test_busqueda_reglamento()
    test_busqueda_precios()
    test_resultados_con_fuentes()
    test_limite_resultados()
    test_resultado_unico()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 9/9")


if __name__ == "__main__":
    main()
