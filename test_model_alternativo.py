import asyncio
import os
import time
import argparse
import json

from pathlib import Path

from langsmith import Client, traceable

from langchain_google_genai import (
    ChatGoogleGenerativeAI
)

from agent import EjercicioGenerado
from control_tools import verificar_ejercicio_control


BASE_DIR = Path(__file__).resolve().parent


@traceable(
    name="GENIAHW-U4 - Evaluacion modelo alternativo",
    tags=["GENIAHW-U4", "E09", "ModeloAlternativo"]
)
async def probar_modelo(nombre_modelo):

    inicio = time.perf_counter()

    resultado = {
        "modelo": nombre_modelo,
        "superada": False
    }

    try:

        modelo = ChatGoogleGenerativeAI(
            model=nombre_modelo,
            google_api_key=os.getenv(
                "GOOGLE_API_KEY"
            ),
            max_retries=0,
            timeout=45
        )

        modelo_estructurado = (
            modelo.with_structured_output(
                EjercicioGenerado
            )
        )

        solicitud = """
Genera una funcion de transferencia propia
para un sistema continuo SISO tipo 1,
con realimentacion unitaria negativa
y lazo cerrado estable.

Utiliza coeficientes enteros pequenos.

Entrega numerador y denominador como
listas de coeficientes en orden descendente.

Utiliza la referencia sintetica con ID 1.
"""

        ejercicio = await asyncio.wait_for(
            modelo_estructurado.ainvoke(
                solicitud
            ),
            timeout=60
        )

        datos = ejercicio.model_dump()

        matematicas = (
            verificar_ejercicio_control.invoke({
                "numerador": datos["numerador"],
                "denominador": datos["denominador"]
            })
        )

        resultado.update({

            "ejercicio": datos,

            "matematicas": matematicas,

            "superada": (
                matematicas.get("tipo_sistema") == 1
                and matematicas.get(
                    "lazo_cerrado_estable"
                ) is True
                and datos["referencias"] == [1]
            )
        })

    except Exception as error:

        resultado["error"] = (
            type(error).__name__
        )

    resultado["duracion_segundos"] = round(
        time.perf_counter() - inicio,
        3
    )

    return resultado


async def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--modelo",
        required=True
    )

    argumentos = parser.parse_args()

    print("=" * 60)
    print("GENIAHW-U4 - Modelo alternativo")
    print("=" * 60)

    print(
        "Modelo:",
        argumentos.modelo,
        flush=True
    )

    resultado = await probar_modelo(
        argumentos.modelo
    )

    print(
        json.dumps(
            resultado,
            indent=4,
            ensure_ascii=False
        )
    )

    carpeta = BASE_DIR / "evidencias"

    carpeta.mkdir(exist_ok=True)

    archivo = carpeta / (
        "E09_Modelo_"
        + argumentos.modelo.replace("/", "_")
        + ".json"
    )

    archivo.write_text(
        json.dumps(
            resultado,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\nRESULTADO:")

    print(
        "SUPERADA"
        if resultado["superada"]
        else "NO SUPERADA"
    )

    print("Evidencia:", archivo)

    Client().flush()


if __name__ == "__main__":

    asyncio.run(main())