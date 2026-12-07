
from functools import lru_cache
from sentence_transformers import SentenceTransformer


MODELO_EMBEDDINGS = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


@lru_cache(maxsize=1)
def obtener_modelo():
    """
    Carga el modelo una sola vez y lo reutiliza.
    """
    return SentenceTransformer(MODELO_EMBEDDINGS)


def generar_embeddings(textos):
    """
    Convierte una lista de textos en vectores numéricos.
    """
    if not textos:
        return []

    modelo = obtener_modelo()

    vectores = modelo.encode(
        textos,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return vectores.tolist()
