import signal
import asyncio
import logging
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

from application.country_service import CountryService
from infrastructure.local_country_repo import LocalCountryRepository
from infrastructure.sqlite_storage import UserSettingsStorage
from presentation.telegram_handlers import router


BOT_TOKEN = "9125173800:AAGmSMrFVsRlYcbaVrWCp-WSZLbwDI_fQsE"

BOTGATE_API_KEY = "bg_live_8a3ac5e216bcebb79ab38c0570afd99c"
BOTGATE_BOT_ID = "bot_LP9DVmthBFd2"

WEBHOOK_BASE_URL = "https://equally-auspicious-diver.cloudpub.ru"
WEBHOOK_PATH = "/webhook"
WEBHOOK_SECRET = "my-secret"

WEB_SERVER_HOST = "0.0.0.0"
WEB_SERVER_PORT = 8080


class BotGateSession(AiohttpSession):
    """AiohttpSession с заголовком Authorization для BotGate."""

    def __init__(self, *args, api_key: str, **kwargs):
        self._botgate_api_key = api_key
        super().__init__(*args, **kwargs)

    async def create_session(self):
        session = await super().create_session()
        session.headers["Authorization"] = f"Bearer {self._botgate_api_key}"
        return session


async def on_startup(bot: Bot) -> None:
    webhook_url = f"{WEBHOOK_BASE_URL}{WEBHOOK_PATH}"
    await bot.set_webhook(
        url=webhook_url,
        secret_token=WEBHOOK_SECRET,
        drop_pending_updates=True,
    )
    logging.info("Webhook установлен на %s", webhook_url)


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    repository = LocalCountryRepository(Path(__file__).parent / "data" / "countries.json")
    settings_storage = UserSettingsStorage(Path(__file__).parent / "settings.db")
    service = CountryService(repository)

    botgate_api = TelegramAPIServer(
        base=f"https://bot-gate.ru/api/v1/bots/{BOTGATE_BOT_ID}/{{method}}",
        file=f"https://bot-gate.ru/api/v1/bots/{BOTGATE_BOT_ID}/file/{{path}}",
    )

    session = BotGateSession(
        api=botgate_api,
        api_key=BOTGATE_API_KEY,
    )

    bot = Bot(token=BOT_TOKEN, session=session)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    dp["service"] = service
    dp["settings"] = settings_storage

    app = web.Application()
    SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
    ).register(app, path=WEBHOOK_PATH)

    app.on_startup.append(lambda _: on_startup(bot))
    setup_application(app, dp, bot=bot)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host=WEB_SERVER_HOST, port=WEB_SERVER_PORT)
    await site.start()

    logging.info("Веб-сервер запущен на %s:%s", WEB_SERVER_HOST, WEB_SERVER_PORT)
    logging.info("Webhook URL: %s%s", WEBHOOK_BASE_URL, WEBHOOK_PATH)

    stop_event = asyncio.Event()

    def _stop_handler():
        logging.info("Получен сигнал остановки, завершаем работу...")
        stop_event.set()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, _stop_handler)
        except NotImplementedError:
            pass

    try:
        await stop_event.wait()
    finally:
        logging.info("Закрываем сессию бота...")
        await bot.session.close()
        await asyncio.sleep(0.3)

        logging.info("Останавливаем веб-сервер...")
        await runner.cleanup()
        logging.info("Сервер остановлен.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Выход по Ctrl+C")