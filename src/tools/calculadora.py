
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def calcular_presupuesto(
    precio_unitario: str,
    cantidad: int
) -> dict:
    """
    Calcula un presupuesto deportivo.

    El precio debe proceder de una fuente
    verificada o ser proporcionado por el usuario.
    """

    try:
        precio = Decimal(precio_unitario)

        if not precio.is_finite():
            raise ValueError("El precio debe ser finito.")

        if isinstance(cantidad, bool) or not isinstance(cantidad, int):
            raise ValueError("La cantidad debe ser un número entero.")

        if precio < 0:
            raise ValueError("El precio no puede ser negativo.")

        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")

        total = (precio * cantidad).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        return {
            "estado": "ok",
            "precio_unitario": str(precio),
            "cantidad": cantidad,
            "total": str(total),
            "moneda": "EUR"
        }

    except (InvalidOperation, ValueError, TypeError) as error:
        return {
            "estado": "error",
            "mensaje": str(error)
        }
