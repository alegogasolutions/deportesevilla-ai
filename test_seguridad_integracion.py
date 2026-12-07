
import pytest

from unittest.mock import Mock, patch

from src.seguridad import (
    ejecutar_herramienta,
    HerramientaNoAutorizada
)

from src.graph import crear_grafo


def test_ejecucion_herramienta_autorizada():

    herramienta = Mock(
        return_value={"estado": "ok"}
    )

    resultado = ejecutar_herramienta(
        "documental",
        "consultar_documentos",
        herramienta,
        "Consulta de prueba"
    )

    assert resultado == {"estado": "ok"}

    herramienta.assert_called_once_with(
        "Consulta de prueba"
    )


@pytest.mark.parametrize(
    "agente, nombre_herramienta",
    [
        ("documental", "analizar_imagen"),
        ("servicios", "consultar_documentos"),
        ("supervisor", "consultar_instalaciones"),
        ("desconocido", "consultar_documentos"),
        ("documental", "herramienta_inexistente")
    ]
)
def test_bloqueo_antes_de_ejecutar(
    agente,
    nombre_herramienta
):

    herramienta = Mock()

    with pytest.raises(HerramientaNoAutorizada):

        ejecutar_herramienta(
            agente,
            nombre_herramienta,
            herramienta
        )

    herramienta.assert_not_called()


def test_bloqueo_integrado_grafo():

    grafo = crear_grafo()

    estado = {
        "pregunta": "¿Qué establece el reglamento?",
        "agente_actual": "ninguno",
        "respuesta": "",
        "fuentes": [],
        "estado_herramienta": "",
        "iteraciones": 0
    }

    configuracion = {
        "configurable": {
            "thread_id": "prueba_seguridad"
        },
        "recursion_limit": 10
    }

    with patch(
        "src.seguridad.herramienta_permitida",
        return_value=False
    ):

        with patch(
            "src.graph.consultar_documentos"
        ) as herramienta:

            resultado = grafo.invoke(
                estado,
                configuracion
            )

            herramienta.assert_not_called()

    assert (
        resultado["estado_herramienta"]
        == "herramienta_no_autorizada"
    )

    assert resultado["fuentes"] == []

    assert "__interrupt__" not in resultado
