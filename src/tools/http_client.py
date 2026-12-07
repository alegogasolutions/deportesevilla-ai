
import requests


def consultar_api(url: str, timeout: int = 8) -> dict:
    """
    Consulta un servicio HTTP que devuelve JSON.

    Si el servicio falla, devuelve un resultado
    controlado mediante fallback.
    """

    try:
        respuesta = requests.get(
            url,
            timeout=timeout
        )

        respuesta.raise_for_status()

        return {
            "estado": "ok",
            "datos": respuesta.json(),
            "origen": "api"
        }

    except (requests.RequestException, ValueError) as error:
        print(f"Error HTTP: {error}")

        return {
            "estado": "fallback",
            "datos": None,
            "origen": "respaldo",
            "mensaje": (
                "No se ha podido consultar el servicio "
                "externo en este momento."
            )
        }
