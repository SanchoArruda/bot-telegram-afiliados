import asyncio
import logging
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from config import config
from handlers import start, handle_message, status

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def build_app():
    app = ApplicationBuilder().token(config.TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    return app


async def main() -> None:
    if not config.TELEGRAM_TOKEN:
        raise RuntimeError("TELEGRAM_TOKEN não definido no .env")

    while True:
        try:
            app = build_app()
            logger.info("Bot iniciado. Aguardando mensagens...")
            async with app:
                await app.start()
                await app.updater.start_polling()
                await asyncio.sleep(float("inf"))
        except Exception as e:
            logger.error(f"Erro: {e}. Reconectando em 10s...")
            await asyncio.sleep(10)


if __name__ == "__main__":
    asyncio.run(main())
