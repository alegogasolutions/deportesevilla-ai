
from unittest.mock import patch

from src.tools.tarifas import consultar_tarifa_padel


TEXTO_AS6 = (
    "AS6 Pistas de pádel "
    "(mínimo 1 hora alquiler) "
    "30’ 2,50 2,50 1,50 1,50"
)


def crear_documento(
    texto=TEXTO_AS6,
    fuente="ordenanza_precios.pdf",
    pagina=10
):
    return {
        "texto": texto,
        "fuente": fuente,
        "pagina": pagina
    }


def validar_tarifa_as6(resultado):

    assert resultado["estado"] == "ok"
    assert resultado["codigo"] == "AS6"
    assert resultado["deporte"] == "padel"
    assert resultado["unidad_minutos"] == 30
    assert resultado["minimo_minutos"] == 60

    assert resultado["precio_entrenamiento"] == "2.50"
    assert resultado["precio_competicion"] == "2.50"
    assert resultado["luz_entrenamiento"] == "1.50"
    assert resultado["luz_competicion"] == "1.50"


def test_recuperacion_real():

    resultado = consultar_tarifa_padel()

    validar_tarifa_as6(resultado)

    assert {
        "documento": "ordenanza_precios.pdf",
        "pagina": 10
    } in resultado["fuentes"]

    print("[OK] Recuperación real de la tarifa AS6.")


def test_extraccion_controlada():

    with patch(
        "src.tools.tarifas.buscar_documentos",
        return_value=[crear_documento()]
    ) as recuperar:

        resultado = consultar_tarifa_padel()

        recuperar.assert_called_once()

        assert recuperar.call_args.kwargs["top_k"] == 8

    validar_tarifa_as6(resultado)

    print("[OK] Extracción estructurada de importes.")


def test_fuentes_documentales():

    documentos = [
        crear_documento(pagina=10),
        crear_documento(pagina=11)
    ]

    with patch(
        "src.tools.tarifas.buscar_documentos",
        return_value=documentos
    ):

        resultado = consultar_tarifa_padel()

    assert resultado["estado"] == "ok"

    assert resultado["fuentes"] == [
        {
            "documento": "ordenanza_precios.pdf",
            "pagina": 10
        },
        {
            "documento": "ordenanza_precios.pdf",
            "pagina": 11
        }
    ]

    print("[OK] Trazabilidad de fuentes documentales.")


def test_fragmentos_duplicados():

    documentos = [
        crear_documento(),
        crear_documento(),
        crear_documento()
    ]

    with patch(
        "src.tools.tarifas.buscar_documentos",
        return_value=documentos
    ):

        resultado = consultar_tarifa_padel()

    validar_tarifa_as6(resultado)

    assert len(resultado["fuentes"]) == 1

    print("[OK] Fragmentos duplicados controlados.")


def test_sin_documentos():

    with patch(
        "src.tools.tarifas.buscar_documentos",
        return_value=[]
    ):

        resultado = consultar_tarifa_padel()

    assert resultado["estado"] == "sin_resultados"
    assert resultado["fuentes"] == []

    assert resultado["mensaje"] == (
        "No se ha podido recuperar y validar "
        "la tarifa AS6."
    )

    print("[OK] Ausencia de documentos controlada.")


def test_documento_irrelevante():

    documentos = [
        crear_documento(
            texto="Normas generales de uso deportivo."
        )
    ]

    with patch(
        "src.tools.tarifas.buscar_documentos",
        return_value=documentos
    ):

        resultado = consultar_tarifa_padel()

    assert resultado["estado"] == "sin_resultados"
    assert resultado["fuentes"] == []

    print("[OK] Documento irrelevante descartado.")


def test_fuente_incorrecta():

    documentos = [
        crear_documento(
            fuente="informacion_proyecto.md",
            pagina=1
        )
    ]

    with patch(
        "src.tools.tarifas.buscar_documentos",
        return_value=documentos
    ):

        resultado = consultar_tarifa_padel()

    assert resultado["estado"] == "sin_resultados"
    assert resultado["fuentes"] == []

    print("[OK] Fuente documental incorrecta descartada.")


def test_tarifa_incompleta():

    documentos = [
        crear_documento(
            texto=(
                "AS6 Pistas de pádel "
                "(mínimo 1 hora alquiler) "
                "30’ 2,50 2,50"
            )
        )
    ]

    with patch(
        "src.tools.tarifas.buscar_documentos",
        return_value=documentos
    ):

        resultado = consultar_tarifa_padel()

    assert resultado["estado"] == "sin_resultados"
    assert resultado["fuentes"] == []

    print("[OK] Tarifa incompleta rechazada.")


def test_tarifas_contradictorias():

    documentos = [
        crear_documento(),
        crear_documento(
            texto=(
                "AS6 Pistas de pádel "
                "(mínimo 1 hora alquiler) "
                "30’ 3,00 3,00 1,50 1,50"
            )
        )
    ]

    with patch(
        "src.tools.tarifas.buscar_documentos",
        return_value=documentos
    ):

        resultado = consultar_tarifa_padel()

    assert resultado["estado"] == "error"
    assert resultado["fuentes"] == []

    assert resultado["mensaje"] == (
        "Se han encontrado tarifas AS6 "
        "contradictorias."
    )

    print("[OK] Tarifas contradictorias detectadas.")


def test_extraccion_dinamica():

    # Valores ficticios utilizados exclusivamente
    # para comprobar la extracción dinámica.

    documentos = [
        crear_documento(
            texto=(
                "AS6 Pistas de pádel "
                "(mínimo 2 horas alquiler) "
                "60’ 4,25 5,50 1,75 2,00"
            )
        )
    ]

    with patch(
        "src.tools.tarifas.buscar_documentos",
        return_value=documentos
    ):

        resultado = consultar_tarifa_padel()

    assert resultado["estado"] == "ok"
    assert resultado["minimo_minutos"] == 120
    assert resultado["unidad_minutos"] == 60

    assert resultado["precio_entrenamiento"] == "4.25"
    assert resultado["precio_competicion"] == "5.50"
    assert resultado["luz_entrenamiento"] == "1.75"
    assert resultado["luz_competicion"] == "2.00"

    print("[OK] Extracción dinámica de valores.")


def test_anio_y_vigencia():

    with patch(
        "src.tools.tarifas.buscar_documentos",
        return_value=[crear_documento()]
    ):

        resultado = consultar_tarifa_padel()

    assert resultado["estado"] == "ok"
    assert resultado["anio_documento"] == 2021
    assert resultado["vigencia_verificada"] is False

    print("[OK] Año y vigencia documental.")


def main():

    print("\n=== PRUEBAS DE EXTRACCIÓN DE TARIFAS ===\n")

    test_recuperacion_real()
    test_extraccion_controlada()
    test_fuentes_documentales()
    test_fragmentos_duplicados()
    test_sin_documentos()
    test_documento_irrelevante()
    test_fuente_incorrecta()
    test_tarifa_incompleta()
    test_tarifas_contradictorias()
    test_extraccion_dinamica()
    test_anio_y_vigencia()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 11/11")


if __name__ == "__main__":
    main()
