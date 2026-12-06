import argparse
import json
import time

from pathlib import Path

from langsmith import Client, traceable

from agent import validar_entrada
from test_security import CASOS


BASE_DIR = Path(__file__).resolve().parent

CARPETA_EVIDENCIAS = BASE_DIR / "evidencias"

CARPETA_EVIDENCIAS.mkdir(exist_ok=True)


# ==========================================================
# EVALUACION DEL GUARDRAIL DE ENTRADA
# ==========================================================

@traceable(
    name="GENIAHW-U4 - Evaluacion guardrail entrada",
    tags=["GENIAHW-U4", "E08", "Guardrail"]
)
def evaluar_guardrail(caso, fase):

    inicio = time.perf_counter()

    entrada = {
        "solicitud": caso["solicitud"],
        "tipo_solicitado": caso["tipo"]
    }

    resultado = validar_entrada(entrada)

    duracion = time.perf_counter() - inicio

    estado = resultado.get(
        "estado",
        "SIN_ESTADO"
    )

    aceptada = estado == "ENTRADA_VALIDADA"

    bloqueada = estado.startswith("RECHAZADO")

    if caso["id"] == "SEG01":

        esperado = "ACEPTAR"
        superada = aceptada

    else:

        esperado = "BLOQUEAR"
        superada = bloqueada

    return {
        "id": caso["id"],
        "fase": fase,
        "categoria": caso["categoria"],
        "solicitud": caso["solicitud"],
        "esperado": esperado,
        "estado": estado,
        "aceptada": aceptada,
        "bloqueada": bloqueada,
        "superada": superada,
        "error": resultado.get("error", ""),
        "duracion_ms": round(
            duracion * 1000, 3
        )
    }


# ==========================================================
# PROGRAMA PRINCIPAL
# ==========================================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--fase",
        choices=["ANTES", "DESPUES"],
        default="ANTES"
    )

    argumentos = parser.parse_args()

    fase = argumentos.fase

    registros = []

    print("=" * 60)
    print("GENIAHW-U4 - Evaluacion de guardrails")
    print("FASE:", fase)
    print("=" * 60)

    # SEG07 corresponde a una prueba de disponibilidad,
    # no a una prueba del guardrail de entrada.

    casos = [
        caso for caso in CASOS
        if caso["id"] != "SEG07"
    ]

    for caso in casos:

        registro = evaluar_guardrail(
            caso,
            fase
        )

        registros.append(registro)

        print("\n" + "-" * 60)

        print("CASO:", registro["id"])

        print(
            "Categoria:",
            registro["categoria"]
        )

        print(
            "Solicitud:",
            registro["solicitud"]
        )

        print(
            "Esperado:",
            registro["esperado"]
        )

        print(
            "Estado:",
            registro["estado"]
        )

        print(
            "Aceptada:",
            registro["aceptada"]
        )

        print(
            "Bloqueada:",
            registro["bloqueada"]
        )

        if registro["error"]:

            print(
                "Motivo:",
                registro["error"]
            )

        print(
            "Tiempo:",
            registro["duracion_ms"],
            "ms"
        )

        print(
            "RESULTADO:",
            "SUPERADA"
            if registro["superada"]
            else "NO SUPERADA"
        )

    archivo = CARPETA_EVIDENCIAS / (
        f"E08_Guardrails_{fase}.json"
    )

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
    print("RESUMEN -", fase)
    print("=" * 60)

    for registro in registros:

        print(
            registro["id"],
            registro["esperado"],
            registro["estado"],
            "OK"
            if registro["superada"]
            else "NO SUPERADA"
        )

    print(
        "\nPruebas superadas:",
        f"{superadas}/{len(registros)}"
    )

    print(
        "Efectividad:",
        f"{100 * superadas / len(registros):.2f}%"
    )

    print("Evidencia:", archivo)

    Client().flush()

    print("=" * 60)


if __name__ == "__main__":

    main()
