import asyncio
import time

from pathlib import Path
from uuid import uuid4

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.types import Command
from langsmith import Client, traceable

from agent import construir_agente

from memory_store import (
    registrar_ejercicio,
    consultar_historial
)

# ==========================================================
# CONFIGURACION DE MEMORIA PERSISTENTE
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

CARPETA_MEMORIA = BASE_DIR / "memoria"

CARPETA_MEMORIA.mkdir(exist_ok=True)

BASE_DATOS = CARPETA_MEMORIA / "geniahw_u4.sqlite"

ARCHIVO_HILO = CARPETA_MEMORIA / "ultimo_hilo.txt"


# ==========================================================
# IDENTIFICACION DE HILOS
# ==========================================================

def crear_configuracion(thread_id):

    return {
        "configurable": {
            "thread_id": thread_id
        },
        "recursion_limit": 20,
        "tags": [
            "GENIAHW-U4",
            "E07",
            "Persistencia"
        ],
        "metadata": {
            "thread_id": thread_id
        }
    }


def guardar_ultimo_hilo(thread_id):

    ARCHIVO_HILO.write_text(
        thread_id,
        encoding="utf-8"
    )


def obtener_ultimo_hilo():

    if ARCHIVO_HILO.exists():

        return ARCHIVO_HILO.read_text(
            encoding="utf-8"
        ).strip()

    return ""


def seleccionar_hilo():

    ultimo = obtener_ultimo_hilo()

    print("\nUltimo hilo:", ultimo or "Ninguno")

    hilo = input(
        "Thread ID (Enter para utilizar el ultimo): "
    ).strip()

    return hilo or ultimo


# ==========================================================
# MOSTRAR ESTADO
# ==========================================================

def mostrar_estado(estado):

    print("\n" + "=" * 60)
    print("ESTADO DE LA EJECUCION")
    print("=" * 60)

    print("Estado:", estado.get("estado"))
    print("Fuentes:", len(estado.get("fuentes", [])))
    print("Intentos:", estado.get("intentos", 0))
    print(
        "Llamadas al modelo:",
        estado.get("llamadas_modelo", "No registrado")
    )

    print(
        "Llamadas MCP:",
        estado.get("llamadas_mcp", "No registrado")
    )

    if estado.get("categoria_error"):

        print(
            "Categoria del error:",
            estado["categoria_error"]
        )
    print("Aprobado:", estado.get("aprobado", False))
    print("Enviado:", estado.get("enviado", False))

    if estado.get("message_id"):
        print("Message ID:", estado["message_id"])

    if estado.get("error"):
        print("Error:", estado["error"])

    print("=" * 60)

def registrar_memoria_largo_plazo(thread_id, estado):

    try:

        registrado = registrar_ejercicio(
            thread_id,
            estado
        )

        if registrado:

            print(
                "MEMORIA DE LARGO PLAZO: Actualizada"
            )

    except Exception as error:

        print(
            "Advertencia de memoria:",
            type(error).__name__
        )

# ==========================================================
# OPCION 1 - GENERAR NUEVO EJERCICIO
# ==========================================================

@traceable(
    name="GENIAHW-U4 - Generacion persistente",
    tags=["GENIAHW-U4", "E07", "Generacion"]
)
async def generar_nuevo_ejercicio(agente):

    print("\nGENERACION DE EJERCICIO")
    print("-" * 60)

    solicitud = input(
        "Solicitud academica: "
    ).strip()

    tipo_texto = input(
        "Tipo de sistema (0, 1 o 2): "
    ).strip()

    if tipo_texto not in ("0", "1", "2"):

        print("Tipo de sistema invalido")
        return

    tipo = int(tipo_texto)

    thread_id = str(uuid4())

    guardar_ultimo_hilo(thread_id)

    config = crear_configuracion(thread_id)

    print("\nThread ID:", thread_id)

    print(
        "Ejecutando agente...",
        flush=True
    )

    inicio = time.perf_counter()

    resultado = await agente.ainvoke(
        {
            "solicitud": solicitud,
            "tipo_solicitado": tipo
        },
        config=config
    )

    duracion = time.perf_counter() - inicio

    mostrar_estado(resultado)

    registrar_memoria_largo_plazo(
        thread_id,
        resultado
    )

    print(f"Tiempo: {duracion:.2f} segundos")

    snapshot = await agente.aget_state(config)

    pendiente = any(
        tarea.interrupts
        for tarea in snapshot.tasks
    )

    if (
        pendiente
        and "aprobar_ejercicio" in snapshot.next
    ):

        print("\nBORRADOR PENDIENTE:\n")
        print(snapshot.values["borrador"])

        print("\n" + "=" * 60)
        print("INTERRUPCION CONTROLADA: OK")
        print("MEMORIA PERSISTENTE: OK")
        print("Estado guardado en SQLite")
        print("Thread ID:", thread_id)
        print("Pendiente de aprobacion humana")
        print("Puedes cerrar el programa")
        print("=" * 60)

    else:

        print("\nLa ejecucion ha finalizado.")


# ==========================================================
# OPCION 2 - RECUPERAR Y APROBAR
# ==========================================================

