
from pathlib import Path
import time

from google.genai import types, errors

from src.gemini_client import (
    obtener_cliente,
    MODELOS,
    MAX_INTENTOS,
    ESPERA_REINTENTO,
    ERRORES_TEMPORALES
)


# Correspondencia explícita entre extensiones
# y tipos MIME admitidos.

TIPOS_MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp"
}

FORMATOS_PERMITIDOS = set(TIPOS_MIME)

MAX_BYTES = 10 * 1024 * 1024


def analizar_imagen(ruta_imagen: str, pregunta: str) -> dict:
    """
    Analiza una imagen local mediante Gemini.

    Utiliza reintentos limitados y un modelo alternativo.
    No identifica personas ni verifica el estado técnico
    o la seguridad de una instalación.
    """

    ruta = Path(ruta_imagen)

    # Validaciones de entrada

    if not ruta.is_file():
        return {
            "estado": "error",
            "respuesta": "No se encontró la imagen indicada."
        }

    extension = ruta.suffix.lower()

    if extension not in FORMATOS_PERMITIDOS:
        return {
            "estado": "error",
            "respuesta": "Formato no permitido. Usa JPG, PNG o WEBP."
        }

    if ruta.stat().st_size > MAX_BYTES:
        return {
            "estado": "error",
            "respuesta": "La imagen supera el límite de 10 MB."
        }

    if not pregunta.strip():
        return {
            "estado": "error",
            "respuesta": "Debes indicar una pregunta sobre la imagen."
        }

    # Obtener el tipo MIME de forma determinista.

    tipo_mime = TIPOS_MIME[extension]

    # Preparar el contenido multimodal

    try:
        contenido = [
            types.Part.from_text(
                text=(
                    "Analiza esta imagen de forma descriptiva. "
                    "Responde en español. "
                    "No inventes información que no sea visible. "
                    "No identifiques personas. "
                    "No afirmes que una instalación es segura "
                    "o cumple la normativa basándote solo "
                    "en la fotografía. "
                    f"Pregunta: {pregunta}"
                )
            ),
            types.Part.from_bytes(
                data=ruta.read_bytes(),
                mime_type=tipo_mime
            )
        ]

    except OSError:
        return {
            "estado": "error",
            "respuesta": "No se pudo leer la imagen."
        }

    cliente = obtener_cliente()

    # Reintentos y fallback automático

    for modelo in MODELOS:

        for intento in range(1, MAX_INTENTOS + 1):

            print(
                f"Visión → Modelo: {modelo} | "
                f"Intento: {intento}/{MAX_INTENTOS}",
                flush=True
            )

            try:
                respuesta = cliente.models.generate_content(
                    model=modelo,
                    contents=contenido,
                    config=types.GenerateContentConfig(
                        temperature=0.2,
                        max_output_tokens=600
                    )
                )

                if not respuesta.text:
                    return {
                        "estado": "sin_respuesta",
                        "respuesta": (
                            "No se pudo obtener una descripción."
                        )
                    }

                print(
                    f"Visión → Respuesta recibida de {modelo}.",
                    flush=True
                )

                return {
                    "estado": "ok",
                    "respuesta": respuesta.text
                }

            except errors.APIError as error:

                print(
                    f"Visión → Error en {modelo}: {error.code}",
                    flush=True
                )

                if error.code not in ERRORES_TEMPORALES:
                    return {
                        "estado": "error",
                        "respuesta": (
                            "No se pudo realizar el análisis "
                            f"de la imagen. Código: {error.code}."
                        )
                    }

                if intento < MAX_INTENTOS:
                    time.sleep(ESPERA_REINTENTO)

        print(
            f"Visión → Intentos agotados para {modelo}.",
            flush=True
        )

    return {
        "estado": "servicio_no_disponible",
        "respuesta": (
            "El servicio de análisis de imágenes "
            "no está disponible temporalmente."
        )
    }
