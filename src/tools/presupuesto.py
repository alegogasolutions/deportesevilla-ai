
from decimal import Decimal

from src.tools.calculadora import calcular_presupuesto


def calcular_presupuesto_padel(
    tarifa: dict,
    minutos: int,
    modalidad: str = "entrenamiento",
    iluminacion: bool = False
) -> dict:
    """
    Calcula un presupuesto utilizando una tarifa
    recuperada de los documentos.
    """

    if tarifa.get("estado") != "ok":
        return {
            "estado": "error",
            "mensaje": "No hay una tarifa válida."
        }

    if tarifa.get("codigo") != "AS6":
        return {
            "estado": "error",
            "mensaje": "La tarifa no corresponde a AS6."
        }

    if isinstance(minutos, bool) or not isinstance(minutos, int):
        return {
            "estado": "error",
            "mensaje": "La duración debe ser un número entero."
        }

    if modalidad not in ("entrenamiento", "competicion"):
        return {
            "estado": "error",
            "mensaje": "Modalidad no válida."
        }

    if not isinstance(iluminacion, bool):
        return {
            "estado": "error",
            "mensaje": "La iluminación debe ser True o False."
        }

    unidad = tarifa["unidad_minutos"]
    minimo = tarifa["minimo_minutos"]

    if unidad <= 0 or minimo <= 0:
        return {
            "estado": "error",
            "mensaje": "Las unidades de la tarifa no son válidas."
        }

    if minutos < minimo:
        return {
            "estado": "error",
            "mensaje": (
                f"El alquiler mínimo es de {minimo} minutos."
            )
        }

    if minutos > 120:
        return {
            "estado": "error",
            "mensaje": (
                "Las reservas no pueden exceder de "
                "dos horas consecutivas por persona usuaria."
            )
        }

    if minutos % unidad != 0:
        return {
            "estado": "error",
            "mensaje": (
                f"La duración debe ser múltiplo de "
                f"{unidad} minutos."
            )
        }

    bloques = minutos // unidad

    precio_base = Decimal(
        tarifa[f"precio_{modalidad}"]
    )

    suplemento = Decimal("0.00")

    if iluminacion:
        suplemento = Decimal(
            tarifa[f"luz_{modalidad}"]
        )

    precio_unitario = precio_base + suplemento

    resultado = calcular_presupuesto(
        precio_unitario=str(precio_unitario),
        cantidad=bloques
    )

    if resultado["estado"] != "ok":
        return resultado

    return {
        "estado": "ok",
        "codigo_tarifa": tarifa["codigo"],
        "deporte": tarifa["deporte"],
        "modalidad": modalidad,
        "duracion_minutos": minutos,
        "unidad_minutos": unidad,
        "bloques": bloques,
        "iluminacion": iluminacion,
        "precio_base": str(precio_base),
        "suplemento_luz": str(suplemento),
        "precio_unitario": str(precio_unitario),
        "total": resultado["total"],
        "moneda": resultado["moneda"],
        "anio_documento": tarifa["anio_documento"],
        "vigencia_verificada": tarifa["vigencia_verificada"],
        "fuentes": tarifa["fuentes"] + [
            {
                "documento": "reglamento_imd.pdf",
                "pagina": 19
            }
        ],
        "aviso": (
            "Presupuesto orientativo basado en la "
            "ordenanza de 2021. Vigencia actual no "
            "verificada. No incluye descuentos ni "
            "posibles impuestos adicionales."
        )
    }
