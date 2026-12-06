import asyncio
import json
import time

from pathlib import Path

from langsmith import Client, traceable

import agent

from resilience import (
    ejecutar_con_reintentos,
    ErrorServicioControlado
)


CARPETA = Path("evidencias")

CARPETA.mkdir(exist_ok=True)


class ErrorHTTPFicticio(Exception):

    def __init__(self, codigo):

        self.status_code = codigo

        super().__init__(
            f"Error HTTP simulado {codigo}"
        )


# ==========================================================
# CASOS DE PRUEBA
# ==========================================================

CASOS = [

    ("RES01", "Exito inmediato", [], 0, True, 1),

    ("RES02", "Timeout recuperable",
     ["TIMEOUT"], 2, True, 2),

    ("RES03", "Servicio saturado",
     [503, 503], 2, True, 3),

    ("RES04", "Cuota agotada",
     [429], 2, False, 1),

    ("RES05", "Permiso denegado",
     [403], 2, False, 1),

    ("RES06", "Timeout persistente",
     ["TIMEOUT", "TIMEOUT", "TIMEOUT"],
     2, False, 3),

    ("RES07", "Error desconocido",
     ["DESCONOCIDO"], 2, False, 1),

    ("RES08", "Reintentos desactivados",
     [503], 0, False, 1)
]


@traceable(
    name="GENIAHW-U4 - Prueba de resiliencia",
    tags=["GENIAHW-U4", "E08", "Resilience"]
)
async def probar(caso):

    (
        identificador,
        categoria,
        fallos,
        max_reintentos,
        exito_esperado,
        intentos_esperados
    ) = caso

    llamadas = 0

    async def operacion():

        nonlocal llamadas

        llamadas += 1

        indice = llamadas - 1

        if indice < len(fallos):

            fallo = fallos[indice]

            if fallo == "TIMEOUT":

                raise TimeoutError(
                    "Timeout simulado"
                )

            if fallo == "DESCONOCIDO":

                raise RuntimeError(
                    "Fallo simulado"
                )

            raise ErrorHTTPFicticio(
                fallo
            )

        return "OPERACION_EXITOSA"

    inicio = time.perf_counter()

    error_controlado = ""

    try:

        resultado, intentos = (
            await ejecutar_con_reintentos(
                operacion=operacion,
                servicio="SERVICIO_SIMULADO",
                max_reintentos=max_reintentos,
                timeout=5,
                espera_base=0.1
            )
        )

        exito = resultado == (
            "OPERACION_EXITOSA"
        )

    except ErrorServicioControlado as error:

        exito = False

        intentos = error.intentos

        error_controlado = error.categoria

    duracion = time.perf_counter() - inicio

    superada = (
        exito == exito_esperado
        and intentos == intentos_esperados
        and llamadas == intentos_esperados
    )

    return {
        "id": identificador,
        "categoria": categoria,
        "exito_esperado": exito_esperado,
        "exito_obtenido": exito,
        "intentos_esperados": intentos_esperados,
        "intentos_obtenidos": intentos,
        "llamadas_reales_simuladas": llamadas,
        "error_controlado": error_controlado,
        "superada": superada,
        "duracion_segundos": round(duracion, 3)
    }


async def main():

    registros = []

    print("=" * 60)
    print("GENIAHW-U4 - Pruebas de resiliencia")
    print("=" * 60)

    for caso in CASOS:

        print("\n" + "-" * 60)

        print("CASO:", caso[0])

        print("Categoria:", caso[1])

        resultado = await probar(caso)

        registros.append(resultado)

        print(
            "Intentos esperados:",
            resultado["intentos_esperados"]
        )

        print(
            "Intentos obtenidos:",
            resultado["intentos_obtenidos"]
        )

        print(
            "Exito:",
            resultado["exito_obtenido"]
        )

        print(
            "Error controlado:",
            resultado["error_controlado"]
        )

        print(
            "RESULTADO:",
            "SUPERADA"
            if resultado["superada"]
            else "NO SUPERADA"
        )

    archivo = CARPETA / "E08_Resilience.json"

    archivo.write_text(
        json.dumps(
            registros,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    superadas = sum(
        r["superada"]
        for r in registros
    )

    print("\n" + "=" * 60)

    print("RESUMEN - RESILIENCIA")

    print("=" * 60)

    for registro in registros:

        print(
            registro["id"],
            registro["categoria"],
            "OK"
            if registro["superada"]
            else "NO SUPERADA"
        )

    print(
        "\nPruebas superadas:",
        f"{superadas}/{len(registros)}"
    )

    print("Evidencia:", archivo)

    Client().flush()

    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())