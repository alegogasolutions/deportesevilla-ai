
from pathlib import Path
from pypdf import PdfReader

# Carpeta donde están los PDF
carpeta = Path("data/raw")

# Buscar documentos PDF
archivos_pdf = sorted(carpeta.glob("*.pdf"))

documentos = []

print(f"PDF encontrados: {len(archivos_pdf)}")

for archivo in archivos_pdf:
    print(f"\nLeyendo: {archivo.name}")

    lector = PdfReader(str(archivo))

    for numero_pagina, pagina in enumerate(lector.pages, start=1):
        texto = pagina.extract_text() or ""

        if texto.strip():
            documentos.append({
                "fuente": archivo.name,
                "pagina": numero_pagina,
                "texto": texto.strip()
            })

    print(f"Páginas del PDF: {len(lector.pages)}")

print(f"\nTotal de páginas con texto: {len(documentos)}")

if documentos:
    print("\nEjemplo de página procesada:")
    print("Fuente:", documentos[0]["fuente"])
    print("Página:", documentos[0]["pagina"])
    print("Texto:", documentos[0]["texto"][:200])
