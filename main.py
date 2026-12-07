import asyncio
import logging
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from application.country_service import CountryService
from infrastructure.rest_countries_api import RestCountriesApiRepository
from infrastructure.sqlite_storage import UserSettingsStorage
from presentation.telegram_handlers import router


BOT_TOKEN = "9125173800:AAGmSMrFVsRlYcbaVrWCp-WSZLbwDI_fQsE"


async def main() -> None:
    """Инициализация и запуск бота."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    repository = RestCountriesApiRepository()
    settings_storage = UserSettingsStorage(Path(__file__).parent / "settings.db")

    service = CountryService(repository)

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    dp["service"] = service
    dp["settings"] = settings_storage

    try:
        logging.info("Бот запускается...")
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        logging.info("Бот остановлен.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Выход по Ctrl+C")