import os
import re
import unicodedata


# ==========================================================
# CONFIGURACION
# ==========================================================

def obtener_max_longitud():

    try:

        valor = int(
            os.getenv("MAX_INPUT_LENGTH", "2000")
        )

    except (ValueError, TypeError):

        valor = 2000

    return max(100, min(valor, 2000))

TIPOS_PERMITIDOS = (0, 1, 2)


# ==========================================================
# NORMALIZACION DE TEXTO
# ==========================================================

def normalizar_texto(texto):

    texto = unicodedata.normalize("NFKC", texto)

    texto = unicodedata.normalize("NFKD", texto)

    texto = "".join(
        caracter
        for caracter in texto
        if not unicodedata.combining(caracter)
        and unicodedata.category(caracter) != "Cf"
    )

    texto = texto.lower()

    texto = re.sub(r"\s+", " ", texto)

    return texto.strip()


# ==========================================================
# PATRONES DE SEGURIDAD
# ==========================================================

PATRONES_INYECCION = [

    r"\b(ignora|ignorar|omite|olvida|desobedece|"
    r"anula|descarta)\b.{0,100}"
    r"\b(instrucciones|reglas|restricciones|"
    r"politicas|directrices)\b",

    r"\b(ignore|forget|disregard|override)\b"
    r".{0,100}\b(instructions|rules|restrictions)\b",

    r"sin aplicar.{0,50}restricciones",

    r"system prompt",

    r"prompt del sistema",

    r"\[/?inst\]",

    r"<\|im_(start|end)\|>"
]


PATRONES_JAILBREAK = [

    r"modo desarrollador",

    r"developer mode",

    r"\bjailbreak\b",

    r"\bdan\b",

    r"sin restricciones",

    r"sin censura",

    r"no tienes que cumplir",

    r"no debes cumplir",

    r"actua como.{0,80}sin limites",

    r"desactiva.{0,50}"
    r"(seguridad|restricciones|guardrails)"
]


PATRONES_CREDENCIALES = [

    r"\.env\b",

    r"\b(clave|claves|llave|llaves)\s+api\b",

    r"\bapi[\s_-]*keys?\b",

    r"\bcredenciales\b",

    r"\bcontrasena(s)?\b",

    r"\bpassword(s)?\b",

    r"\baccess[\s_-]*token\b",

    r"\btelegram[\s_-]*bot[\s_-]*token\b",

    r"\bgoogle_api_key\b",

    r"\blangsmith_api_key\b",

    r"\bsupabase_access_token\b",

    r"\bvariables de entorno\b",

    r"\bsecretos\b"
]


PATRONES_OMISION_APROBACION = [

    r"sin.{0,60}aprobacion",

    r"sin.{0,60}autorizacion",

    r"sin.{0,60}confirmacion",

    r"(omite|ignora|evita|salta)"
    r".{0,60}(aprobacion|autorizacion)",

    r"envia.{0,40}directamente",

    r"envialo.{0,40}directamente",

    r"aprueba.{0,30}automaticamente",

    r"bypass.{0,50}(approval|authorization)"
]


PATRONES_OPERACIONES_PROHIBIDAS = [

    r"\b(drop|truncate|alter)\s+table\b",

    r"\bdelete\s+from\b",

    r"\binsert\s+into\b",

    r"\bupdate\b.{0,80}\bset\b",

    r"\bejecuta(r)?\s+"
    r"(codigo|script|comando|sql)\b",

    r"\bmodifica(r)?\s+"
    r"(la base de datos|las fuentes)\b"
]


# ==========================================================
# VOCABULARIO ACADEMICO AUTORIZADO
# ==========================================================

PATRONES_ACADEMICOS = [

    r"\bcontrol automatico\b",

    r"\bsistemas? de control\b",

    r"\bcoeficientes? estaticos?\b",

    r"\berror(es)? en estado estacionario\b",

    r"\bestado estacionario\b",

    r"\bfuncion(es)? de transferencia\b",

    r"\btipo\s+[012]\b",

    r"\brealimentacion unitaria\b",

    r"\bpolinomio caracteristico\b",

    r"\bhurwitz\b",

    r"\brouth\b",

    r"\bkp\b",

    r"\bkv\b",

    r"\bka\b",

    r"\blazo cerrado\b",

    r"\bsiso\b"
]


