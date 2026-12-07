
import re
import unicodedata
from pathlib import Path

from pypdf import PdfReader


RAIZ_PROYECTO = Path(__file__).resolve().parent

RUTA_ORDENANZA = (
    RAIZ_PROYECTO / "data" / "raw" / "ordenanza_precios.pdf"
)

RUTA_REGLAMENTO = (
    RAIZ_PROYECTO / "data" / "raw" / "reglamento_imd.pdf"
)


def normalizar(texto):
    texto = "".join(
        caracter
        for caracter in unicodedata.normalize(
            "NFD", texto.lower()
        )
        if unicodedata.category(caracter) != "Mn"
    )

    return " ".join(texto.split())


def leer_pagina(ruta, numero):
    lector = PdfReader(ruta)

    return lector.pages[numero - 1].extract_text() or ""


def test_existencia_documentos():
    assert RUTA_ORDENANZA.is_file()
    assert RUTA_REGLAMENTO.is_file()

    print("[OK] Documentos PDF disponibles.")


def test_numero_paginas():
    ordenanza = PdfReader(RUTA_ORDENANZA)
    reglamento = PdfReader(RUTA_REGLAMENTO)

    assert len(ordenanza.pages) == 21
    assert len(reglamento.pages) == 32

    print("[OK] Número de páginas correcto.")


def test_extraccion_texto():
    texto = leer_pagina(RUTA_ORDENANZA, 10)

    assert texto.strip()
    assert "padel" in normalizar(texto)

    print("[OK] Extracción de texto del PDF.")


def test_codigo_tarifa_as6():
    texto = normalizar(
        leer_pagina(RUTA_ORDENANZA, 10)
    )

    assert re.search(
        r"\bas6\s+pistas de padel\b",
        texto
    )

    print("[OK] Tarifa AS6 localizada en la página 10.")


def test_importes_tarifa_as6():
    texto = normalizar(
        leer_pagina(RUTA_ORDENANZA, 10)
    )

    patron = (
        r"\bas6\s+pistas de padel\s*"
        r"\(minimo\s+1\s+hora\s+alquiler\)"
        r"\s+30\s*[’'′]\s+"
        r"2,50\s+2,50\s+1,50\s+1,50"
    )

    assert re.search(patron, texto), (
        "No se ha encontrado la fila completa "
        "de la tarifa AS6 con los importes esperados."
    )

    print("[OK] Importes y unidad de facturación AS6.")


def test_limite_reserva():
    texto = normalizar(
        leer_pagina(RUTA_REGLAMENTO, 19)
    )

    assert "dos horas consecutivas" in texto

    print("[OK] Límite de reserva localizado en el reglamento.")


def main():
    print("\n=== PRUEBAS DE DOCUMENTOS PDF ===\n")

    test_existencia_documentos()
    test_numero_paginas()
    test_extraccion_texto()
    test_codigo_tarifa_as6()
    test_importes_tarifa_as6()
    test_limite_reserva()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 6/6")


if __name__ == "__main__":
    main()
