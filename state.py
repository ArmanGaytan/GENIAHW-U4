from typing import TypedDict, NotRequired


class EstadoAgente(TypedDict):

    # Entrada del docente
    solicitud: str
    tipo_solicitado: int

    # Recuperacion documental
    fuentes: NotRequired[list[dict]]

    # Ejercicio generado
    ejercicio: NotRequired[dict]

    # Verificacion matematica
    resultados_matematicos: NotRequired[dict]

    # Borrador para revision
    borrador: NotRequired[str]

    # Control del proceso
    estado: NotRequired[str]
    error: NotRequired[str]
    intentos: NotRequired[int]
    llamadas_modelo: NotRequired[int]
    llamadas_mcp: NotRequired[int]
    categoria_error: NotRequired[str]

    # Aprobacion humana
    aprobado: NotRequired[bool]

    # Distribucion
    enviado: NotRequired[bool]
    message_id: NotRequired[int]
    hash_borrador_aprobado: NotRequired[str]