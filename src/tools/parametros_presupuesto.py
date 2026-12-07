
import re
import unicodedata


def normalizar_texto(texto: str) -> str:
    return "".join(
        caracter
        for caracter in unicodedata.normalize(
            "NFD", texto.lower()
        )
        if unicodedata.category(caracter) != "Mn"
    )


def extraer_parametros_presupuesto(pregunta: str) -> dict:
    """
    Extrae los parámetros necesarios para calcular
    un presupuesto de alquiler de pádel.
    """

    texto = normalizar_texto(pregunta)

    if not re.search(r"\bpadel\b", texto):
        return {
            "estado": "error",
            "mensaje": (
                "Actualmente solo se pueden calcular "
                "presupuestos de alquiler de pádel."
            )
        }

    if re.search(r"\b(formativo|formacion|clases|curso)\b", texto):
        return {
            "estado": "error",
            "mensaje": (
                "El presupuesto de uso formativo "
                "todavía no está disponible."
            )
        }

    horas = re.findall(
        r"\b(\d+(?:[.,]\d+)?)\s*horas?\b",
        texto
    )

    minutos = re.findall(
        r"\b(\d+)\s*minutos?\b",
        texto
    )

    if len(horas) > 1 or len(minutos) > 1:
        return {
            "estado": "error",
            "mensaje": "Indica una única duración de alquiler."
        }

    if not horas and not minutos:
        return {
            "estado": "error",
            "mensaje": (
                "Indica la duración del alquiler "
                "en horas o minutos mediante números."
            )
        }

    duracion = 0

    if horas:
        duracion += float(
            horas[0].replace(",", ".")
        ) * 60

    if minutos:
        duracion += int(minutos[0])

    if duracion <= 0 or duracion % 1 != 0:
        return {
            "estado": "error",
            "mensaje": "La duración indicada no es válida."
        }

    # Identificar modalidad.
    entrenamiento = bool(
        re.search(r"\bentrenamiento\b", texto)
    )

    competicion = bool(
        re.search(r"\bcompeticion\b", texto)
    )

    if entrenamiento and competicion:
        return {
            "estado": "error",
            "mensaje": "Indica una única modalidad."
        }

    modalidad = (
        "competicion"
        if competicion
        else "entrenamiento"
    )

    # Identificar iluminación.
    con_luz = bool(
        re.search(
            r"\bcon\s+(?:luz|iluminacion)\b",
            texto
        )
    )

    sin_luz = bool(
        re.search(
            r"\bsin\s+(?:luz|iluminacion)\b",
            texto
        )
    )

    if con_luz == sin_luz:
        return {
            "estado": "error",
            "mensaje": (
                "Indica si deseas el alquiler "
                "con luz o sin luz."
            )
        }

    return {
        "estado": "ok",
        "deporte": "padel",
        "duracion_minutos": int(duracion),
        "modalidad": modalidad,
        "iluminacion": con_luz
    }
