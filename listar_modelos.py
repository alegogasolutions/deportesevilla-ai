
from src.gemini_client import obtener_cliente


def main():
    print("=== MODELOS DISPONIBLES EN GEMINI ===")

    try:
        cliente = obtener_cliente()

        for modelo in cliente.models.list():
            acciones = getattr(
                modelo, "supported_actions", []
            ) or []

            if "generateContent" in acciones:
                print(modelo.name)

    except Exception as error:
        print("Error al consultar modelos:", error)


if __name__ == "__main__":
    main()
