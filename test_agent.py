import asyncio
import time

from langsmith import Client
from agent import ejecutar_agente, construir_agente


async def main():

    print("=" * 60)
    print("GENIAHW-U4 - Primera prueba integral")
    print("=" * 60)

    solicitud = (
        "Genera un ejercicio de coeficientes estaticos "
        "y error en estado estacionario para un sistema "
        "tipo 1, de dificultad intermedia."
    )

    print("\nSOLICITUD:")
    print(solicitud)

    print("\nEjecutando agente LangGraph...", flush=True)

    inicio = time.perf_counter()

    resultado = await ejecutar_agente(
        solicitud=solicitud,
        tipo=1
    )

    duracion = time.perf_counter() - inicio

    print("\n" + "=" * 60)
    print("RESULTADO DEL AGENTE")
    print("=" * 60)

    print("Estado:", resultado.get("estado"))
    print("Fuentes:", len(resultado.get("fuentes", [])))
    print("Intentos:", resultado.get("intentos", 0))
    print(f"Tiempo: {duracion:.2f} segundos")

    if resultado.get("error"):
        print("Error:", resultado["error"])

    if resultado.get("borrador"):
        print("\nBORRADOR GENERADO:\n")
        print(resultado["borrador"])

    print("\nAprobado:", resultado.get("aprobado", False))
    print("Enviado:", resultado.get("enviado", False))

    # Generar evidencia del grafo real
    agente = construir_agente()

    mermaid = agente.get_graph().draw_mermaid()

    with open(
        "grafo_geniahw_u4.mmd",
        "w",
        encoding="utf-8"
    ) as archivo:

        archivo.write(mermaid)

    print("\nGrafo exportado: grafo_geniahw_u4.mmd")

    Client().flush()

    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())