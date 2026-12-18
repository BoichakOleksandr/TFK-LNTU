import os

from dotenv import load_dotenv
from bot import create_bot


def main():
    """Головна функція програми."""

    load_dotenv()

    token = os.getenv("BOT_TOKEN")

    if not token:
        raise ValueError(
            "Токен не знайдено! Перевір файл .env"
        )

    application = create_bot(token)

    print("Echo Bot успішно запущений!")

    application.run_polling()


if __name__ == "__main__":
    main()
