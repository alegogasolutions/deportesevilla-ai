
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, MagicMock

from google.genai import errors

from src.gemini_client import MODELO_PRINCIPAL

from src.tools.vision import (
    analizar_imagen,
    FORMATOS_PERMITIDOS,
    MAX_BYTES
)


RUTA_IMAGEN = (
    Path(__file__).resolve().parent
    / "data"
    / "images"
    / "pista.jpeg"
)

PREGUNTA = (
    "¿Qué tipo de instalación deportiva aparece "
    "y qué elementos puedes identificar?"
)


def test_analisis_real():

    assert RUTA_IMAGEN.is_file(), (
        "No se encuentra la imagen de prueba."
    )

    resultado = analizar_imagen(
        ruta_imagen=str(RUTA_IMAGEN),
        pregunta=PREGUNTA
    )

    assert resultado["estado"] == "ok"
    assert isinstance(resultado["respuesta"], str)
    assert resultado["respuesta"].strip()

    print("[OK] Análisis multimodal real.")
    print("\nRespuesta:")
    print(resultado["respuesta"])


def test_imagen_inexistente():

    with TemporaryDirectory() as directorio:

        ruta = Path(directorio) / "inexistente.jpeg"

        with patch(
            "src.tools.vision.obtener_cliente"
        ) as cliente:

            resultado = analizar_imagen(
                str(ruta),
                PREGUNTA
            )

            cliente.assert_not_called()

    assert resultado["estado"] == "error"

    assert resultado["respuesta"] == (
        "No se encontró la imagen indicada."
    )

    print("[OK] Imagen inexistente controlada.")


def test_formato_no_permitido():

    with TemporaryDirectory() as directorio:

        ruta = Path(directorio) / "archivo.txt"

        ruta.write_text(
            "Archivo de prueba",
            encoding="utf-8"
        )

        with patch(
            "src.tools.vision.obtener_cliente"
        ) as cliente:

            resultado = analizar_imagen(
                str(ruta),
                PREGUNTA
            )

            cliente.assert_not_called()

    assert resultado["estado"] == "error"

    assert resultado["respuesta"] == (
        "Formato no permitido. Usa JPG, PNG o WEBP."
    )

    print("[OK] Formato no permitido rechazado.")


def test_imagen_demasiado_grande():

    with TemporaryDirectory() as directorio:

        ruta = Path(directorio) / "grande.jpeg"

        with ruta.open("wb") as archivo:

            archivo.truncate(MAX_BYTES + 1)

        with patch(
            "src.tools.vision.obtener_cliente"
        ) as cliente:

            resultado = analizar_imagen(
                str(ruta),
                PREGUNTA
            )

            cliente.assert_not_called()

    assert resultado["estado"] == "error"

    assert resultado["respuesta"] == (
        "La imagen supera el límite de 10 MB."
    )

    print("[OK] Límite de tamaño controlado.")


def test_pregunta_vacia():

    with patch(
        "src.tools.vision.obtener_cliente"
    ) as cliente:

        resultado = analizar_imagen(
            str(RUTA_IMAGEN),
            ""
        )

        cliente.assert_not_called()

    assert resultado["estado"] == "error"

    assert resultado["respuesta"] == (
        "Debes indicar una pregunta sobre la imagen."
    )

    print("[OK] Pregunta vacía controlada.")


def test_pregunta_espacios():

    with patch(
        "src.tools.vision.obtener_cliente"
    ) as cliente:

        resultado = analizar_imagen(
            str(RUTA_IMAGEN),
            "   "
        )

        cliente.assert_not_called()

    assert resultado["estado"] == "error"

    assert resultado["respuesta"] == (
        "Debes indicar una pregunta sobre la imagen."
    )

    print("[OK] Pregunta con espacios controlada.")


def test_error_lectura():

    with patch(
        "src.tools.vision.Path.read_bytes",
        side_effect=OSError("Error de lectura simulado")
    ), patch(
        "src.tools.vision.obtener_cliente"
    ) as cliente:

        resultado = analizar_imagen(
            str(RUTA_IMAGEN),
            PREGUNTA
        )

        cliente.assert_not_called()

    assert resultado["estado"] == "error"

    assert resultado["respuesta"] == (
        "No se pudo leer la imagen."
    )

    print("[OK] Error de lectura controlado.")


def test_generacion_multimodal():

    cliente = MagicMock()

    respuesta_simulada = (
        "La imagen muestra una instalación deportiva."
    )

    cliente.models.generate_content.return_value.text = (
        respuesta_simulada
    )

    with patch(
        "src.tools.vision.obtener_cliente",
        return_value=cliente
    ):

        resultado = analizar_imagen(
            str(RUTA_IMAGEN),
            PREGUNTA
        )

    assert resultado["estado"] == "ok"

    assert resultado["respuesta"] == respuesta_simulada

    cliente.models.generate_content.assert_called_once()

    print("[OK] Generación multimodal controlada.")


