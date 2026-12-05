import asyncio
import time

from langsmith import traceable, Client
from mcp_client import recuperar_fuentes_academicas


@traceable(
    name="GENIAHW-U4 - Fuentes academicas procesadas",
    tags=["GENIAHW-U4", "E03", "MCP", "Fuentes"]
)
async def ejecutar_prueba():

    return await recuperar_fuentes_academicas()


async def main():

    print("=" * 60)
    print("GENIAHW-U4 - Fuentes academicas procesadas")
    print("=" * 60)

    inicio = time.perf_counter()

    fuentes = await ejecutar_prueba()

    duracion = time.perf_counter() - inicio

    for fuente in fuentes:

        print(f"\nID: {fuente['id']}")
        print(f"Tema: {fuente['topic']}")
        print(f"Titulo: {fuente['title']}")
        print(f"Referencia: {fuente['source']}")

    print("\n" + "=" * 60)
    print(f"Total de fuentes: {len(fuentes)}")
    print(f"Tiempo de ejecucion: {duracion:.2f} s")

    if len(fuentes) != 8:
        raise ValueError("Se esperaban ocho fuentes")

    print("Validacion estructural: OK")
    print("Recuperacion documental: EXITOSA")
    print("=" * 60)

    Client().flush()


if __name__ == "__main__":
    asyncio.run(main())