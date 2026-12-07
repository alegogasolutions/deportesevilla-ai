
from uuid import uuid4
from unittest.mock import patch, Mock

import requests

from langgraph.types import Command
from src.graph import crear_grafo


def ejecutar_grafo():
    """
    Ejecuta una consulta de instalaciones deportivas.
    """

    grafo = crear_grafo()

    configuracion = {
        "configurable": {
            "thread_id": str(uuid4())
        },
        "recursion_limit": 10
    }

    estado_inicial = {
        "pregunta": "¿Qué instalaciones deportivas tienen piscina en Sevilla?",
        "agente_actual": "ninguno",
        "respuesta": "",
        "fuentes": [],
        "estado_herramienta": "",
        "iteraciones": 0
    }

    resultado = grafo.invoke(
        estado_inicial,
        config=configuracion
    )

    return grafo, configuracion, resultado


def crear_respuesta_http(datos):
    """
    Crea una respuesta HTTP simulada.
    """

    respuesta = Mock()
    respuesta.raise_for_status.return_value = None
    respuesta.json.return_value = datos

    return respuesta


def comprobar_fallback(resultado):
    """
    Comprueba la propagación del fallback
    hasta el resultado final del grafo.
    """

    assert resultado["agente_actual"] == "servicios"
    assert resultado["tipo_consulta"] == "instalaciones"
    assert resultado["estado_herramienta"] == "fallback"
    assert resultado["iteraciones"] == 2

    assert resultado["respuesta"] == (
        "No se ha podido consultar el servicio "
        "externo en este momento."
    )

    assert resultado["fuentes"] == []
    assert not resultado.get("__interrupt__")
    assert resultado.get("aprobado") is None


def test_servicios_correcto():
    """
    Comprueba una consulta correcta y la revisión humana.
    """

    datos = {
        "success": True,
        "result": {
            "total": 1,
            "records": [
                {
                    "_id": 1,
                    "Código IDA": "TEST001",
                    "Nombre de instalación": "Centro deportivo de prueba",
                    "Municipio": "Sevilla",
                    "Nombre vía": "Calle de prueba",
                    "Código postal": "41001",
                    "Espacio deportivo (texto libre)": "Piscina"
                }
            ]
        }
    }

    respuesta = crear_respuesta_http(datos)

    with patch(
        "src.tools.http_client.requests.get",
        return_value=respuesta
    ) as peticion:

        grafo, configuracion, resultado = ejecutar_grafo()

        peticion.assert_called_once()

    assert resultado["agente_actual"] == "servicios"
    assert resultado["tipo_consulta"] == "instalaciones"
    assert resultado["estado_herramienta"] == "ok"
    assert resultado["iteraciones"] == 2

    assert "Centro deportivo de prueba" in resultado["respuesta"]
    assert "Piscina" in resultado["respuesta"]
    assert "Censo de instalaciones deportivas de Andalucía" in (
        resultado["respuesta"]
    )

    assert resultado.get("__interrupt__")

    resultado_final = grafo.invoke(
        Command(resume="aprobar"),
        config=configuracion
    )

    assert resultado_final["aprobado"] is True
    assert resultado_final["estado_revision"] == "aprobada"
    assert resultado_final["estado_herramienta"] == "ok"
    assert resultado_final["iteraciones"] == 2
    assert not resultado_final.get("__interrupt__")

    print("\n[OK] Consulta de instalaciones y aprobación.")


def test_servicios_fallback_conexion():
    """
    Comprueba el fallback por error de conexión.
    """

    with patch(
        "src.tools.http_client.requests.get",
        side_effect=requests.exceptions.ConnectionError(
            "Conexión no disponible"
        )
    ) as peticion:

        _, _, resultado = ejecutar_grafo()

        peticion.assert_called_once()

    comprobar_fallback(resultado)

    print("\n[OK] Fallback de servicios por error de conexión.")


def test_servicios_fallback_timeout():
    """
    Comprueba el fallback por timeout.
    """

    with patch(
        "src.tools.http_client.requests.get",
        side_effect=requests.exceptions.Timeout(
            "Tiempo de espera agotado"
        )
    ) as peticion:

        _, _, resultado = ejecutar_grafo()

        peticion.assert_called_once()

    comprobar_fallback(resultado)

    print("\n[OK] Fallback de servicios por timeout.")


def test_servicios_respuesta_invalida():
    """
    Comprueba una respuesta JSON válida,
    pero con un resultado de API no satisfactorio.
    """

    datos = {
        "success": False
    }

    respuesta = crear_respuesta_http(datos)

    with patch(
        "src.tools.http_client.requests.get",
        return_value=respuesta
    ):

        _, _, resultado = ejecutar_grafo()

    assert resultado["agente_actual"] == "servicios"
    assert resultado["estado_herramienta"] == "error"
    assert resultado["iteraciones"] == 2

    assert resultado["respuesta"] == (
        "La API no ha devuelto datos válidos."
    )

    assert not resultado.get("__interrupt__")

    print("\n[OK] Respuesta de API no válida controlada.")


def test_servicios_sin_resultados():
    """
    Comprueba una consulta sin coincidencias.
    """

    datos = {
        "success": True,
        "result": {
            "total": 0,
            "records": []
        }
    }

    respuesta = crear_respuesta_http(datos)

    with patch(
        "src.tools.http_client.requests.get",
        return_value=respuesta
    ):

        grafo, configuracion, resultado = ejecutar_grafo()

    assert resultado["agente_actual"] == "servicios"
    assert resultado["estado_herramienta"] == "ok"
    assert resultado["iteraciones"] == 2

    assert "No se han encontrado coincidencias" in (
        resultado["respuesta"]
    )

    assert "no significa necesariamente" in (
        resultado["respuesta"]
    )

    assert resultado.get("__interrupt__")

    resultado_final = grafo.invoke(
        Command(resume="aprobar"),
        config=configuracion
    )

    assert resultado_final["aprobado"] is True
    assert resultado_final["estado_revision"] == "aprobada"
    assert not resultado_final.get("__interrupt__")

    print("\n[OK] Consulta sin coincidencias controlada.")


def main():
    print("\n=== PRUEBAS DEL AGENTE DE SERVICIOS ===")

    test_servicios_correcto()
    test_servicios_fallback_conexion()
    test_servicios_fallback_timeout()
    test_servicios_respuesta_invalida()
    test_servicios_sin_resultados()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 5/5")


if __name__ == "__main__":
    main()
