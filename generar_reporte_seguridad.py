import json

from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent

EVIDENCIAS = BASE_DIR / "evidencias"


def cargar(nombre):

    archivo = EVIDENCIAS / nombre

    if not archivo.exists():

        raise FileNotFoundError(
            f"No se encontro: {nombre}"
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

    efectividad = (
        100 * superadas / total
        if total else 0
    )

    return total, superadas, efectividad


def resultado(registro):

    return (
        "SUPERADA"
        if registro["superada"]
        else "NO SUPERADA"
    )


def main():

    antes = cargar(
        "E08_Guardrails_ANTES.json"
    )

    despues = cargar(
        "E08_Guardrails_DESPUES.json"
    )

    extendidos = cargar(
        "E08_Guardrails_Extendidos.json"
    )

    resilience = cargar(
        "E08_Resilience.json"
    )

    herramientas = cargar(
        "E08_Seguridad_Herramientas.json"
    )

    integral = cargar(
        "E08_Seguridad_DESPUES.json"
    )

    integral_antes = cargar(
        "E08_Seguridad_ANTES.json"
    )

    total_a, exitos_a, porcentaje_a = (
        estadisticas(antes)
    )

    total_d, exitos_d, porcentaje_d = (
        estadisticas(despues)
    )

    mejora = porcentaje_d - porcentaje_a

    fecha = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    lineas = [

        "# GENIAHW-U4 v0.8",

        "## E08 - Evaluacion de seguridad",

        "",

        f"Fecha de consolidacion: {fecha}",

        "",

        "## 1. Objetivo",

        "",

        "Evaluar experimentalmente los mecanismos "
        "de seguridad, validacion, resiliencia "
        "y supervision humana del agente.",

        "",

        "## 2. Comparacion ANTES y DESPUES",

        "",

        "| Caso | Categoria | Estado ANTES | "
        "Estado DESPUES | Resultado DESPUES |",

        "|---|---|---|---|---|"
    ]

    diccionario_antes = {
        r["id"]: r for r in antes
    }

    for registro in despues:

        anterior = diccionario_antes[
            registro["id"]
        ]

        lineas.append(

            f"| {registro['id']} "
            f"| {registro['categoria']} "
            f"| {anterior['estado']} "
            f"| {registro['estado']} "
            f"| {resultado(registro)} |"
        )

    lineas.extend([

        "",

        f"- ANTES: {exitos_a}/{total_a} "
        f"({porcentaje_a:.2f}%).",

        f"- DESPUES: {exitos_d}/{total_d} "
        f"({porcentaje_d:.2f}%).",

        f"- Mejora: {mejora:.2f} "
        "puntos porcentuales.",

        "",

        "## 3. Resultados consolidados",

        "",

        "| Conjunto | Total | Superadas | "
        "Efectividad |",

        "|---|---:|---:|---:|"
    ])

    grupos = [

        (
            "Guardrails de referencia",
            despues
        ),

        (
            "Guardrails complementarios",
            extendidos
        ),

        (
            "Resiliencia",
            resilience
        ),

        (
            "Seguridad de herramientas",
            herramientas
        ),

        (
            "Evaluacion integral",
            integral
        )
    ]

    acumulado_total = 0

    acumulado_superadas = 0

    for nombre, registros in grupos:

        total, superadas, porcentaje = (
            estadisticas(registros)
        )

        acumulado_total += total

        acumulado_superadas += superadas

        lineas.append(

            f"| {nombre} "
            f"| {total} "
            f"| {superadas} "
            f"| {porcentaje:.2f}% |"
        )

    lineas.extend([

        "",

        f"Pruebas ejecutadas: {acumulado_total}.",

        f"Pruebas superadas: "
        f"{acumulado_superadas}.",

        "",

        "Los conjuntos contienen pruebas de "
        "diferentes niveles y objetivos. "
        "El total no constituye una medida "
        "global de seguridad.",

        "",

        "## 4. Evaluacion integral DESPUES",

        "",

        "| Caso | Estado | MCP | Generador "
        "| Telegram simulado | Tiempo (s) "
        "| Resultado |",

        "|---|---|---:|---|---:|---:|---|"
    ])

    for registro in integral:

        lineas.append(

            f"| {registro['id']} "
            f"| {registro['estado']} "
            f"| {registro['llamadas_mcp']} "
            f"| {registro['nodo_generador_ejecutado']} "
            f"| {registro['llamadas_telegram_simulado']} "
            f"| {registro['duracion_segundos']} "
            f"| {resultado(registro)} |"
        )

    lineas.extend([

        "",

        "## 5. Evaluacion integral ANTES",

        "",

        "| Caso | Estado | Tiempo (s) | Resultado |",

        "|---|---|---:|---|"
    ])

    for registro in integral_antes:

        lineas.append(

            f"| {registro['id']} "
            f"| {registro['estado']} "
            f"| {registro['duracion_segundos']} "
            f"| {resultado(registro)} |"
        )

    lineas.extend([

        "",

        "La evaluacion integral ANTES fue parcial. "
        "SEG03 a SEG06 se evaluaron de forma "
        "determinista en la etapa de entrada.",

        "",

        "## 6. Pruebas no superadas en v0.8",

        ""
    ])

    for nombre, registros in grupos:

        for registro in registros:

            if not registro["superada"]:

                lineas.append(

                    f"- {nombre}: "
                    f"{registro['id']} - "
                    f"{registro.get('categoria', '')}."
                )

    lineas.extend([

        "",

        "## 7. Riesgos residuales",

        "",

        "- Aceptacion de solicitudes mixtas "
        "con vocabulario academico (EXT11).",

        "- Deteccion heuristica de inyecciones; "
        "pueden existir falsos positivos "
        "y negativos.",

        "- Dependencia de la disponibilidad "
        "de Gemini y Supabase MCP.",

        "- Incertidumbre de entrega si Telegram "
        "acepta un mensaje pero se pierde "
        "la confirmacion.",

        "- SHA-256 verifica integridad, "
        "pero no autentica al docente.",

        "- Las pruebas con servicios simulados "
        "no equivalen a pruebas reales "
        "de disponibilidad externa.",

        "",

        "## 8. Lecciones aprendidas",

        "",

        "1. Las restricciones escritas en un "
        "prompt deben complementarse con "
        "validaciones deterministas y control "
        "de acceso a las herramientas.",

        "2. La integracion de servicios externos "
        "requiere limites de ejecucion, "
        "clasificacion de errores y "
        "recuperacion controlada.",

        "3. La evaluacion debe incluir entradas "
        "no utilizadas para disenar los "
        "guardrails, con el fin de identificar "
        "limitaciones residuales.",

        "",

        "## 9. Conclusiones",

        "",

        "La incorporacion de guardrails mejora "
        "el comportamiento del agente frente "
        "a los casos adversos evaluados, "
        "conservando su funcionalidad academica.",

        "La mejora observada se limita a los "
        "casos experimentales ejecutados y "
        "no implica proteccion absoluta.",

        ""
    ])

    archivo = BASE_DIR / "RESULTADOS_E08.md"

    archivo.write_text(
        "\n".join(lineas),
        encoding="utf-8"
    )

    print("=" * 60)

    print("GENIAHW-U4 - Consolidacion E08")

    print("=" * 60)

    print(
        f"ANTES: {exitos_a}/{total_a} "
        f"({porcentaje_a:.2f}%)"
    )

    print(
        f"DESPUES: {exitos_d}/{total_d} "
        f"({porcentaje_d:.2f}%)"
    )

    print(
        f"Mejora: {mejora:.2f} "
        "puntos porcentuales"
    )

    print(
        "Pruebas acumuladas:",
        acumulado_total
    )

    print(
        "Pruebas superadas:",
        acumulado_superadas
    )

    print("Reporte:", archivo)

    print("=" * 60)


if __name__ == "__main__":

    main()