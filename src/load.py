
from pathlib import Path
from pathlib import Path
from pypdf import PdfReader


def cargar_pdfs(carpeta="data/raw"):
    """
    Lee todos los PDF de una carpeta.

    Devuelve una lista de diccionarios con:
    - fuente
    - pagina
    - texto
    """

    documentos = []
    ruta = Path(carpeta)

    archivos_pdf = sorted(ruta.glob("*.pdf"))

    print(f"PDF encontrados: {len(archivos_pdf)}")

    for archivo in archivos_pdf:
        print(f"Leyendo: {archivo.name}")

        lector = PdfReader(str(archivo))

        for numero, pagina in enumerate(
            lector.pages, start=1
        ):
            texto = pagina.extract_text() or ""

            if not texto.strip():
                continue

            documentos.append({
                "fuente": archivo.name,
                "pagina": numero,
                "texto": texto.strip()
            })

    return documentos


def cargar_markdown(carpeta="data/raw"):
    """Lee los archivos Markdown de la carpeta."""
    documentos = []

    for ruta in Path(carpeta).glob("*.md"):
        texto = ruta.read_text(encoding="utf-8").strip()

        if texto:
            documentos.append({
                "fuente": ruta.name,
                "pagina": 1,
                "texto": texto
            })

    return documentos


if __name__ == "__main__":
    documentos = cargar_pdfs()

    print(
        f"\nPáginas con texto: {len(documentos)}"
    )
