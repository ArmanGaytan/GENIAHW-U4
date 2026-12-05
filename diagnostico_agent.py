import time
import importlib

modulos = [
    "asyncio",
    "dotenv",
    "pydantic",
    "langsmith",
    "langchain_google_genai",
    "langchain_core.messages",
    "langchain_core.tools",
    "langgraph.graph",
    "state",
    "mcp_client",
    "control_tools",
    "agent"
]

print("=" * 60, flush=True)
print("GENIAHW-U4 - Diagnostico de importaciones", flush=True)
print("=" * 60, flush=True)

for modulo in modulos:

    print(f"\nImportando: {modulo}", flush=True)

    inicio = time.perf_counter()

    importlib.import_module(modulo)

    duracion = time.perf_counter() - inicio

    print(f"OK - {duracion:.2f} segundos", flush=True)

print("\n" + "=" * 60)
print("TODAS LAS IMPORTACIONES CORRECTAS")
print("=" * 60)