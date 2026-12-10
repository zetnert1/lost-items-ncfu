from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from keyboards.keyboards import start_inline_keyboard

from motor.core import AgnosticDatabase as mdb

rt = Router()

@rt.message(Command('start'))
@rt.callback_query(F.data == 'main_menu')
async def cmd_start(message: Message, db: mdb):
    
    if isinstance(message, Message):
        method = message.answer
    elif isinstance(message, CallbackQuery):
        method = message.message.edit_text
    
    await method(f"""Привет! 👋
Добро пожаловать в бот «Потеряшки кампуса» СКФУ!

Здесь ты можешь сообщить о потерянной вещи, опубликовать информацию о найденном предмете или найти то, что потерял.

Давай поможем вещам вернуться к своим владельцам! ❤️

Выбери нужный раздел:""", 
                         reply_markup=await start_inline_keyboard())
    
    user = await db['users'].count_documents({"_id": message.from_user.id})
    if user == 0:
        await db['users'].insert_one({
            "_id": message.from_user.id,
            "user-name": message.from_user.username
        })
    else:
        ...
