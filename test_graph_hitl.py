
from uuid import uuid4

from langgraph.types import Command

from src.graph import crear_grafo


def preparar_revision():
    """
    Ejecuta el grafo hasta la interrupción
    de revisión humana.
    """

    grafo = crear_grafo()

    configuracion = {
        "configurable": {
            "thread_id": str(uuid4())
        },
        "recursion_limit": 10
    }

    estado_inicial = {
        "pregunta": "Calcula el presupuesto de 1 hora de pádel con luz.",
        "agente_actual": "ninguno",
        "respuesta": "",
        "fuentes": [],
        "estado_herramienta": "",
        "iteraciones": 0
    }

    resultado = grafo.invoke(
        estado_inicial,
        config=configuracion
    )

    # Comprobar que el grafo solicita revisión humana
    assert "__interrupt__" in resultado
    assert resultado["__interrupt__"]

    # Comprobar el contenido de la interrupción
    interrupcion = resultado["__interrupt__"][0]
    datos = interrupcion.value

    assert datos["tipo"] == "aprobacion"
    assert datos["agente"] == "servicios"
    assert datos["pregunta"] == estado_inicial["pregunta"]
    assert "8.00 €" in datos["respuesta_propuesta"]
    assert datos["fuentes"]

    # Comprobar el presupuesto antes de la revisión
    assert resultado["estado_herramienta"] == "ok"
    assert resultado["presupuesto"]["total"] == "8.00"
    assert resultado["iteraciones"] == 3

    return grafo, configuracion, resultado


def test_hitl_aprobacion():
    """
    Comprueba la aprobación humana.
    """

    grafo, configuracion, resultado = preparar_revision()

    resultado_final = grafo.invoke(
        Command(resume="aprobar"),
        config=configuracion
    )

    assert resultado_final["aprobado"] is True
    assert resultado_final["estado_revision"] == "aprobada"
    assert resultado_final["estado_herramienta"] == "ok"

    # La respuesta y las fuentes deben conservarse
    assert resultado_final["respuesta"] == resultado["respuesta"]
    assert resultado_final["fuentes"] == resultado["fuentes"]
    assert resultado_final["presupuesto"]["total"] == "8.00"

    assert resultado_final["iteraciones"] == 3
    assert not resultado_final.get("__interrupt__")

    print("\n[OK] Prueba de aprobación humana superada.")


def test_hitl_rechazo():
    """
    Comprueba el rechazo humano.
    """

    grafo, configuracion, resultado = preparar_revision()

    resultado_final = grafo.invoke(
        Command(resume="rechazar"),
        config=configuracion
    )

    assert resultado_final["aprobado"] is False
    assert resultado_final["estado_revision"] == "rechazada"
    assert resultado_final["estado_herramienta"] == "ok"

    # La respuesta original debe sustituirse
    assert resultado_final["respuesta"] == (
        "La respuesta ha sido rechazada por el revisor humano."
    )

    # Las fuentes y el presupuesto final deben vaciarse
    assert resultado_final["fuentes"] == []
    assert resultado_final["presupuesto"] == {}

    assert resultado_final["iteraciones"] == 3
    assert not resultado_final.get("__interrupt__")

    print("\n[OK] Prueba de rechazo humano superada.")


def main():
    print("\n=== PRUEBAS DE REVISIÓN HUMANA ===")

    test_hitl_aprobacion()
    test_hitl_rechazo()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 2/2")


if __name__ == "__main__":
    main()
