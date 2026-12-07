
from src.tools.calculadora import calcular_presupuesto


def test_calculo_correcto():
    resultado = calcular_presupuesto(
        precio_unitario="12.50",
        cantidad=4
    )

    assert resultado["estado"] == "ok"
    assert resultado["total"] == "50.00"
    assert resultado["moneda"] == "EUR"
    assert resultado["cantidad"] == 4

    print("[OK] Cálculo correcto.")


def test_precision_decimal():
    resultado = calcular_presupuesto(
        precio_unitario="0.10",
        cantidad=3
    )

    assert resultado["estado"] == "ok"
    assert resultado["total"] == "0.30"

    print("[OK] Precisión decimal.")


def test_redondeo():
    resultado = calcular_presupuesto(
        precio_unitario="2.345",
        cantidad=1
    )

    assert resultado["estado"] == "ok"
    assert resultado["total"] == "2.35"

    print("[OK] Redondeo monetario.")


def test_precio_cero():
    resultado = calcular_presupuesto(
        precio_unitario="0",
        cantidad=4
    )

    assert resultado["estado"] == "ok"
    assert resultado["total"] == "0.00"

    print("[OK] Precio cero permitido.")


def test_precio_negativo():
    resultado = calcular_presupuesto(
        precio_unitario="-5",
        cantidad=3
    )

    assert resultado["estado"] == "error"
    assert resultado["mensaje"] == (
        "El precio no puede ser negativo."
    )

    print("[OK] Precio negativo rechazado.")


def test_cantidad_cero():
    resultado = calcular_presupuesto(
        precio_unitario="5.00",
        cantidad=0
    )

    assert resultado["estado"] == "error"
    assert resultado["mensaje"] == (
        "La cantidad debe ser mayor que cero."
    )

    print("[OK] Cantidad cero rechazada.")


def test_cantidad_negativa():
    resultado = calcular_presupuesto(
        precio_unitario="5.00",
        cantidad=-2
    )

    assert resultado["estado"] == "error"

    print("[OK] Cantidad negativa rechazada.")


def test_cantidad_decimal():
    resultado = calcular_presupuesto(
        precio_unitario="5.00",
        cantidad=1.5
    )

    assert resultado["estado"] == "error"
    assert resultado["mensaje"] == (
        "La cantidad debe ser un número entero."
    )

    print("[OK] Cantidad decimal rechazada.")


def test_cantidad_booleana():
    resultado = calcular_presupuesto(
        precio_unitario="5.00",
        cantidad=True
    )

    assert resultado["estado"] == "error"

    print("[OK] Cantidad booleana rechazada.")


def test_precio_invalido():
    resultado = calcular_presupuesto(
        precio_unitario="abc",
        cantidad=2
    )

    assert resultado["estado"] == "error"

    print("[OK] Precio no numérico rechazado.")


def test_precio_infinito():
    resultado = calcular_presupuesto(
        precio_unitario="Infinity",
        cantidad=2
    )

    assert resultado["estado"] == "error"
    assert resultado["mensaje"] == (
        "El precio debe ser finito."
    )

    print("[OK] Precio infinito rechazado.")


def test_precio_nan():
    resultado = calcular_presupuesto(
        precio_unitario="NaN",
        cantidad=2
    )

    assert resultado["estado"] == "error"

    print("[OK] Precio NaN rechazado.")


def main():
    print("\n=== PRUEBAS DE LA CALCULADORA ===\n")

    test_calculo_correcto()
    test_precision_decimal()
    test_redondeo()
    test_precio_cero()
    test_precio_negativo()
    test_cantidad_cero()
    test_cantidad_negativa()
    test_cantidad_decimal()
    test_cantidad_booleana()
    test_precio_invalido()
    test_precio_infinito()
    test_precio_nan()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 12/12")


if __name__ == "__main__":
    main()
