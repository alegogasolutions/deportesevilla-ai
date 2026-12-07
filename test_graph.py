
from uuid import uuid4

from src.graph import crear_grafo, MAX_ITERACIONES


def ejecutar_grafo(pregunta, iteraciones_iniciales=0):
    grafo = crear_grafo()

    estado_inicial = {
        "pregunta": pregunta,
        "agente_actual": "ninguno",
        "respuesta": "",
        "fuentes": [],
        "estado_herramienta": "",
        "iteraciones": iteraciones_iniciales
    }

    configuracion = {
        "configurable": {
            "thread_id": str(uuid4())
        },
        "recursion_limit": 10
    }

    return grafo.invoke(
        estado_inicial,
        config=configuracion
    )


def comprobar_limite(resultado):
    assert resultado["estado_herramienta"] == "limite_alcanzado"

    assert resultado["iteraciones"] == MAX_ITERACIONES

    assert resultado["respuesta"] == (
        "No se puede continuar: se ha alcanzado "
        "el límite de iteraciones."
    )

    assert resultado["fuentes"] == []
    assert not resultado.get("__interrupt__")


def test_limite_supervisor():
    """
    Comprueba que el supervisor detiene el grafo
    cuando el límite ya se ha alcanzado.
    """

    resultado = ejecutar_grafo(
        pregunta="¿Qué normas regulan las instalaciones deportivas?",
        iteraciones_iniciales=MAX_ITERACIONES
    )

    comprobar_limite(resultado)

    assert resultado["agente_actual"] == "ninguno"

    print("\n[OK] Límite del supervisor superado.")


def test_limite_documental():
    """
    Comprueba que el agente documental no ejecuta
    RAG cuando se alcanza el límite.
    """

    resultado = ejecutar_grafo(
        pregunta="¿Qué normas regulan las instalaciones deportivas?",
        iteraciones_iniciales=MAX_ITERACIONES - 1
    )

    comprobar_limite(resultado)

    assert resultado["agente_actual"] == "documental"

    print("\n[OK] Límite del agente documental superado.")


def test_limite_servicios():
    """
    Comprueba que el agente de servicios no ejecuta
    herramientas cuando se alcanza el límite.
    """

    resultado = ejecutar_grafo(
        pregunta="¿Qué instalaciones deportivas tienen piscina en Sevilla?",
        iteraciones_iniciales=MAX_ITERACIONES - 1
    )

    comprobar_limite(resultado)

    assert resultado["agente_actual"] == "servicios"

    print("\n[OK] Límite del agente de servicios superado.")


def test_limite_colaboracion():
    """
    Comprueba que el límite también se respeta
    durante la colaboración entre agentes.
    """

    resultado = ejecutar_grafo(
        pregunta="Calcula el presupuesto de 2 horas de pádel con luz.",
        iteraciones_iniciales=MAX_ITERACIONES - 2
    )

    comprobar_limite(resultado)

    # El agente documental ha recuperado la tarifa.
    assert resultado["tarifa"]["codigo"] == "AS6"

    # El agente de servicios no ha calculado el presupuesto.
    assert not resultado.get("presupuesto")

    print("\n[OK] Límite durante la colaboración superado.")


def main():
    print("\n=== PRUEBAS DEL LÍMITE DE ITERACIONES ===")
    print("Máximo permitido:", MAX_ITERACIONES)

    test_limite_supervisor()
    test_limite_documental()
    test_limite_servicios()
    test_limite_colaboracion()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 4/4")


if __name__ == "__main__":
    main()
