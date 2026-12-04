import os
from dotenv import load_dotenv, find_dotenv
import asyncio

from aiogram.client.session.aiohttp import AiohttpSession 
from aiogram import Bot, Dispatcher

from motor.motor_asyncio import AsyncIOMotorClient
from motor.core import AgnosticDatabase as mdb

from handlers.main_routers import rt
from handlers.response_callback import call

load_dotenv(find_dotenv())
TOKEN = os.getenv('BOT_TOKEN')

dp = Dispatcher()

async def main():
    session = AiohttpSession(proxy=f"socks5://{os.getenv('MY_PROXY')}")
    bot = Bot(token=str(TOKEN), session=session)
    dp.include_router(rt)
    dp.include_router(call)
    
    cluster = AsyncIOMotorClient(f'mongodb://{os.getenv("USER_NAME")}:{os.getenv("PASSWORD")}@ac-hyshnmd-shard-00-00.nxgzulo.mongodb.net:27017,ac-hyshnmd-shard-00-01.nxgzulo.mongodb.net:27017,ac-hyshnmd-shard-00-02.nxgzulo.mongodb.net:27017/?ssl=true&replicaSet=atlas-sehpt9-shard-0&authSource=admin')
    db = cluster["ncfu-db"]
    print('Starting...')
    await dp.start_polling(bot, db=db)
    
if __name__ == "__main__":
    asyncio.run(main())
