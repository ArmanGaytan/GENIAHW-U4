import asyncio
import time

from mcp_client import obtener_herramientas_mcp


async def main():

    print("=" * 60)
    print("GENIAHW-U4 - Prueba de Supabase MCP")
    print("=" * 60)

    print("Conectando con el servidor MCP...", flush=True)

    inicio = time.perf_counter()

    herramientas = await asyncio.wait_for(
        obtener_herramientas_mcp(),
        timeout=60
    )

    duracion = time.perf_counter() - inicio

    print("\nConexion MCP exitosa")
    print(f"Tiempo de conexion: {duracion:.2f} segundos")
    print(f"Herramientas disponibles: {len(herramientas)}")

    print("\nLISTA DE HERRAMIENTAS")
    print("-" * 60)

    for herramienta in herramientas:
        print(f"- {herramienta.name}")

    nombres = [h.name for h in herramientas]

    print("-" * 60)

    if "execute_sql" in nombres:
        print("Herramienta execute_sql: DISPONIBLE")
    else:
        print("Herramienta execute_sql: NO DISPONIBLE")

    print("=" * 60)
    print("Prueba MCP finalizada correctamente")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())