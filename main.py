from os import getenv
import asyncio
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from handlers.routes import router  # Ваш імпорт роутера
from aiogram.fsm.storage.memory import MemoryStorage

load_dotenv()
TOKEN = getenv("BOT_TOKEN")


async def main():
    bot = Bot(token=TOKEN)

    # Створюємо диспетчер
    dp = Dispatcher(storage=MemoryStorage())

    # ОБОВ'ЯЗКОВО: реєструємо ваш роутер
    dp.include_router(router)

    print("Бот запущений...")
    await dp.start_polling(bot)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот вимкнений")
