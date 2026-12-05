import asyncio

from telegram_client import identificar_bot, obtener_chats


async def main():

    print("=" * 60)
    print("GENIAHW-U4 - Identificacion de Telegram")
    print("=" * 60)

    bot = await identificar_bot()

    print("Conexion con Telegram: OK")
    print("Nombre del bot:", bot.get("first_name"))
    print("Usuario del bot:", bot.get("username"))

    chats = await obtener_chats()

    print("\nCHATS PRIVADOS ENCONTRADOS")
    print("-" * 60)

    for chat in chats:

        print("Chat ID:", chat["chat_id"])
        print("Tipo:", chat["type"])

    print("-" * 60)
    print("Total de chats:", len(chats))

    if not chats:
        print("Envia un mensaje al bot y repite la prueba.")

    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())