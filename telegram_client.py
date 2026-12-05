import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env", override=True)


def obtener_token():
    """Obtiene el token privado del bot de Telegram."""

    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()

    if not token:
        raise ValueError("Falta TELEGRAM_BOT_TOKEN")

    return token


async def consultar_telegram(metodo, parametros=None):
    """Realiza una consulta controlada a Telegram Bot API."""

    metodos_permitidos = {
        "getMe",
        "getUpdates",
        "sendMessage"
    }

    if metodo not in metodos_permitidos:
        raise ValueError("Metodo Telegram no autorizado")

    token = obtener_token()

    url = f"https://api.telegram.org/bot{token}/{metodo}"

    try:
        async with httpx.AsyncClient(timeout=20) as cliente:

            respuesta = await cliente.post(
                url,
                json=parametros or {}
            )

            datos = respuesta.json()

    except (httpx.HTTPError, ValueError):
        raise RuntimeError(
            "Error de comunicacion con Telegram"
        ) from None

    if not respuesta.is_success or not datos.get("ok"):
        raise RuntimeError(
            f"Telegram rechazo la solicitud. "
            f"Codigo HTTP: {respuesta.status_code}"
        )

    return datos["result"]


async def identificar_bot():
    """Verifica la identidad del bot."""

    return await consultar_telegram("getMe")


async def obtener_chats():
    """Identifica chats privados que escribieron al bot."""

    actualizaciones = await consultar_telegram(
        "getUpdates",
        {"limit": 100, "timeout": 0}
    )

    chats = {}

    for actualizacion in actualizaciones:

        mensaje = actualizacion.get("message", {})
        chat = mensaje.get("chat", {})

        if chat.get("type") == "private":

            chat_id = chat["id"]

            chats[chat_id] = {
                "chat_id": chat_id,
                "type": chat["type"]
            }

    return list(chats.values())

def obtener_chat_autorizado():
    """Obtiene el identificador del chat autorizado."""

    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()

    if not chat_id:
        raise ValueError("Falta TELEGRAM_CHAT_ID")

    if not chat_id.isdigit():
        raise ValueError("Chat ID invalido")

    if int(chat_id) <= 0:
        raise ValueError("Chat ID fuera de rango")

    return int(chat_id)


async def enviar_ejercicio_telegram(
    mensaje: str,
    aprobado: bool = False
):
    """Envia un ejercicio al chat privado autorizado."""

    # Guardrail 1: aprobacion humana obligatoria
    if aprobado is not True:
        raise PermissionError(
            "Envio bloqueado: falta aprobacion humana"
        )

    # Guardrail 2: validacion del contenido
    if not isinstance(mensaje, str):
        raise ValueError("El mensaje debe ser texto")

    mensaje = mensaje.strip()

    if not mensaje:
        raise ValueError("El mensaje esta vacio")

    if len(mensaje) > 4096:
        raise ValueError(
            "El mensaje supera el limite de Telegram"
        )

    # Guardrail 3: destinatario fijo
    chat_id = obtener_chat_autorizado()

    resultado = await consultar_telegram(
        "sendMessage",
        {
            "chat_id": chat_id,
            "text": mensaje
        }
    )

    return {
        "enviado": True,
        "message_id": resultado["message_id"],
        "aprobacion_verificada": True
    }