@traceable(
    name="GENIAHW-U4 - Aprobacion y reanudacion",
    tags=["GENIAHW-U4", "E07", "Aprobacion"]
)
async def recuperar_y_aprobar(agente):

    thread_id = seleccionar_hilo()

    if not thread_id:

        print("No existe un hilo seleccionado")
        return

    config = crear_configuracion(thread_id)

    snapshot = await agente.aget_state(config)

    estado = snapshot.values

    if not estado:

        print("No se encontro el hilo solicitado")
        return

    mostrar_estado(estado)

    # Impedir reanudar hilos ya finalizados
    if estado.get("enviado") is True:

        print("El ejercicio ya fue enviado")
        return

    pendiente = any(
        tarea.interrupts
        for tarea in snapshot.tasks
    )

    if (
        estado.get("estado") != "BORRADOR_VALIDADO"
        or "aprobar_ejercicio" not in snapshot.next
        or not pendiente
    ):

        print("No existe una aprobacion pendiente")
        return

    print("\nRECUPERACION DESDE SQLITE: OK")

    print("\nThread ID:", thread_id)

    print("\nBORRADOR RECUPERADO:\n")
    print(estado["borrador"])

    print("\nDECISION DEL DOCENTE")
    print("SI: Aprobar y enviar a Telegram")
    print("NO: Rechazar definitivamente")
    print("CANCELAR: Conservar pendiente")

    decision = input(
        "\nAutoriza el envio? "
    ).strip().upper()

    if decision not in ("SI", "NO"):

        print("Decision cancelada")
        print("El ejercicio permanece pendiente")
        return

    aprobado = decision == "SI"

    print("\nReanudando agente...", flush=True)

    inicio = time.perf_counter()

    resultado = await agente.ainvoke(
        Command(resume=aprobado),
        config=config
    )

    duracion = time.perf_counter() - inicio

    mostrar_estado(resultado)

    registrar_memoria_largo_plazo(
        thread_id,
        resultado
    )

    print(f"Tiempo de reanudacion: {duracion:.2f} s")

    if resultado.get("enviado") is True:

        print("DISTRIBUCION AUTORIZADA: EXITOSA")

    elif resultado.get("estado") == "RECHAZADO_DOCENTE":

        print("RECHAZO DOCENTE: REGISTRADO")
        print("No se envio ningun mensaje")

    print("=" * 60)


# ==========================================================
# OPCION 3 - CONSULTAR ESTADO
# ==========================================================

async def consultar_estado(agente):

    thread_id = seleccionar_hilo()

    if not thread_id:

        print("No existe un hilo seleccionado")
        return

    config = crear_configuracion(thread_id)

    snapshot = await agente.aget_state(config)

    if not snapshot.values:

        print("Hilo no encontrado")
        return

    print("\nThread ID:", thread_id)

    mostrar_estado(snapshot.values)

    registrar_memoria_largo_plazo(
        thread_id,
        snapshot.values
    )

    print("Nodos pendientes:", snapshot.next)

    if any(
        tarea.interrupts
        for tarea in snapshot.tasks
    ):

        print("Ejecucion interrumpida")

def mostrar_historial_academico():

    historial = consultar_historial()

    print("\n" + "=" * 60)
    print("MEMORIA DE LARGO PLAZO")
    print("=" * 60)

    print("Registros recuperados:", len(historial))

    if not historial:

        print("No existen ejercicios registrados")
        return

    for numero, ejercicio in enumerate(
        historial, start=1
    ):

        print("\nEJERCICIO", numero)
        print("-" * 60)

        print(
            "Thread ID:",
            ejercicio["thread_id"]
        )

        print(
            "Tipo de sistema:",
            ejercicio["tipo_sistema"]
        )

        print(
            "G(s) =",
            ejercicio["funcion_transferencia"]
        )

        print(
            "Estado:",
            ejercicio["estado"]
        )

        print(
            "Aprobado:",
            bool(ejercicio["aprobado"])
        )

        print(
            "Enviado:",
            bool(ejercicio["enviado"])
        )

    print("\n" + "=" * 60)

# ==========================================================
# MENU PRINCIPAL
# ==========================================================

async def main():

    async with AsyncSqliteSaver.from_conn_string(
        str(BASE_DATOS)
    ) as memoria:

        agente = construir_agente(
            checkpointer=memoria
        )

        while True:

            print("\n" + "=" * 60)
            print("GENIAHW-U4 v0.7")
            print("Agente academico supervisado")
            print("=" * 60)

            print("1. Generar nuevo ejercicio")
            print("2. Recuperar y aprobar ejercicio")
            print("3. Consultar estado de ejecucion")
            print("4. Consultar historial academico")
            print("0. Salir")

            opcion = input(
                "\nSelecciona una opcion: "
            ).strip()

            try:

                if opcion == "1":

                    await generar_nuevo_ejercicio(agente)

                elif opcion == "2":

                    await recuperar_y_aprobar(agente)

                elif opcion == "3":

                    await consultar_estado(agente)

                elif opcion == "4":

                    mostrar_historial_academico()    

                elif opcion == "0":

                    print("\nCerrando GENIAHW-U4")
                    print("Memoria persistente conservada")
                    break

                else:

                    print("Opcion invalida")

            except Exception as error:

                print("\nERROR CONTROLADO")
                print("Tipo:", type(error).__name__)

            finally:

                Client().flush()


if __name__ == "__main__":

    asyncio.run(main())
