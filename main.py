
import sys

from src.load import cargar_pdfs, cargar_markdown
from src.chunk import crear_chunks
from src.index import obtener_coleccion, indexar_documentos
from src.retrieve import buscar_documentos
from src.generate import generar_respuesta


def preparar_base_datos():
    """Prepara ChromaDB si todavía está vacía."""
    coleccion = obtener_coleccion()

    if coleccion.count() > 0:
        print(
            f"Base de datos preparada: "
            f"{coleccion.count()} fragmentos"
        )
        return

    actualizar_base_datos()


def actualizar_base_datos():
    """Indexa los documentos PDF y Markdown."""
    print("Actualizando base de datos...")

    documentos_pdf = cargar_pdfs()
    documentos_md = cargar_markdown()

    documentos = documentos_pdf + documentos_md

    chunks = crear_chunks(documentos)

    total = indexar_documentos(chunks)

    print(f"Fragmentos almacenados: {total}")


def main():
    print("=== DeporteSevilla AI ===")

    # Si ejecutamos 'python main.py indexar',
    # actualizamos la base de datos y terminamos.
    if len(sys.argv) > 1 and sys.argv[1] == "indexar":
        actualizar_base_datos()
        return

    # Si ejecutamos 'python main.py',
    # iniciamos el asistente.
    preparar_base_datos()

    while True:
        pregunta = input(
            "\nEscribe tu pregunta (o 'salir'): "
        ).strip()

        if pregunta.lower() == "salir":
            print("Hasta pronto.")
            break

        if not pregunta:
            continue

        documentos = buscar_documentos(pregunta)

        if not documentos:
            print("No se encontró información.")
            continue

        try:
            respuesta = generar_respuesta(
                pregunta,
                documentos
            )

            print("\n=== RESPUESTA ===")
            print(respuesta)

            print("\n=== FUENTES RECUPERADAS ===")

            fuentes = {
                (doc["fuente"], doc["pagina"])
                for doc in documentos
            }

            for fuente, pagina in sorted(fuentes):
                print(f"- {fuente}, página {pagina}")

        except Exception as error:
            print(f"Error al generar respuesta: {error}")


if __name__ == "__main__":
    main()
