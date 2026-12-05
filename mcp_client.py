import os
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient

# Cargar configuracion del proyecto
BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env", override=True)


def crear_cliente_mcp():
    """Crea un cliente MCP de Supabase en modo solo lectura."""

    project_ref = os.getenv("SUPABASE_PROJECT_REF", "").strip()
    access_token = os.getenv("SUPABASE_ACCESS_TOKEN", "").strip()
    mcp_url = os.getenv("SUPABASE_MCP_URL", "").strip()

    # Validar configuracion
    if not project_ref:
        raise ValueError("Falta SUPABASE_PROJECT_REF")

    if not access_token:
        raise ValueError("Falta SUPABASE_ACCESS_TOKEN")

    if not mcp_url:
        raise ValueError("Falta SUPABASE_MCP_URL")

    # Verificar restricciones de seguridad
    url = urlparse(mcp_url)
    parametros = parse_qs(url.query)

    if url.scheme != "https":
        raise ValueError("Se requiere una conexion HTTPS")

    if url.netloc != "mcp.supabase.com":
        raise ValueError("Servidor MCP no autorizado")

    if url.path != "/mcp":
        raise ValueError("Ruta MCP no autorizada")

    if parametros.get("project_ref") != [project_ref]:
        raise ValueError("Identificador de proyecto incorrecto")

    if parametros.get("read_only") != ["true"]:
        raise ValueError("El servidor debe operar en solo lectura")

    if parametros.get("features") != ["database"]:
        raise ValueError("Solo se permiten herramientas de base de datos")

    # Configurar cliente MCP
    cliente = MultiServerMCPClient(
        {
            "supabase": {
                "transport": "streamable_http",
                "url": mcp_url,
                "headers": {
                    "Authorization": f"Bearer {access_token}"
                }
            }
        }
    )

    return cliente


async def obtener_herramientas_mcp():
    """Obtiene las herramientas disponibles en Supabase MCP."""

    cliente = crear_cliente_mcp()

    herramientas = await cliente.get_tools()

    return herramientas

async def consultar_fuentes_academicas():
    """Recupera las fichas academicas activas mediante MCP."""

    herramientas = await obtener_herramientas_mcp()

    herramienta_sql = next(
        (
            herramienta
            for herramienta in herramientas
            if herramienta.name == "execute_sql"
        ),
        None
    )

    if herramienta_sql is None:
        raise RuntimeError(
            "La herramienta execute_sql no esta disponible"
        )

    # Consulta fija de solo lectura.
    # El modelo de lenguaje no puede modificarla.
    consulta = """
        SELECT
            id,
            subject,
            topic,
            title,
            content,
            source
        FROM public.academic_sources
        WHERE active = true
        ORDER BY id
        LIMIT 20;
    """

    resultado = await herramienta_sql.ainvoke(
        {"query": consulta}
    )

    return resultado


def procesar_respuesta_mcp(resultado):
    """Extrae y valida los registros academicos de MCP."""

    import json
    import re

    # Validar estructura externa
    if not isinstance(resultado, list):
        raise ValueError("Formato MCP no reconocido")

    if len(resultado) != 1:
        raise ValueError("Numero de bloques MCP inesperado")

    bloque = resultado[0]

    if not isinstance(bloque, dict):
        raise ValueError("Bloque MCP invalido")

    if bloque.get("type") != "text":
        raise ValueError("Bloque MCP no reconocido")

    # Decodificar el JSON externo
    contenido = json.loads(bloque["text"])

    texto = contenido.get("result", "")

    # Buscar etiquetas que ocupen una linea completa.
    # Esto evita capturar las etiquetas mencionadas
    # en el mensaje introductorio del servidor MCP.
    patron = (
        r"^<untrusted-data-([a-fA-F0-9-]+)>[ \t]*\r?\n"
        r"(.*?)"
        r"^</untrusted-data-\1>[ \t]*$"
    )

    coincidencia = re.search(
        patron,
        texto,
        flags=re.MULTILINE | re.DOTALL
    )

    if coincidencia is None:
        raise ValueError(
            "No se encontro el bloque de datos MCP"
        )

    # Extraer exclusivamente los registros JSON
    datos_json = coincidencia.group(2).strip()

    try:
        registros = json.loads(datos_json)

    except json.JSONDecodeError as error:
        raise ValueError(
            "El bloque recuperado no contiene JSON valido"
        ) from error

    if not isinstance(registros, list):
        raise ValueError("Los registros no son una lista")

    campos_texto = {
        "subject",
        "topic",
        "title",
        "content",
        "source"
    }

    fuentes = []
    ids = set()

    for registro in registros:

        if not isinstance(registro, dict):
            raise ValueError("Registro academico invalido")

        identificador = registro.get("id")

        if type(identificador) is not int:
            raise ValueError("Identificador invalido")

        if identificador <= 0:
            raise ValueError("Identificador fuera de rango")

        if identificador in ids:
            raise ValueError("Identificador duplicado")

        ids.add(identificador)

        for campo in campos_texto:

            valor = registro.get(campo)

            if not isinstance(valor, str):
                raise ValueError(
                    f"Campo invalido: {campo}"
                )

            if not valor.strip():
                raise ValueError(
                    f"Campo vacio: {campo}"
                )

        fuente = {
            "id": identificador,
            "subject": registro["subject"].strip(),
            "topic": registro["topic"].strip(),
            "title": registro["title"].strip(),
            "content": " ".join(
                registro["content"].split()
            ),
            "source": registro["source"].strip()
        }

        fuentes.append(fuente)

    if not fuentes:
        raise ValueError("No se recuperaron fuentes academicas")

    return fuentes
    """Extrae y valida los registros academicos de MCP."""

    import json
    import re

    if not isinstance(resultado, list):
        raise ValueError("Formato MCP no reconocido")

    if len(resultado) != 1:
        raise ValueError("Numero de bloques MCP inesperado")

    bloque = resultado[0]

    if bloque.get("type") != "text":
        raise ValueError("Bloque MCP no reconocido")

    contenido = json.loads(bloque["text"])

    texto = contenido.get("result", "")

    # Identificar los limites de los datos recuperados
    patron = (
        r"<untrusted-data-([a-fA-F0-9-]+)>"
        r"\s*(.*?)\s*"
        r"</untrusted-data-\1>"
    )

    coincidencia = re.search(
        patron,
        texto,
        flags=re.DOTALL
    )

    if coincidencia is None:
        raise ValueError(
            "No se encontraron los datos de Supabase"
        )

    registros = json.loads(coincidencia.group(2))

    if not isinstance(registros, list):
        raise ValueError("Los registros no son una lista")

    campos_requeridos = {
        "id",
        "subject",
        "topic",
        "title",
        "content",
        "source"
    }

    fuentes = []

    for registro in registros:

        if not isinstance(registro, dict):
            raise ValueError("Registro academico invalido")

        if not campos_requeridos.issubset(registro):
            raise ValueError("Registro academico incompleto")

        fuente = {
            "id": registro["id"],
            "subject": registro["subject"],
            "topic": registro["topic"],
            "title": registro["title"],
            "content": " ".join(
                registro["content"].split()
            ),
            "source": registro["source"]
        }

        fuentes.append(fuente)

    if not fuentes:
        raise ValueError("No se recuperaron fuentes academicas")

    return fuentes


async def recuperar_fuentes_academicas():
    """Recupera y procesa fuentes academicas desde Supabase."""

    import asyncio

    resultado = await asyncio.wait_for(
        consultar_fuentes_academicas(),
        timeout=30
    )

    return procesar_respuesta_mcp(resultado)