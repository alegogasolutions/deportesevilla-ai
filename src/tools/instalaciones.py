
import json
import unicodedata
from urllib.parse import urlencode

from src.tools.http_client import consultar_api


RESOURCE_ID = "8e8e1b8f-6626-4a0b-93f8-9c99c4340797"

URL_BASE = (
    "https://www.juntadeandalucia.es/datosabiertos"
    "/portal/api/3/action/datastore_search"
)

FUENTE = "Censo de instalaciones deportivas de Andalucía"

MAX_REGISTROS = 100


def quitar_tildes(texto: str) -> str:
    """
    Elimina las tildes de un texto.
    """

    return "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caracter) != "Mn"
    )


def consultar_instalaciones(
    busqueda: str = "",
    limite: int = 20
) -> dict:
    """
    Consulta instalaciones deportivas de Sevilla capital.

    Agrupa los espacios deportivos por Código IDA
    y realiza una búsqueda alternativa sin tildes
    cuando no encuentra coincidencias.
    """

    if not isinstance(limite, int) or not 1 <= limite <= MAX_REGISTROS:
        return {
            "estado": "error",
            "instalaciones": [],
            "mensaje": "El límite debe estar entre 1 y 100."
        }

    busqueda = busqueda.strip()

    filtros = {
        "Provincia": "Sevilla",
        "Municipio": "Sevilla"
    }

    parametros = {
        "resource_id": RESOURCE_ID,
        "filters": json.dumps(filtros, ensure_ascii=False),
        "limit": limite,
        "sort": "_id asc"
    }

    variantes = [busqueda]

    busqueda_alternativa = quitar_tildes(busqueda)

    if busqueda_alternativa != busqueda:
        variantes.append(busqueda_alternativa)

    # Búsqueda original y alternativa
    for termino in variantes:

        if termino:
            parametros["q"] = termino

        url = f"{URL_BASE}?{urlencode(parametros)}"

        print(
            f"Instalaciones → Buscando: "
            f"{termino or 'Consulta general'}",
            flush=True
        )

        resultado = consultar_api(url, timeout=15)

        if resultado["estado"] != "ok":
            return {
                "estado": "fallback",
                "instalaciones": [],
                "mensaje": resultado.get(
                    "mensaje",
                    "Servicio externo no disponible."
                ),
                "fuente": FUENTE
            }

        datos = resultado["datos"]

        if not isinstance(datos, dict) or not datos.get("success"):
            return {
                "estado": "error",
                "instalaciones": [],
                "mensaje": "La API no ha devuelto datos válidos.",
                "fuente": FUENTE
            }

        contenido = datos.get("result", {})
        registros = contenido.get("records", [])

        if registros:
            break

    # Agrupar instalaciones por Código IDA
    instalaciones = {}

    for registro in registros:

        codigo = registro.get("Código IDA")

        clave = (
            codigo if codigo is not None
            else f"registro_{registro.get('_id')}"
        )

        if clave not in instalaciones:

            instalaciones[clave] = {
                "codigo_ida": codigo,
                "nombre": registro.get(
                    "Nombre de instalación"
                ) or "No disponible",
                "municipio": registro.get("Municipio"),
                "direccion": registro.get(
                    "Nombre vía"
                ) or "No disponible",
                "codigo_postal": registro.get("Código postal"),
                "espacios_deportivos": []
            }

        espacio = registro.get(
            "Espacio deportivo (texto libre)"
        )

        if espacio:
            espacios = instalaciones[clave]["espacios_deportivos"]

            if espacio not in espacios:
                espacios.append(espacio)

    listado = list(instalaciones.values())

    return {
        "estado": "ok",
        "instalaciones": listado,
        "total_registros": contenido.get("total"),
        "registros_recuperados": len(registros),
        "instalaciones_recuperadas": len(listado),
        "busqueda_original": busqueda,
        "busqueda_utilizada": termino,
        "fuente": FUENTE,
        "url_consulta": url
    }
