
def dividir_texto(texto, tamano=1000, solapamiento=200):
    if tamano <= 0 or not 0 <= solapamiento < tamano:
        raise ValueError("Tamaño o solapamiento no válido")

    fragmentos = []
    inicio = 0

    while inicio < len(texto):
        fin = min(inicio + tamano, len(texto))
        fragmento = texto[inicio:fin].strip()

        if fragmento:
            fragmentos.append(fragmento)

        if fin == len(texto):
            break

        inicio = fin - solapamiento

    return fragmentos


def crear_chunks(documentos):
    resultado = []

    for documento in documentos:
        fragmentos = dividir_texto(documento["texto"])

        for numero, texto in enumerate(fragmentos, start=1):
            resultado.append({
                "fuente": documento["fuente"],
                "pagina": documento["pagina"],
                "fragmento": numero,
                "texto": texto
            })

    return resultado
