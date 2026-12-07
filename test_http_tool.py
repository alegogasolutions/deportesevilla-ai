
from unittest.mock import patch, Mock

import requests

from src.tools.http_client import consultar_api


URL = "https://api.ejemplo.com/instalaciones"


def comprobar_fallback(resultado):
    """
    Comprueba la estructura de la respuesta de respaldo.
    """

    assert resultado["estado"] == "fallback"
    assert resultado["origen"] == "respaldo"
    assert resultado["datos"] is None

    assert resultado["mensaje"] == (
        "No se ha podido consultar el servicio "
        "externo en este momento."
    )


def test_http_correcto():
    """
    Simula una respuesta HTTP correcta.
    """

    datos_simulados = {
        "success": True,
        "result": {
            "total": 1,
            "records": [
                {
                    "Nombre de instalación": "Centro deportivo de prueba",
                    "Municipio": "Sevilla"
                }
            ]
        }
    }

    respuesta = Mock()
    respuesta.raise_for_status.return_value = None
    respuesta.json.return_value = datos_simulados

    with patch(
        "src.tools.http_client.requests.get",
        return_value=respuesta
    ) as peticion:

        resultado = consultar_api(URL, timeout=15)

        peticion.assert_called_once_with(URL, timeout=15)
        respuesta.raise_for_status.assert_called_once()
        respuesta.json.assert_called_once()

    assert resultado["estado"] == "ok"
    assert resultado["origen"] == "api"
    assert resultado["datos"] == datos_simulados

    print("\n[OK] Petición HTTP correcta.")


def test_http_error_conexion():
    """
    Simula un error de conexión.
    """

    with patch(
        "src.tools.http_client.requests.get",
        side_effect=requests.exceptions.ConnectionError(
            "Conexión no disponible"
        )
    ):

        resultado = consultar_api(URL)

    comprobar_fallback(resultado)

    print("\n[OK] Fallback por error de conexión.")


def test_http_timeout():
    """
    Simula un tiempo de espera agotado.
    """

    with patch(
        "src.tools.http_client.requests.get",
        side_effect=requests.exceptions.Timeout(
            "Tiempo de espera agotado"
        )
    ):

        resultado = consultar_api(URL)

    comprobar_fallback(resultado)

    print("\n[OK] Fallback por timeout.")


def test_http_error_servidor():
    """
    Simula un error HTTP 503 del servidor.
    """

    respuesta = Mock()
    respuesta.status_code = 503

    respuesta.raise_for_status.side_effect = (
        requests.exceptions.HTTPError(
            "503 Service Unavailable"
        )
    )

    with patch(
        "src.tools.http_client.requests.get",
        return_value=respuesta
    ):

        resultado = consultar_api(URL)

    comprobar_fallback(resultado)

    respuesta.json.assert_not_called()

    print("\n[OK] Fallback por error HTTP del servidor.")


def test_http_json_invalido():
    """
    Simula una respuesta con JSON inválido.
    """

    respuesta = Mock()
    respuesta.raise_for_status.return_value = None

    respuesta.json.side_effect = ValueError(
        "JSON inválido"
    )

    with patch(
        "src.tools.http_client.requests.get",
        return_value=respuesta
    ):

        resultado = consultar_api(URL)

    comprobar_fallback(resultado)

    print("\n[OK] Fallback por JSON inválido.")


def main():
    print("\n=== PRUEBAS DE LA HERRAMIENTA HTTP ===")

    test_http_correcto()
    test_http_error_conexion()
    test_http_timeout()
    test_http_error_servidor()
    test_http_json_invalido()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 5/5")


if __name__ == "__main__":
    main()
