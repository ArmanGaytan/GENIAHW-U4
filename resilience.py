import os
import re
import asyncio

from dataclasses import dataclass


# ==========================================================
# CONFIGURACION SEGURA
# ==========================================================

def leer_entero(nombre, defecto, minimo, maximo):

    try:

        valor = int(
            os.getenv(nombre, str(defecto))
        )

    except (TypeError, ValueError):

        valor = defecto

    return max(
        minimo,
        min(valor, maximo)
    )


@dataclass(frozen=True)
class ConfiguracionEjecucion:

    timeout_modelo: int

    timeout_llamada: int

    max_reintentos: int

    max_generaciones: int

    max_iteraciones: int

    espera_base: int


def obtener_configuracion():

    timeout_modelo = leer_entero(
        "MODEL_TIMEOUT",
        120,
        30,
        180
    )

    return ConfiguracionEjecucion(

        timeout_modelo=timeout_modelo,

        timeout_llamada=timeout_modelo + 15,

        max_reintentos=leer_entero(
            "MAX_RETRIES",
            2,
            0,
            2
        ),

        max_generaciones=leer_entero(
            "MAX_GENERATIONS",
            2,
            1,
            3
        ),

        max_iteraciones=leer_entero(
            "MAX_ITERATIONS",
            5,
            1,
            10
        ),

        espera_base=leer_entero(
            "RETRY_BASE_DELAY",
            2,
            1,
            10
        )
    )


# ==========================================================
# CLASIFICACION DE ERRORES
# ==========================================================

def clasificar_error(error):

    nombre = type(error).__name__.lower()

    mensaje = str(error).lower()

    codigo = None

    # Revisar atributos habituales de excepciones HTTP.

    for atributo in (
        "status_code",
        "code",
        "status"
    ):

        valor = getattr(
            error,
            atributo,
            None
        )

        try:

            codigo = int(valor)

            break

        except (TypeError, ValueError):

            pass

    # Revisar respuesta HTTP, si esta disponible.

    respuesta = getattr(
        error,
        "response",
        None
    )

    if codigo is None and respuesta is not None:

        codigo = getattr(
            respuesta,
            "status_code",
            None
        )

    # Buscar un codigo conocido en el mensaje.
    # El mensaje original nunca se imprime.

    if codigo is None:

        coincidencia = re.search(
            r"\b(400|401|403|404|408|429|"
            r"500|502|503|504)\b",
            mensaje
        )

        if coincidencia:

            codigo = int(
                coincidencia.group(1)
            )

    # Errores que no deben reintentarse.

    if codigo == 429 or any(
        termino in mensaje
        for termino in (
            "resource_exhausted",
            "quota exceeded",
            "rate limit"
        )
    ):

        return {
            "categoria": "CUOTA",
            "reintentable": False,
            "codigo_http": codigo
        }

    if codigo in (401, 403):

        return {
            "categoria": "AUTENTICACION",
            "reintentable": False,
            "codigo_http": codigo
        }

    if codigo in (400, 404):

        return {
            "categoria": "SOLICITUD_INVALIDA",
            "reintentable": False,
            "codigo_http": codigo
        }

    # Errores temporales.

    if (
        isinstance(error, TimeoutError)
        or "timeout" in nombre
        or "timeout" in mensaje
        or "timed out" in mensaje
        or "deadline_exceeded" in mensaje
        or "deadline exceeded" in mensaje
        or codigo in (408, 504)
    ):

        return {
            "categoria": "TIMEOUT",
            "reintentable": True,
            "codigo_http": codigo
        }

    if (
        codigo in (500, 502, 503)
        or "unavailable" in mensaje
        or "overloaded" in mensaje
    ):

        return {
            "categoria": "SERVICIO_TEMPORAL",
            "reintentable": True,
            "codigo_http": codigo
        }

    return {
        "categoria": "DESCONOCIDO",
        "reintentable": False,
        "codigo_http": codigo
    }


# ==========================================================
# EXCEPCION CONTROLADA
# ==========================================================

class ErrorServicioControlado(Exception):

    def __init__(
        self,
        servicio,
        categoria,
        intentos
    ):

        self.servicio = servicio

        self.categoria = categoria

        self.intentos = intentos

        super().__init__(
            f"{servicio}: {categoria}; "
            f"intentos={intentos}"
        )


# ==========================================================
# EJECUCION CON RECUPERACION LIMITADA
# ==========================================================

async def ejecutar_con_reintentos(
    operacion,
    servicio,
    max_reintentos=2,
    timeout=135,
    espera_base=2
):

    max_reintentos = max(
        0,
        min(max_reintentos, 2)
    )

    intentos = 0

    for numero in range(
        max_reintentos + 1
    ):

        intentos += 1

        try:

            resultado = await asyncio.wait_for(
                operacion(),
                timeout=timeout
            )

            return resultado, intentos

        except Exception as error:

            clasificacion = clasificar_error(
                error
            )

            categoria = clasificacion[
                "categoria"
            ]

            print(
                f"{servicio}: "
                f"intento {intentos}; "
                f"fallo {categoria}",
                flush=True
            )

            hay_reintentos = (
                numero < max_reintentos
            )

            if (
                not clasificacion["reintentable"]
                or not hay_reintentos
            ):

                raise ErrorServicioControlado(
                    servicio,
                    categoria,
                    intentos
                ) from None

            espera = espera_base * (2 ** numero)

            print(
                f"{servicio}: "
                f"reintento en {espera} segundos",
                flush=True
            )

            await asyncio.sleep(espera)

    raise ErrorServicioControlado(
        servicio,
        "LIMITE_ALCANZADO",
        intentos
    )