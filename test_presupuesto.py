
import json

from functools import lru_cache

from src.tools.tarifas import consultar_tarifa_padel
from src.tools.presupuesto import calcular_presupuesto_padel


@lru_cache(maxsize=1)
def obtener_tarifa_prueba():
    """Recupera la tarifa mediante RAG una sola vez."""

    tarifa = consultar_tarifa_padel()

    assert tarifa["estado"] == "ok"

    return tarifa


def comprobar_presupuesto(
    minutos,
    iluminacion,
    esperado
):

    tarifa = obtener_tarifa_prueba()

    resultado = calcular_presupuesto_padel(
        tarifa=tarifa,
        minutos=minutos,
        modalidad="entrenamiento",
        iluminacion=iluminacion
    )

    assert resultado["estado"] == "ok"
    assert resultado["total"] == esperado

    print(
        f"[OK] Duración: {minutos} minutos | "
        f"Luz: {iluminacion} | "
        f"Total: {resultado['total']} EUR"
    )


def comprobar_error(minutos):

    tarifa = obtener_tarifa_prueba()

    resultado = calcular_presupuesto_padel(
        tarifa=tarifa,
        minutos=minutos
    )

    assert resultado["estado"] == "error"

    print(
        f"[OK] Duración: {minutos} minutos | "
        f"Rechazada: {resultado['mensaje']}"
    )


# PRUEBAS DE PRESUPUESTOS VÁLIDOS


def test_60_minutos_sin_luz():

    comprobar_presupuesto(
        60,
        False,
        "5.00"
    )


def test_60_minutos_con_luz():

    comprobar_presupuesto(
        60,
        True,
        "8.00"
    )


def test_90_minutos_sin_luz():

    comprobar_presupuesto(
        90,
        False,
        "7.50"
    )


def test_90_minutos_con_luz():

    comprobar_presupuesto(
        90,
        True,
        "12.00"
    )


def test_120_minutos_sin_luz():

    comprobar_presupuesto(
        120,
        False,
        "10.00"
    )


def test_120_minutos_con_luz():

    comprobar_presupuesto(
        120,
        True,
        "16.00"
    )


# PRUEBAS DE VALIDACIÓN


def test_duracion_inferior_minimo():

    comprobar_error(30)


def test_duracion_no_divisible():

    comprobar_error(75)


def test_duracion_superior_maximo():

    comprobar_error(180)


def main():

    print("\n=== PRUEBAS DE PRESUPUESTO ===\n")

    test_60_minutos_sin_luz()
    test_60_minutos_con_luz()

    test_90_minutos_sin_luz()
    test_90_minutos_con_luz()

    test_120_minutos_sin_luz()
    test_120_minutos_con_luz()

    print("\n=== PRUEBAS DE VALIDACIÓN ===\n")

    test_duracion_inferior_minimo()
    test_duracion_no_divisible()
    test_duracion_superior_maximo()

    print("\n=== PRESUPUESTO COMPLETO ===\n")

    resultado = calcular_presupuesto_padel(
        tarifa=obtener_tarifa_prueba(),
        minutos=120,
        iluminacion=True
    )

    print(
        json.dumps(
            resultado,
            indent=4,
            ensure_ascii=False
        )
    )

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 9/9")


if __name__ == "__main__":
    main()
