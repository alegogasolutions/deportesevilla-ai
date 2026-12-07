
import json
from unittest.mock import patch
from urllib.parse import urlparse, parse_qs

from src.tools.instalaciones import (
    consultar_instalaciones,
    quitar_tildes,
    RESOURCE_ID
)


def crear_registro(
    identificador=1,
    codigo="TEST001",
    espacio="Pista de pádel"
):
    return {
        "_id": identificador,
        "Código IDA": codigo,
        "Nombre de instalación": "Centro deportivo de prueba",
        "Municipio": "Sevilla",
        "Nombre vía": "Calle de prueba",
        "Código postal": "41001",
        "Espacio deportivo (texto libre)": espacio
    }


def crear_resultado(registros):
    return {
        "estado": "ok",
        "origen": "api",
        "datos": {
            "success": True,
            "result": {
                "total": len(registros),
                "records": registros
            }
        }
    }


def test_quitar_tildes():
    assert quitar_tildes("pádel") == "padel"
    assert quitar_tildes("fútbol") == "futbol"
    assert quitar_tildes("natación") == "natacion"
    assert quitar_tildes("tenis") == "tenis"

    print("[OK] Normalización de tildes.")


def test_consulta_correcta():
    datos = crear_resultado([
        crear_registro()
    ])

    with patch(
        "src.tools.instalaciones.consultar_api",
        return_value=datos
    ) as api:

        resultado = consultar_instalaciones("pádel", 10)

        api.assert_called_once()

    assert resultado["estado"] == "ok"
    assert resultado["total_registros"] == 1
    assert resultado["instalaciones_recuperadas"] == 1
    assert resultado["registros_recuperados"] == 1

    instalacion = resultado["instalaciones"][0]

    assert instalacion["codigo_ida"] == "TEST001"
    assert instalacion["municipio"] == "Sevilla"
    assert instalacion["espacios_deportivos"] == [
        "Pista de pádel"
    ]

    print("[OK] Consulta correcta de instalaciones.")


def test_agrupacion_instalaciones():
    datos = crear_resultado([
        crear_registro(1, "TEST001", "Pista de pádel"),
        crear_registro(2, "TEST001", "Piscina"),
        crear_registro(3, "TEST002", "Pista de tenis")
    ])

    with patch(
        "src.tools.instalaciones.consultar_api",
        return_value=datos
    ):

        resultado = consultar_instalaciones("pádel")

    assert resultado["estado"] == "ok"
    assert resultado["registros_recuperados"] == 3
    assert resultado["instalaciones_recuperadas"] == 2

    primera = resultado["instalaciones"][0]

    assert primera["codigo_ida"] == "TEST001"
    assert primera["espacios_deportivos"] == [
        "Pista de pádel",
        "Piscina"
    ]

    print("[OK] Agrupación por Código IDA.")


def test_espacios_duplicados():
    datos = crear_resultado([
        crear_registro(1, "TEST001", "Piscina"),
        crear_registro(2, "TEST001", "Piscina")
    ])

    with patch(
        "src.tools.instalaciones.consultar_api",
        return_value=datos
    ):

        resultado = consultar_instalaciones("piscina")

    assert resultado["instalaciones_recuperadas"] == 1
    assert resultado["registros_recuperados"] == 2

    assert resultado["instalaciones"][0][
        "espacios_deportivos"
    ] == ["Piscina"]

    print("[OK] Eliminación de espacios duplicados.")


def test_busqueda_alternativa():
    sin_resultados = crear_resultado([])

    con_resultados = crear_resultado([
        crear_registro()
    ])

    with patch(
        "src.tools.instalaciones.consultar_api",
        side_effect=[
            sin_resultados,
            con_resultados
        ]
    ) as api:

        resultado = consultar_instalaciones("pádel")

        assert api.call_count == 2

        primera_url = api.call_args_list[0].args[0]
        segunda_url = api.call_args_list[1].args[0]

        primera_consulta = parse_qs(
            urlparse(primera_url).query
        )

        segunda_consulta = parse_qs(
            urlparse(segunda_url).query
        )

        assert primera_consulta["q"] == ["pádel"]
        assert segunda_consulta["q"] == ["padel"]

    assert resultado["estado"] == "ok"
    assert resultado["busqueda_original"] == "pádel"
    assert resultado["busqueda_utilizada"] == "padel"
    assert resultado["instalaciones_recuperadas"] == 1

    print("[OK] Búsqueda alternativa sin tildes.")


def test_sin_resultados():
    with patch(
        "src.tools.instalaciones.consultar_api",
        return_value=crear_resultado([])
    ) as api:

        resultado = consultar_instalaciones("tenis")

        api.assert_called_once()

    assert resultado["estado"] == "ok"
    assert resultado["instalaciones"] == []
    assert resultado["total_registros"] == 0
    assert resultado["instalaciones_recuperadas"] == 0

    print("[OK] Consulta sin coincidencias.")


def test_limites_invalidos():
    with patch(
        "src.tools.instalaciones.consultar_api"
    ) as api:

        for limite in [0, -1, 101, 1.5, "10"]:

            resultado = consultar_instalaciones(
                "pádel",
                limite
            )

            assert resultado["estado"] == "error"
            assert resultado["instalaciones"] == []

        api.assert_not_called()

    print("[OK] Límites inválidos rechazados.")


def test_limites_validos():
    with patch(
        "src.tools.instalaciones.consultar_api",
        return_value=crear_resultado([])
    ) as api:

        for limite in [1, 100]:

            resultado = consultar_instalaciones(
                "tenis",
                limite
            )

            assert resultado["estado"] == "ok"

        assert api.call_count == 2

    print("[OK] Límites válidos aceptados.")


def test_campos_ausentes():
    datos = crear_resultado([
        {
            "_id": 1,
            "Código IDA": "TEST001"
        }
    ])

    with patch(
        "src.tools.instalaciones.consultar_api",
        return_value=datos
    ):

        resultado = consultar_instalaciones("tenis")

    assert resultado["estado"] == "ok"

    instalacion = resultado["instalaciones"][0]

    assert instalacion["nombre"] == "No disponible"
    assert instalacion["direccion"] == "No disponible"
    assert instalacion["codigo_postal"] is None
    assert instalacion["espacios_deportivos"] == []

    print("[OK] Campos ausentes controlados.")


def test_parametros_consulta():
    with patch(
        "src.tools.instalaciones.consultar_api",
        return_value=crear_resultado([])
    ) as api:

        consultar_instalaciones("tenis", 20)

        api.assert_called_once()

        url = api.call_args.args[0]

        parametros = parse_qs(
            urlparse(url).query
        )

        assert parametros["resource_id"] == [
            RESOURCE_ID
        ]

        assert parametros["limit"] == ["20"]
        assert parametros["sort"] == ["_id asc"]
        assert parametros["q"] == ["tenis"]

        filtros = json.loads(
            parametros["filters"][0]
        )

        assert filtros == {
            "Provincia": "Sevilla",
            "Municipio": "Sevilla"
        }

        assert api.call_args.kwargs["timeout"] == 15

    print("[OK] Parámetros de consulta HTTP correctos.")


def main():
    print("\n=== PRUEBAS DE INSTALACIONES ===\n")

    test_quitar_tildes()
    test_consulta_correcta()
    test_agrupacion_instalaciones()
    test_espacios_duplicados()
    test_busqueda_alternativa()
    test_sin_resultados()
    test_limites_invalidos()
    test_limites_validos()
    test_campos_ausentes()
    test_parametros_consulta()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 10/10")


if __name__ == "__main__":
    main()
