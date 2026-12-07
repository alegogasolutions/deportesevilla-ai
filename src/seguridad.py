
from types import MappingProxyType


# Herramientas autorizadas para cada agente.
HERRAMIENTAS_PERMITIDAS = MappingProxyType({
    "supervisor": frozenset({
        "extraer_parametros_presupuesto"
    }),

    "documental": frozenset({
        "consultar_documentos",
        "consultar_tarifa_padel"
    }),

    "servicios": frozenset({
        "consultar_instalaciones",
        "calcular_presupuesto_padel",
        "analizar_imagen"
    })
})


class HerramientaNoAutorizada(PermissionError):
    """Excepción de seguridad para herramientas no permitidas."""


def herramienta_permitida(
    agente: str,
    herramienta: str
) -> bool:
    """Comprueba si un agente puede utilizar una herramienta."""

    permitidas = HERRAMIENTAS_PERMITIDAS.get(
        agente,
        frozenset()
    )

    return herramienta in permitidas


def validar_herramienta(
    agente: str,
    herramienta: str
) -> None:
    """Bloquea herramientas que no estén autorizadas."""

    if not herramienta_permitida(agente, herramienta):

        print(
            f"Seguridad → BLOQUEADO: "
            f"{agente} / {herramienta}"
        )

        raise HerramientaNoAutorizada(
            f"El agente '{agente}' no está autorizado "
            f"para ejecutar '{herramienta}'."
        )

    print(
        f"Seguridad → AUTORIZADO: "
        f"{agente} / {herramienta}"
    )


def ejecutar_herramienta(
    agente: str,
    nombre_herramienta: str,
    herramienta,
    *args,
    **kwargs
):
    """Valida los permisos antes de ejecutar una herramienta."""

    validar_herramienta(
        agente,
        nombre_herramienta
    )

    return herramienta(*args, **kwargs)
