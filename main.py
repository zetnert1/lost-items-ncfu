import asyncio
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

from handlers.main_routers import rt
from handlers.response_callback import call


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("lost-items-ncfu")

dp = Dispatcher(storage=MemoryStorage())
dp.include_router(rt)
dp.include_router(call)


def required_setting(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(
            f"Не задана обязательная настройка {name}. "
            "Заполните её в файле .env рядом с main.py."
        )
    return value


async def main() -> None:
    token = required_setting("BOT_TOKEN")
    mongo_uri = required_setting("MONGODB_URI")
    database_name = os.getenv("MONGODB_DATABASE", "ncfu-db").strip() or "ncfu-db"
    proxy_url = os.getenv("PROXY_URL", "").strip()

    mongo = AsyncIOMotorClient(
        mongo_uri,
        serverSelectionTimeoutMS=10_000,
        connectTimeoutMS=10_000,
    )

    try:
        await mongo.admin.command("ping")
        logger.info("Подключение к MongoDB установлено")

        session = AiohttpSession(proxy=proxy_url) if proxy_url else AiohttpSession()
        async with Bot(token=token, session=session) as bot:
            logger.info("Бот запущен; ожидаю сообщения")
            await dp.start_polling(
                bot,
                db=mongo[database_name],
                allowed_updates=dp.resolve_used_update_types(),
            )
    finally:
        mongo.close()
        logger.info("Соединение с MongoDB закрыто")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Остановка по запросу пользователя")
