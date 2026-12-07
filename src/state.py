
from typing import TypedDict, Literal
from typing_extensions import NotRequired


class EstadoAgentes(TypedDict):

    # Información general
    pregunta: str
    agente_actual: Literal[
        "documental",
        "servicios",
        "ninguno"
    ]
    respuesta: str
    fuentes: list[dict]
    estado_herramienta: str
    iteraciones: int

    # Información multimodal
    ruta_imagen: NotRequired[str]

    # Revisión humana
    aprobado: NotRequired[bool]
    estado_revision: NotRequired[
        Literal[
            "pendiente",
            "aprobada",
            "rechazada"
        ]
    ]

    # Colaboración entre agentes
    tipo_consulta: NotRequired[
        Literal[
            "documental",
            "instalaciones",
            "presupuesto",
            "vision"
        ]
    ]

    # Datos recuperados por el agente documental
    tarifa: NotRequired[dict]

    # Parámetros necesarios para el presupuesto
    duracion_minutos: NotRequired[int]
    modalidad: NotRequired[str]
    iluminacion: NotRequired[bool]

    # Resultado del cálculo determinista
    presupuesto: NotRequired[dict]
