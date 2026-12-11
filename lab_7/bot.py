from telegram.ext import Application, MessageHandler, filters
from handlers import echo, start


def create_bot(token):
    """Створює та налаштовує Telegram-бота."""

    application = Application.builder().token(token).build()

    application.add_handler(
        MessageHandler(filters.COMMAND, start)
    )

    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, echo)
    )

    return application
