
from uuid import uuid4

from langgraph.types import Command

from src.graph import crear_grafo


def main():
    grafo = crear_grafo()

    print("=== DEPORTESEVILLA AI ===")
    print("Sistema multiagente con revisión humana")
    print("Escribe 'salir' para terminar.\n")

    while True:
        pregunta = input("Tu pregunta: ").strip()

        if pregunta.lower() == "salir":
            print("Hasta pronto.")
            break

        if not pregunta:
            print("Introduce una pregunta.\n")
            continue

        ruta_imagen = input(
            "Ruta de imagen (Enter si no hay): "
        ).strip()

        estado_inicial = {
            "pregunta": pregunta,
            "agente_actual": "ninguno",
            "respuesta": "",
            "fuentes": [],
            "estado_herramienta": "",
            "iteraciones": 0
        }

        if ruta_imagen:
            estado_inicial["ruta_imagen"] = ruta_imagen

        configuracion = {
            "configurable": {
                "thread_id": str(uuid4())
            },
            "recursion_limit": 10
        }

        try:
            resultado = grafo.invoke(
                estado_inicial,
                config=configuracion
            )

            if "__interrupt__" in resultado:
                for interrupcion in resultado["__interrupt__"]:
                    datos = interrupcion.value

                    print("\n--- REVISIÓN HUMANA ---")
                    print("Agente:", datos["agente"])
                    print("Respuesta propuesta:")
                    print(datos["respuesta_propuesta"])

                    if datos["fuentes"]:
                        print("\nFuentes recuperadas:")
                        for fuente in datos["fuentes"]:
                            print(
                                f"- {fuente['documento']}, "
                                f"página {fuente['pagina']}"
                            )

                decision = input(
                    "\n¿Aprobar o rechazar?: "
                ).strip().lower()

                while decision not in ("aprobar", "rechazar"):
                    decision = input(
                        "Escribe 'aprobar' o 'rechazar': "
                    ).strip().lower()

                resultado = grafo.invoke(
                    Command(resume=decision),
                    config=configuracion
                )

            print("\n--- RESULTADO FINAL ---")
            print("Estado:", resultado["estado_herramienta"])
            print(
                "Revisión:",
                resultado.get("estado_revision", "no requerida")
            )
            print("Respuesta:", resultado["respuesta"])
            print("Iteraciones:", resultado["iteraciones"])
            print()

        except Exception as error:
            print(f"\nError durante la ejecución: {error}\n")


if __name__ == "__main__":
    main()
