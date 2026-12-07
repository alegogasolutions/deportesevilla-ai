
import re
import unicodedata

from src.index import obtener_coleccion


def normalizar(texto):
    texto = "".join(
        caracter
        for caracter in unicodedata.normalize(
            "NFD", texto.lower()
        )
        if unicodedata.category(caracter) != "Mn"
    )

    return " ".join(texto.split())


def obtener_fragmentos():
    coleccion = obtener_coleccion()

    resultados = coleccion.get(
        include=["documents", "metadatas"]
    )

    return list(zip(
        resultados["documents"],
        resultados["metadatas"]
    ))


def test_coleccion_disponible():
    coleccion = obtener_coleccion()

    assert coleccion is not None
    assert coleccion.count() > 0

    print("[OK] Colección ChromaDB disponible.")
    print("Total de fragmentos:", coleccion.count())


def test_fragmentos_no_vacios():
    fragmentos = obtener_fragmentos()

    assert len(fragmentos) > 0

    for texto, metadata in fragmentos:
        assert isinstance(texto, str)
        assert texto.strip()

    print("[OK] Fragmentos documentales no vacíos.")


def test_metadatos():
    fragmentos = obtener_fragmentos()

    assert fragmentos

    for texto, metadata in fragmentos:

        assert isinstance(metadata, dict)
        assert "fuente" in metadata
        assert "pagina" in metadata
        assert metadata["fuente"]

    print("[OK] Metadatos de procedencia disponibles.")


def test_documentos_indexados():
    fragmentos = obtener_fragmentos()

    fuentes = {
        metadata["fuente"]
        for texto, metadata in fragmentos
    }

    assert "ordenanza_precios.pdf" in fuentes
    assert "reglamento_imd.pdf" in fuentes
    assert "informacion_proyecto.md" in fuentes

    print("[OK] Los tres documentos están indexados.")


def test_formatos_documentales():
    fragmentos = obtener_fragmentos()

    fuentes = {
        metadata["fuente"]
        for texto, metadata in fragmentos
    }

    assert any(
        fuente.endswith(".pdf")
        for fuente in fuentes
    )

    assert any(
        fuente.endswith(".md")
        for fuente in fuentes
    )

    print("[OK] Indexación de formatos PDF y Markdown.")


def test_tarifa_as6_indexada():
    fragmentos = obtener_fragmentos()

    patron = (
        r"\bas6\s+pistas de padel\s*"
        r"\(minimo\s+1\s+hora\s+alquiler\)"
        r"\s+30\s*[’'′]\s+"
        r"2,50\s+2,50\s+1,50\s+1,50"
    )

    encontrados = []

    for texto, metadata in fragmentos:

        if metadata["fuente"] != "ordenanza_precios.pdf":
            continue

        if metadata["pagina"] != 10:
            continue

        if re.search(patron, normalizar(texto)):
            encontrados.append(texto)

    assert encontrados, (
        "La tarifa AS6 completa no está disponible "
        "en los fragmentos indexados de la página 10."
    )

    print("[OK] Tarifa AS6 completa en ChromaDB.")


def test_limite_reserva_indexado():
    fragmentos = obtener_fragmentos()

    encontrados = []

    for texto, metadata in fragmentos:

        if metadata["fuente"] != "reglamento_imd.pdf":
            continue

        if metadata["pagina"] != 19:
            continue

        if "dos horas consecutivas" in normalizar(texto):
            encontrados.append(texto)

    assert encontrados, (
        "No se ha encontrado el límite de reserva "
        "en los fragmentos indexados."
    )

    print("[OK] Límite de reserva indexado.")


def main():
    print("\n=== PRUEBAS DEL ÍNDICE DOCUMENTAL ===\n")

    test_coleccion_disponible()
    test_fragmentos_no_vacios()
    test_metadatos()
    test_documentos_indexados()
    test_formatos_documentales()
    test_tarifa_as6_indexada()
    test_limite_reserva_indexado()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 7/7")


if __name__ == "__main__":
    main()
