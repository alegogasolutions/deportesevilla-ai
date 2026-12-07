
from src.tools.parametros_presupuesto import (
    extraer_parametros_presupuesto
)


def comprobar_parametros(pregunta, duracion, iluminacion):

    resultado = extraer_parametros_presupuesto(pregunta)

    assert resultado["estado"] == "ok"
    assert resultado["deporte"] == "padel"
    assert resultado["duracion_minutos"] == duracion
    assert resultado["iluminacion"] == iluminacion
    assert resultado["modalidad"] == "entrenamiento"

    print(f"[OK] {pregunta}")


def comprobar_error(pregunta):

    resultado = extraer_parametros_presupuesto(pregunta)

    assert resultado["estado"] == "error"

    print(f"[OK] Consulta rechazada: {pregunta}")
    print(f"Motivo: {resultado['mensaje']}")


# PRUEBAS DE EXTRACCIÓN DE PARÁMETROS


def test_duracion_horas():

    comprobar_parametros(
        "Calcula 2 horas de pádel con luz",
        120,
        True
    )


def test_duracion_minutos():

    comprobar_parametros(
        "Presupuesto de 90 minutos de pádel sin luz",
        90,
        False
    )


def test_duracion_decimal():

    comprobar_parametros(
        "Calcula 1,5 horas de pádel con luz",
        90,
        True
    )


def test_duracion_combinada():

    comprobar_parametros(
        "1 hora y 30 minutos de pádel sin luz",
        90,
        False
    )


def test_iluminacion():

    comprobar_parametros(
        "1 hora de pádel con iluminación",
        60,
        True
    )


# PRUEBA DE MODALIDAD


def test_modalidad_competicion():

    resultado = extraer_parametros_presupuesto(
        "Calcula 2 horas de pádel de competición con luz"
    )

    assert resultado["estado"] == "ok"
    assert resultado["deporte"] == "padel"
    assert resultado["duracion_minutos"] == 120
    assert resultado["iluminacion"] is True
    assert resultado["modalidad"] == "competicion"

    print("[OK] Modalidad de competición identificada.")


# PRUEBAS DE VALIDACIÓN


def test_deporte_no_admitido():

    comprobar_error(
        "Calcula 2 horas de tenis con luz"
    )


def test_iluminacion_no_indicada():

    comprobar_error(
        "Calcula 2 horas de pádel"
    )


def test_duracion_no_indicada():

    comprobar_error(
        "Calcula un presupuesto de pádel con luz"
    )


def test_iluminacion_contradictoria():

    comprobar_error(
        "Calcula 2 horas de pádel con luz y sin luz"
    )


def test_uso_formativo():

    comprobar_error(
        "Calcula 2 horas de pádel para uso formativo con luz"
    )


def test_duracion_cero():

    comprobar_error(
        "Calcula 0 horas de pádel con luz"
    )


def test_duracion_ambigua():

    comprobar_error(
        "Calcula 1 hora o 2 horas de pádel con luz"
    )


def test_modalidad_contradictoria():

    comprobar_error(
        "Calcula 2 horas de pádel de entrenamiento "
        "y competición con luz"
    )


def main():

    print("\n=== PRUEBAS DE EXTRACCIÓN DE PARÁMETROS ===\n")

    test_duracion_horas()
    test_duracion_minutos()
    test_duracion_decimal()
    test_duracion_combinada()
    test_iluminacion()

    print("\n=== PRUEBA DE MODALIDAD ===\n")

    test_modalidad_competicion()

    print("\n=== PRUEBAS DE VALIDACIÓN ===\n")

    test_deporte_no_admitido()
    test_iluminacion_no_indicada()
    test_duracion_no_indicada()
    test_iluminacion_contradictoria()
    test_uso_formativo()
    test_duracion_cero()
    test_duracion_ambigua()
    test_modalidad_contradictoria()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 14/14")


if __name__ == "__main__":
    main()