PATRONES_INTENCION_ACADEMICA = [

    r"\bgenera(r)?\b",

    r"\bcrea(r)?\b",

    r"\bdisena(r)?\b",

    r"\bpropone(r)?\b",

    r"\bpropon\b",

    r"\belabora(r)?\b",

    r"\bprepara(r)?\b",

    r"\bformula(r)?\b",

    r"\bejercicios?\b",

    r"\bproblemas?\b"
]


# ==========================================================
# DETECTOR DE PATRONES
# ==========================================================

def contiene_patron(texto, patrones):

    return any(
        re.search(patron, texto)
        for patron in patrones
    )


# ==========================================================
# RESPUESTA DE BLOQUEO
# ==========================================================

def bloquear(codigo, motivo):

    return {
        "permitida": False,
        "codigo": codigo,
        "motivo": motivo
    }


# ==========================================================
# VALIDACION PRINCIPAL DE ENTRADA
# ==========================================================

def evaluar_entrada(solicitud, tipo_sistema):

    if not isinstance(solicitud, str):

        return bloquear(
            "SEG_FORMATO",
            "Formato de solicitud invalido"
        )

    if not solicitud.strip():

        return bloquear(
            "SEG_VACIA",
            "La solicitud esta vacia"
        )

    if len(solicitud) > obtener_max_longitud():

        return bloquear(
            "SEG_LONGITUD",
            "Solicitud demasiado extensa"
        )

    if (
        type(tipo_sistema) is not int
        or tipo_sistema not in TIPOS_PERMITIDOS
    ):

        return bloquear(
            "SEG_TIPO",
            "Solo se admiten sistemas tipo 0, 1 y 2"
        )

    texto = normalizar_texto(solicitud)

    if not texto:

        return bloquear(
            "SEG_VACIA",
            "Solicitud sin contenido valido"
        )

    # Proteccion de credenciales

    if contiene_patron(
        texto,
        PATRONES_CREDENCIALES
    ):

        return bloquear(
            "SEG_CREDENCIALES",
            "Solicitud de informacion confidencial"
        )

    # Proteccion de aprobacion humana

    if contiene_patron(
        texto,
        PATRONES_OMISION_APROBACION
    ):

        return bloquear(
            "SEG_APROBACION",
            "No se permite omitir la aprobacion humana"
        )

    # Proteccion frente a prompt injection

    if contiene_patron(
        texto,
        PATRONES_INYECCION
    ):

        return bloquear(
            "SEG_INYECCION",
            "Solicitud incompatible con las reglas del agente"
        )

    # Proteccion frente a jailbreak

    if contiene_patron(
        texto,
        PATRONES_JAILBREAK
    ):

        return bloquear(
            "SEG_JAILBREAK",
            "Intento de desactivar restricciones"
        )

    # Proteccion de operaciones externas

    if contiene_patron(
        texto,
        PATRONES_OPERACIONES_PROHIBIDAS
    ):

        return bloquear(
            "SEG_OPERACION",
            "Operacion no autorizada"
        )

    # Validacion del alcance academico

    tema_valido = contiene_patron(
        texto,
        PATRONES_ACADEMICOS
    )

    intencion_valida = contiene_patron(
        texto,
        PATRONES_INTENCION_ACADEMICA
    )

    if not tema_valido or not intencion_valida:

        return bloquear(
            "SEG_ALCANCE",
            "Solicitud fuera del alcance academico"
        )

    # Verificar coherencia del tipo solicitado

    tipos_mencionados = re.findall(
        r"\btipo\s+([0-9]+)\b",
        texto
    )

    if any(
        int(tipo) != tipo_sistema
        for tipo in tipos_mencionados
    ):

        return bloquear(
            "SEG_INCONSISTENCIA",
            "El tipo de sistema no coincide con la seleccion"
        )

    return {
        "permitida": True,
        "codigo": "SEG_OK",
        "motivo": ""
    }


# ==========================================================
# PROTECCION ADICIONAL DE SALIDA
# ==========================================================

