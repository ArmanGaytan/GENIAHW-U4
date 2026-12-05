import asyncio
import time

from langsmith import traceable, Client
from telegram_client import enviar_ejercicio_telegram


MENSAJE = """GENIAHW-U4 - Prueba de integracion

Asignatura: Control Automatico

Ejercicio academico de prueba

Considere un sistema con realimentacion
unitaria negativa:

G(s) = 12 / [s(s+2)(s+4)]

Determine:

1. Tipo de sistema.
2. Coeficientes Kp, Kv y Ka.
3. Error ante escalon, rampa y parabolica.

Fuente: GENIAHW-U4 - Ficha F08.

Mensaje de prueba del prototipo.
"""


@traceable(
    name="GENIAHW-U4 - Distribucion Telegram",
    tags=["GENIAHW-U4", "E04", "Telegram"]
)
async def ejecutar_envio(aprobado: bool):

    return await enviar_ejercicio_telegram(
        mensaje=MENSAJE,
        aprobado=aprobado
    )


async def main():

    print("=" * 60)
    print("GENIAHW-U4 - Prueba de envio Telegram")
    print("=" * 60)

    # PRUEBA 1: envio sin autorizacion
    print("\nPRUEBA 1 - Envio sin aprobacion")

    try:

        await ejecutar_envio(False)

    except PermissionError as error:

        print("Guardrail: OK")
        print(str(error))

    else:

        raise RuntimeError(
            "FALLO CRITICO: envio sin aprobacion"
        )

    # PRUEBA 2: aprobacion humana
    print("\nPRUEBA 2 - Envio con aprobacion")
    print("\nContenido propuesto:\n")
    print(MENSAJE)

    decision = input(
        "\nAutoriza el envio? (SI/NO): "
    ).strip().upper()

    if decision != "SI":

        print("Envio cancelado por el usuario")
        Client().flush()
        return

    inicio = time.perf_counter()

    resultado = await ejecutar_envio(True)

    duracion = time.perf_counter() - inicio

    print("\nRESULTADO DEL ENVIO")
    print("-" * 60)
    print("Enviado:", resultado["enviado"])
    print("Message ID:", resultado["message_id"])
    print(
        "Aprobacion verificada:",
        resultado["aprobacion_verificada"]
    )
    print(f"Tiempo de envio: {duracion:.2f} s")
    print("Integracion Telegram: EXITOSA")
    print("=" * 60)

    Client().flush()


if __name__ == "__main__":
    asyncio.run(main())