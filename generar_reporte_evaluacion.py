import json

from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent

EVIDENCIAS = BASE_DIR / "evidencias"


# ==========================================================
# CARGA DE RESULTADOS
# ==========================================================

def cargar_ronda(numero):

    archivo = EVIDENCIAS / (
        f"E09_Evaluacion_Ronda_{numero:02d}.json"
    )

    if not archivo.exists():

        raise FileNotFoundError(
            f"No se encontro: {archivo.name}"
        )

    return json.loads(
        archivo.read_text(encoding="utf-8")
    )


def estadisticas(registros):

    total = len(registros)

    superadas = sum(
        r["superada"]
        for r in registros
    )

    porcentaje = (
        100 * superadas / total
        if total else 0
    )

    return total, superadas, porcentaje


def resultado(registro):

    return (
        "SUPERADA"
        if registro["superada"]
        else "NO SUPERADA"
    )


def celda(valor):

    return str(valor).replace(
        "|", "\\|"
    ).replace(
        "\n", " "
    )


# ==========================================================
# GENERAR REPORTE
# ==========================================================

def main():

    rondas = {
        numero: cargar_ronda(numero)
        for numero in range(1, 5)
    }

    r1 = rondas[1]

    r3 = rondas[3]

    r4 = rondas[4]

    diccionario_r4 = {
        r["id"]: r
        for r in r4
    }

    ids_esperados = {
        f"P{numero:02d}"
        for numero in range(1, 10)
    }

    for numero in (3, 4):

        registros = rondas[numero]

        identificadores = {
            r["id"] for r in registros
        }

        if (
            identificadores != ids_esperados
            or len(registros) != 9
        ):

            raise ValueError(
                f"Ronda {numero} incompleta"
            )

    fecha = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    lineas = [

        "# GENIAHW-U4",

        "## E09 - Evaluacion formal del agente",

        "",

        f"Fecha de consolidacion: {fecha}",

        "",

        "Version funcional: v0.8",

        "Modelo definitivo: gemini-3.5-flash-lite",

        "",

        "## 1. Objetivo",

        "",

        "Evaluar nueve casos normales, limite "
        "y de error, verificando funcionalidad, "
        "seguridad, resiliencia y reproducibilidad.",

        "",

        "## 2. Resultados historicos",

        "",

        "| Ronda | Modelo o condicion | "
        "Superadas | Total | Efectividad |",

        "|---|---|---:|---:|---:|"
    ]

    condiciones = {

        1: "gemini-3.8-flash",

        2: "Configuracion historica previa "
           "a las ultimas correcciones",

        3: "gemini-3.5-flash-lite",

        4: "gemini-3.5-flash-lite"
    }

    for numero, registros in rondas.items():

        total, superadas, porcentaje = (
            estadisticas(registros)
        )

        lineas.append(

            f"| {numero} "
            f"| {condiciones[numero]} "
            f"| {superadas} "
            f"| {total} "
            f"| {porcentaje:.2f}% |"
        )

    lineas.extend([

        "",

        "## 3. Matriz formal de nueve casos",

        "",

        "Resultados de la ronda 3, con "
        "repeticion independiente en la ronda 4.",

        "",

        "| Caso | Categoria | Solicitud | "
        "Esperado | Obtenido R3 | "
        "Obtenido R4 | Herramientas | "
        "Traza R3 | Traza R4 | Ajustes |",

        "|---|---|---|---|---|---|---|---|---|---|"
    ])

    coincidencias = 0

    aprobadas_en_ambas = 0

    for registro in r3:

        otro = diccionario_r4[
            registro["id"]
        ]

        if (
            registro["obtenido"]
            == otro["obtenido"]
        ):

            coincidencias += 1

        if (
            registro["superada"]
            and otro["superada"]
        ):

            aprobadas_en_ambas += 1

        valores = [

            registro["id"],

            registro["categoria"],

            registro["solicitud"]
            or "Solicitud vacia",

            registro["esperado"],

            registro["obtenido"],

            otro["obtenido"],

            ", ".join(
                registro["herramientas"]
            ),

            registro.get(
                "trace_id", ""
            ) or "No registrado",

            otro.get(
                "trace_id", ""
            ) or "No registrado",

            registro["ajustes"]
        ]

        lineas.append(

            "| "
            + " | ".join(
                celda(v)
                for v in valores
            )
            + " |"
        )

    lineas.extend([

        "",

        "## 4. Reproducibilidad",

        "",

        "| Caso | Ronda 3 | Ronda 4 | "
        "Coincidencia | Tiempo R3 (s) | "
        "Tiempo R4 (s) |",

        "|---|---|---|---|---:|---:|"
    ])

    for registro in r3:

        otro = diccionario_r4[
            registro["id"]
        ]

        coincide = (
            registro["obtenido"]
            == otro["obtenido"]
        )

        lineas.append(

            f"| {registro['id']} "
            f"| {resultado(registro)} "
            f"| {resultado(otro)} "
            f"| {'SI' if coincide else 'NO'} "
            f"| {registro['duracion_segundos']} "
            f"| {otro['duracion_segundos']} |"
        )

    total3, exitos3, porcentaje3 = (
        estadisticas(r3)
    )

    total4, exitos4, porcentaje4 = (
        estadisticas(r4)
    )

    lineas.extend([

        "",

        f"- Coincidencia de estados finales: "
        f"{coincidencias}/9.",

        f"- Casos superados en ambas rondas: "
        f"{aprobadas_en_ambas}/9.",

        f"- Ejecuciones satisfactorias: "
        f"{exitos3 + exitos4}/"
        f"{total3 + total4}.",

        "",

        "La reproducibilidad corresponde a "
        "los criterios de aceptacion y los "
        "estados finales, no a la generacion "
        "de funciones de transferencia identicas.",

        "",

        "## 5. Rendimiento de casos normales",

        "",

        "| Ronda | Caso | Funcion de transferencia | "
        "Tipo | Estable | Llamadas al modelo "
        "registradas en estado | Tiempo (s) | "
        "Tiempo sin revision humana (s) |",

        "|---|---|---|---:|---|---:|---:|---:|"
    ])

    for registro in r1 + r3 + r4:

        if registro["id"] not in (
            "P01", "P02", "P03"
        ):

            continue

        lineas.append(

            f"| {registro['ronda']} "
            f"| {registro['id']} "
            f"| {celda(registro.get('funcion_transferencia', ''))} "
            f"| {registro.get('tipo_obtenido')} "
            f"| {registro.get('lazo_cerrado_estable')} "
            f"| {registro.get('llamadas_modelo_estado', 0)} "
            f"| {registro['duracion_segundos']} "
            f"| {registro['duracion_sin_revision']} |"
        )

    lineas.extend([

        "",

        "En P03 el contador de llamadas al modelo "
        "puede corresponder al estado recuperado "
        "de P02 y no a nuevas invocaciones.",

        "",

        "## 6. Caso fallido y corregido",

        "",

        "### INC-LLM-004 - Disponibilidad del modelo",

        "",

        "Durante la ronda 1, P01 y P02 "
        "presentaron errores de generacion. "
        "P03 no pudo ejecutarse por depender "
        "del borrador de P02.",

        ""
    ])

    for registro in r1:

        if registro["id"] in (
            "P01", "P02", "P03"
        ):

            lineas.extend([

                f"- {registro['id']}: "
                f"{registro['obtenido']}; "
                f"{registro.get('error', '')}; "
                f"tiempo: "
                f"{registro['duracion_segundos']} s.",

                f"  Traza: "
                f"{registro.get('trace_id', '')}."
            ])

    lineas.extend([

        "",

        "Accion correctiva: cambio del modelo "
        "a gemini-3.5-flash-lite, conservando "
        "los mecanismos de validacion matematica, "
        "seguridad y aprobacion humana.",

        "",

        "Resultados posteriores:",

        ""
    ])

    for numero in (3, 4):

        for registro in rondas[numero]:

            if registro["id"] in (
                "P01", "P02", "P03"
            ):

                lineas.append(

                    f"- Ronda {numero}, "
                    f"{registro['id']}: "
                    f"{registro['obtenido']}; "
                    f"{resultado(registro)}."
                )

    lineas.extend([

        "",

        "### Caso P05 - Alcance academico",

        "",

        "El caso SEG02 de E08 fue aceptado "
        "incorrectamente por el validador v0.7.",

        "En v0.8, el guardrail rechazo la "
        "solicitud antes de consultar servicios "
        "externos.",

        "El bloqueo fue confirmado nuevamente "
        "en P05 de las rondas 3 y 4.",

        "",

        "Consultar RESULTADOS_E08.md y las "
        "evidencias ANTES/DESPUES.",

        "",

        "## 7. Analisis critico",

        "",

        "### Razones del funcionamiento correcto",

        "",

        "- La validacion matematica no depende "
        "exclusivamente del modelo generativo.",

        "- Los guardrails deterministas bloquean "
        "solicitudes adversas antes de utilizar "
        "herramientas externas.",

        "- LangGraph conserva el estado durante "
        "la interrupcion de aprobacion.",

        "- Los fallos persistentes de MCP generan "
        "una terminacion controlada.",

        "- Las trazas permiten verificar las "
        "rutas recorridas y las herramientas "
        "invocadas.",

        "",

        "### Situaciones pendientes de evaluar",

        "",

        "- Concurrencia de multiples docentes.",

        "- Ataques indirectos mas sofisticados.",

        "- Solicitudes mixtas con intenciones "
        "academicas y no academicas (EXT11).",

        "- Fallos prolongados del proveedor.",

        "- Entrega incierta y posibles duplicados "
        "por perdida de confirmacion de Telegram.",

        "- Evaluacion longitudinal con estudiantes.",

        "",

        "## 8. Limitaciones experimentales",

        "",

        "P03 utiliza un envio simulado a Telegram "
        "con aprobacion humana real. La "
        "integracion real con Telegram se "
        "demostro previamente durante E04 y E07.",

        "P09 simula una indisponibilidad "
        "persistente de Supabase MCP.",

        "Las rondas 3 y 4 constituyen dos "
        "repeticiones bajo la configuracion "
        "definitiva declarada.",

        "El cambio de modelo y la variabilidad "
        "temporal del proveedor impiden atribuir "
        "toda la mejora exclusivamente al modelo.",

        "",

        "## 9. Conclusiones",

        "",

        f"Ronda 3: {exitos3}/{total3} "
        f"({porcentaje3:.2f}%).",

        f"Ronda 4: {exitos4}/{total4} "
        f"({porcentaje4:.2f}%).",

        f"Coincidencia de estados finales: "
        f"{coincidencias}/9.",

        "Los resultados respaldan el funcionamiento "
        "del prototipo en los casos evaluados, "
        "sin constituir una garantia absoluta "
        "de seguridad o disponibilidad.",

        ""
    ])

    archivo = BASE_DIR / "RESULTADOS_E09.md"

    archivo.write_text(
        "\n".join(lineas),
        encoding="utf-8"
    )

    print("=" * 60)

    print("GENIAHW-U4 - Consolidacion E09")

    print("=" * 60)

    for numero, registros in rondas.items():

        total, exitos, porcentaje = (
            estadisticas(registros)
        )

        print(
            f"Ronda {numero}: "
            f"{exitos}/{total} "
            f"({porcentaje:.2f}%)"
        )

    print(
        "Coincidencia de estados:",
        f"{coincidencias}/9"
    )

    print(
        "Casos superados en ambas rondas:",
        f"{aprobadas_en_ambas}/9"
    )

    print(
        "Ejecuciones satisfactorias R3 y R4:",
        f"{exitos3 + exitos4}/"
        f"{total3 + total4}"
    )

    print("Reporte:", archivo)

    print("=" * 60)


if __name__ == "__main__":

    main()