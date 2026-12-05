from pathlib import Path

from agent import construir_agente


def main():

    print("=" * 60)
    print("GENIAHW-U4 - Generacion del grafo")
    print("=" * 60)

    agente = construir_agente()

    grafo = agente.get_graph()

    # Crear carpeta de evidencias
    carpeta = Path("evidencias")
    carpeta.mkdir(exist_ok=True)

    # Exportar codigo Mermaid
    archivo_mermaid = Path("grafo_geniahw_u4.mmd")

    archivo_mermaid.write_text(
        grafo.draw_mermaid(),
        encoding="utf-8"
    )

    print("Archivo Mermaid generado: OK")

    # Exportar imagen PNG
    archivo_png = (
        carpeta / "E06_05_Grafo_LangGraph.png"
    )

    try:

        imagen = grafo.draw_mermaid_png()

        archivo_png.write_bytes(imagen)

        print("Imagen PNG generada: OK")
        print("Ubicacion:", archivo_png)

    except Exception as error:

        print("No fue posible generar el PNG")
        print("Tipo de error:", type(error).__name__)
        print("El archivo Mermaid sigue disponible")

    print("=" * 60)


if __name__ == "__main__":
    main()