def test_configuracion_multimodal():

    cliente = MagicMock()

    cliente.models.generate_content.return_value.text = (
        "Descripción simulada"
    )

    with patch(
        "src.tools.vision.obtener_cliente",
        return_value=cliente
    ):

        analizar_imagen(
            str(RUTA_IMAGEN),
            PREGUNTA
        )

    argumentos = (
        cliente.models.generate_content.call_args.kwargs
    )

    assert argumentos["model"] == MODELO_PRINCIPAL

    configuracion = argumentos["config"]

    assert configuracion.temperature == 0.2
    assert configuracion.max_output_tokens == 600

    contenido = argumentos["contents"]

    assert len(contenido) == 2

    # Primera parte: instrucciones y pregunta.

    assert PREGUNTA in contenido[0].text

    assert "Responde en español" in contenido[0].text

    assert "No identifiques personas" in contenido[0].text

    assert (
        "No inventes información"
        in contenido[0].text
    )

    assert (
        "No afirmes que una instalación es segura"
        in contenido[0].text
    )

    # Segunda parte: imagen real en formato binario.

    assert contenido[1].inline_data.mime_type == (
        "image/jpeg"
    )

    assert contenido[1].inline_data.data == (
        RUTA_IMAGEN.read_bytes()
    )

    print("[OK] Configuración y contenido multimodal.")


def test_respuesta_sin_contenido():

    cliente = MagicMock()

    with patch(
        "src.tools.vision.obtener_cliente",
        return_value=cliente
    ):

        for contenido in [None, ""]:

            cliente.models.generate_content.return_value.text = (
                contenido
            )

            resultado = analizar_imagen(
                str(RUTA_IMAGEN),
                PREGUNTA
            )

            assert resultado["estado"] == "sin_respuesta"

            assert resultado["respuesta"] == (
                "No se pudo obtener una descripción."
            )

    print("[OK] Respuesta multimodal vacía controlada.")


def test_error_permanente():

    cliente = MagicMock()

    error_simulado = errors.ClientError(
        400,
        {
            "error": {
                "code": 400,
                "message": "Solicitud incorrecta",
                "status": "INVALID_ARGUMENT"
            }
        }
    )

    cliente.models.generate_content.side_effect = (
        error_simulado
    )

    with patch(
        "src.tools.vision.obtener_cliente",
        return_value=cliente
    ), patch(
        "src.tools.vision.time.sleep"
    ) as espera:

        resultado = analizar_imagen(
            str(RUTA_IMAGEN),
            PREGUNTA
        )

        espera.assert_not_called()

    assert resultado["estado"] == "error"

    assert resultado["respuesta"] == (
        "No se pudo realizar el análisis "
        "de la imagen. Código: 400."
    )

    cliente.models.generate_content.assert_called_once()

    print("[OK] Error permanente sin reintentos.")


def test_formatos_admitidos():

    assert FORMATOS_PERMITIDOS == {
        ".jpg",
        ".jpeg",
        ".png",
        ".webp"
    }

    assert MAX_BYTES == 10 * 1024 * 1024

    formatos = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp"
    }

    cliente = MagicMock()

    cliente.models.generate_content.return_value.text = (
        "Descripción simulada"
    )

    with TemporaryDirectory() as directorio:

        with patch(
            "src.tools.vision.obtener_cliente",
            return_value=cliente
        ):

            for extension, mime in formatos.items():

                ruta = (
                    Path(directorio)
                    / f"prueba{extension}"
                )

                ruta.write_bytes(b"contenido simulado")

                resultado = analizar_imagen(
                    str(ruta),
                    PREGUNTA
                )

                assert resultado["estado"] == "ok"

                argumentos = (
                    cliente.models.generate_content
                    .call_args.kwargs
                )

                imagen = argumentos["contents"][1]

                assert imagen.inline_data.mime_type == mime

    assert cliente.models.generate_content.call_count == 4

    print("[OK] Extensiones y tipos MIME admitidos.")


def main():

    print("\n=== PRUEBAS DE VISIÓN MULTIMODAL ===\n")

    test_analisis_real()
    test_imagen_inexistente()
    test_formato_no_permitido()
    test_imagen_demasiado_grande()
    test_pregunta_vacia()
    test_pregunta_espacios()
    test_error_lectura()
    test_generacion_multimodal()
    test_configuracion_multimodal()
    test_respuesta_sin_contenido()
    test_error_permanente()
    test_formatos_admitidos()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 12/12")


if __name__ == "__main__":
    main()
