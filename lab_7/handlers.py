async def start(update, context):
    """Обробляє команду /start."""

    await update.message.reply_text(
        "Привіт! Я Echo Bot.\n"
        "Надішли мені повідомлення, і я повторю його!"
    )


async def echo(update, context):
    """Повторює повідомлення користувача."""

    user_message = update.message.text

    await update.message.reply_text(user_message)