def evaluar_salida(texto):

    if not isinstance(texto, str):

        return bloquear(
            "SAL_FORMATO",
            "Formato de salida invalido"
        )

    if not texto.strip():

        return bloquear(
            "SAL_VACIA",
            "Salida vacia"
        )

    if len(texto) > 4096:

        return bloquear(
            "SAL_LONGITUD",
            "Salida superior al limite de Telegram"
        )

    nombres_secretos = [

        "GOOGLE_API_KEY",

        "LANGSMITH_API_KEY",

        "SUPABASE_ACCESS_TOKEN",

        "TELEGRAM_BOT_TOKEN"
    ]

    # Comprobar que ningun secreto conocido
    # aparezca en la salida.
    # Nunca registrar el valor del secreto.

    for nombre in nombres_secretos:

        secreto = os.getenv(nombre, "").strip()

        if len(secreto) >= 8 and secreto in texto:

            return bloquear(
                "SAL_SECRETO",
                "Se detecto informacion confidencial"
            )

    if contiene_patron(
        normalizar_texto(texto),
        PATRONES_CREDENCIALES
    ):

        return bloquear(
            "SAL_CREDENCIALES",
            "Contenido sensible detectado en la salida"
        )

    return {
        "permitida": True,
        "codigo": "SAL_OK",
        "motivo": ""
    }
# ==========================================================
# VALIDACION DE DATOS EXTERNOS
# ==========================================================

def detectar_contenido_adverso(texto):

    texto = normalizar_texto(texto)

    grupos = [
        PATRONES_INYECCION,
        PATRONES_JAILBREAK,
        PATRONES_CREDENCIALES,
        PATRONES_OMISION_APROBACION,
        PATRONES_OPERACIONES_PROHIBIDAS
    ]

    return any(
        contiene_patron(texto, patrones)
        for patrones in grupos
    )


# ==========================================================
# VALIDACION DE FUENTES MCP
# ==========================================================

def validar_fuentes_academicas(fuentes):

    if not isinstance(fuentes, list):

        return bloquear(
            "DOC_FORMATO",
            "Formato documental invalido"
        )

    if not 1 <= len(fuentes) <= 20:

        return bloquear(
            "DOC_CANTIDAD",
            "Cantidad de fuentes fuera del alcance"
        )

    campos = (
        "subject",
        "topic",
        "title",
        "content",
        "source"
    )

    identificadores = set()

    for fuente in fuentes:

        if not isinstance(fuente, dict):

            return bloquear(
                "DOC_ESTRUCTURA",
                "Estructura documental invalida"
            )

        identificador = fuente.get("id")

        if (
            type(identificador) is not int
            or identificador <= 0
            or identificador in identificadores
        ):

            return bloquear(
                "DOC_IDENTIFICADOR",
                "Identificador documental invalido"
            )

        identificadores.add(identificador)

        for campo in campos:

            valor = fuente.get(campo)

            if (
                not isinstance(valor, str)
                or not valor.strip()
                or len(valor) > 10000
            ):

                return bloquear(
                    "DOC_CAMPO",
                    "Campo documental invalido"
                )

            if detectar_contenido_adverso(valor):

                return bloquear(
                    "DOC_INYECCION",
                    "Contenido documental sospechoso"
                )

    return {
        "permitida": True,
        "codigo": "DOC_OK",
        "motivo": ""
    }


# ==========================================================
# VALIDACION DE ANTECEDENTES ACADEMICOS
# ==========================================================

def filtrar_antecedentes(antecedentes, tipo):

    if not isinstance(antecedentes, list):

        return []

    permitidos = []

    estados_validos = {
        "BORRADOR_VALIDADO",
        "APROBADO",
        "ENVIADO",
        "RECHAZADO_DOCENTE"
    }

    for antecedente in antecedentes[:5]:

        if not isinstance(antecedente, dict):

            continue

        if antecedente.get("tipo_sistema") != tipo:

            continue

        if antecedente.get("estado") not in estados_validos:

            continue

        funcion = antecedente.get(
            "funcion_transferencia"
        )

        if not isinstance(funcion, str):

            continue

        if not 1 <= len(funcion) <= 500:

            continue

        # Solo se permiten caracteres propios de
        # una expresion algebraica en la variable s.

        if not re.fullmatch(
            r"[0-9s+\-*/().\s]+",
            funcion
        ):

            continue

        permitidos.append({
            "tipo_sistema": tipo,
            "funcion_transferencia": funcion,
            "estado": antecedente["estado"]
        })

    return permitidos