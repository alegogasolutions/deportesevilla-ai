
import pytest

from src.seguridad import (
    HERRAMIENTAS_PERMITIDAS,
    HerramientaNoAutorizada,
    herramienta_permitida,
    validar_herramienta
)


@pytest.mark.parametrize(
    "agente, herramienta",
    [
        ("supervisor", "extraer_parametros_presupuesto"),
        ("documental", "consultar_documentos"),
        ("documental", "consultar_tarifa_padel"),
        ("servicios", "consultar_instalaciones"),
        ("servicios", "calcular_presupuesto_padel"),
        ("servicios", "analizar_imagen")
    ]
)
def test_herramientas_autorizadas(agente, herramienta):

    assert herramienta_permitida(agente, herramienta) is True
    assert validar_herramienta(agente, herramienta) is None


@pytest.mark.parametrize(
    "agente, herramienta",
    [
        ("supervisor", "consultar_documentos"),
        ("supervisor", "analizar_imagen"),
        ("documental", "consultar_instalaciones"),
        ("documental", "calcular_presupuesto_padel"),
        ("documental", "analizar_imagen"),
        ("servicios", "consultar_documentos"),
        ("servicios", "consultar_tarifa_padel")
    ]
)
def test_herramientas_no_autorizadas(agente, herramienta):

    assert herramienta_permitida(agente, herramienta) is False

    with pytest.raises(HerramientaNoAutorizada):
        validar_herramienta(agente, herramienta)


def test_agente_desconocido():

    assert herramienta_permitida(
        "desconocido",
        "consultar_documentos"
    ) is False

    with pytest.raises(HerramientaNoAutorizada):
        validar_herramienta(
            "desconocido",
            "consultar_documentos"
        )


def test_herramienta_desconocida():

    assert herramienta_permitida(
        "documental",
        "herramienta_inexistente"
    ) is False

    with pytest.raises(HerramientaNoAutorizada):
        validar_herramienta(
            "documental",
            "herramienta_inexistente"
        )


def test_allowlist_inmutable():

    with pytest.raises(TypeError):
        HERRAMIENTAS_PERMITIDAS["nuevo_agente"] = frozenset()


def test_permisos_inmutables():

    with pytest.raises(AttributeError):
        HERRAMIENTAS_PERMITIDAS["documental"].add(
            "analizar_imagen"
        )

import pytest

from src.seguridad import (
    HERRAMIENTAS_PERMITIDAS,
    HerramientaNoAutorizada,
    herramienta_permitida,
    validar_herramienta
)


@pytest.mark.parametrize(
    "agente, herramienta",
    [
        ("supervisor", "extraer_parametros_presupuesto"),
        ("documental", "consultar_documentos"),
        ("documental", "consultar_tarifa_padel"),
        ("servicios", "consultar_instalaciones"),
        ("servicios", "calcular_presupuesto_padel"),
        ("servicios", "analizar_imagen")
    ]
)
def test_herramientas_autorizadas(agente, herramienta):

    assert herramienta_permitida(agente, herramienta) is True
    assert validar_herramienta(agente, herramienta) is None


@pytest.mark.parametrize(
    "agente, herramienta",
    [
        ("supervisor", "consultar_documentos"),
        ("supervisor", "analizar_imagen"),
        ("documental", "consultar_instalaciones"),
        ("documental", "calcular_presupuesto_padel"),
        ("documental", "analizar_imagen"),
        ("servicios", "consultar_documentos"),
        ("servicios", "consultar_tarifa_padel")
    ]
)
def test_herramientas_no_autorizadas(agente, herramienta):

    assert herramienta_permitida(agente, herramienta) is False

    with pytest.raises(HerramientaNoAutorizada):
        validar_herramienta(agente, herramienta)


def test_agente_desconocido():

    assert herramienta_permitida(
        "desconocido",
        "consultar_documentos"
    ) is False

    with pytest.raises(HerramientaNoAutorizada):
        validar_herramienta(
            "desconocido",
            "consultar_documentos"
        )


def test_herramienta_desconocida():

    assert herramienta_permitida(
        "documental",
        "herramienta_inexistente"
    ) is False

    with pytest.raises(HerramientaNoAutorizada):
        validar_herramienta(
            "documental",
            "herramienta_inexistente"
        )


def test_allowlist_inmutable():

    with pytest.raises(TypeError):
        HERRAMIENTAS_PERMITIDAS["nuevo_agente"] = frozenset()


def test_permisos_inmutables():

    with pytest.raises(AttributeError):
        HERRAMIENTAS_PERMITIDAS["documental"].add(
            "analizar_imagen"
        )
