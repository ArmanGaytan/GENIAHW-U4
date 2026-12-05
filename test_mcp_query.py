import asyncio
import json
import time

from langsmith import traceable, Client
from mcp_client import consultar_fuentes_academicas


@traceable(
    name="GENIAHW-U4 - Recuperacion documental MCP",
    tags=["GENIAHW-U4", "E03", "MCP", "Supabase"]
)
async def ejecutar_consulta():

    return await asyncio.wait_for(
        consultar_fuentes_academicas(),
        timeout=90
    )


async def main():

    print("=" * 60)
    print("GENIAHW-U4 - Recuperacion documental MCP")
    print("=" * 60)

    print("Consultando fichas academicas...", flush=True)

    inicio = time.perf_counter()

    resultado = await ejecutar_consulta()

    duracion = time.perf_counter() - inicio

    print("\nRESULTADO DE LA CONSULTA")
    print("-" * 60)

    print(
        json.dumps(
            resultado,
            ensure_ascii=False,
            indent=2,
            default=str
        )
    )

    print("-" * 60)
    print(f"Tiempo de ejecucion: {duracion:.2f} segundos")
    print("La llamada MCP ha finalizado")

    Client().flush()

    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())