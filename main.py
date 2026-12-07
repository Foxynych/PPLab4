from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from application.country_service import CountryService
from infrastructure.rest_countries_api import RestCountriesApiRepository
from infrastructure.sqlite_storage import UserSettingsStorage
from presentation.telegram_handlers import router

async def main():
    bot = Bot(token="YOUR_TOKEN")
    dp = Dispatcher(storage=MemoryStorage())

    # Composition root: внедрение зависимостей
    repository = RestCountriesApiRepository()
    settings_storage = UserSettingsStorage(Path(__file__).parent / "settings.db")
    service = CountryService(repository)

    dp.include_router(router)
    # Передаём сервис в хэндлеры через middleware или напрямую
    await dp.start_polling(bot, service=service, settings=settings_storage)