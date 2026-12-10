import datetime
from bson.objectid import ObjectId

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.filters import StateFilter
from aiogram.types import ReplyKeyboardRemove, InputMediaPhoto

from motor.core import AgnosticDatabase as mdb

from keyboards.keyboards import reply_keyboard, keyboard_for_announcements, choice_type_announcements_kbd

call = Router()

ncfu_frames = ["1 Корпус", "9 Корпус", "22 Корпус", "17 Корпус", "Отмена"]

class CreateAnnouncementFound(StatesGroup):
    name = State()
    description = State()
    photo = State()
    frame = State()
    audience = State()
    decision = State()


class CreateAnnouncementLost(StatesGroup):
    name = State()
    description = State()
    photo = State()
    frame = State()
    audience = State()
    decision = State()


#/// СОЗДАНИЕ ОБЪЯВЛЕНИЯ О НАЙДЕННОЙ ВЕЩИ ///
@call.callback_query(StateFilter(None), F.data == 'place_found')
async def start_create_announcement(callback: CallbackQuery, db: mdb, state: FSMContext):
    await callback.message.answer("Отлично! Напиши какую вещь ты нашел(-а)", reply_markup=await reply_keyboard(["Отмена"], (1, )))
    await callback.answer()
    await state.set_state(CreateAnnouncementFound.name)

@call.message(StateFilter('*'), F.text.casefold() == 'отмена')
async def cancel_add_info(message: Message, db: mdb, state: FSMContext):
    current_state = await state.get_state()
    if current_state == None:
        return
    await state.clear()
    await message.delete()
    await message.answer("Создание объявления отменено", reply_markup=ReplyKeyboardRemove())

@call.message(CreateAnnouncementFound.name, F.text)
async def add_name_announcement(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    await state.update_data(name=message.text)
    await message.answer("Отлично! Теперь напиши описание вещи, или нажми кнопку пропустить", reply_markup=await reply_keyboard(["Пропустить", "Отмена"], (1, )))
    await state.set_state(CreateAnnouncementFound.description)


@call.message(CreateAnnouncementFound.description, F.text)
async def add_desc_announcement(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    if message.text == "Пропустить":
        desc = ""
    else:
        desc = message.text
    await state.update_data(desc=desc)
    await message.answer("Отлично! Теперь отправь фото вещи", reply_markup=await reply_keyboard(["Отмена"], (1, )))
    await state.set_state(CreateAnnouncementFound.photo)


@call.message(CreateAnnouncementFound.photo, F.photo)
async def add_photo_announcement(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    await state.update_data(photo=message.photo[-1].file_id)
    await message.answer("Отлично! Теперь выбери корпус, в котором ты нашел(-а) вещь: ", reply_markup=await reply_keyboard(ncfu_frames, (2, )))
    await state.set_state(CreateAnnouncementFound.frame)

@call.message(CreateAnnouncementFound.frame, F.text.in_(ncfu_frames))
async def add_frame_announcement(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    await state.update_data(frame=message.text)
    await message.answer("Отлично! Теперь напиши аудиторию, в которой ты нашел(-а) вещь: ", reply_markup=await reply_keyboard(["Отмена"], (1, )))
    await state.set_state(CreateAnnouncementFound.audience)

@call.message(CreateAnnouncementFound.audience, F.text)
async def wait_decision_announcement(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    await state.update_data(aud=message.text)
    data = await state.get_data()
    await message.answer_photo(data["photo"], caption=f'{data["name"]}\n\n{data["desc"]}\n{data["frame"]}. Аудитория: {message.text}', reply_markup=await reply_keyboard(["Опубликовать", "Отмена"], (2, )))
    await state.set_state(CreateAnnouncementFound.decision)


@call.message(CreateAnnouncementFound.decision, (F.text == "Опубликовать"))
async def finish_create_announcement(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    data = await state.get_data()
    
    if message.text == "Опубликовать":
        await db["announcements"].insert_one({
            'user_id': message.from_user.id,
            'username': message.from_user.username,
            'announcements': {
                'type': '✅ Найденная вещь',
                'status': 'active',
                'name': data["name"],
                'description': data["desc"],
                'photo_id': data["photo"],
                'frame': data["frame"],
                'audience': data["aud"],
                'datetime': datetime.datetime.today().strftime("%d.%m.%y %H:%M")
            }
        })
    await state.clear()
    await message.answer('🎉 Объявление успешно опубликовано! Теперь другие студенты смогут увидеть его в разделе «Найти вещь».', reply_markup=ReplyKeyboardRemove())


#/// СОЗДАНИЕ ОБЪЯВЛЕНИЯ О ПРОПАЖЕ ВЕЩИ ПОЛЬЗОВАТЕЛЯ ///
@call.callback_query(StateFilter(None), F.data == 'place_lost')
async def start_create_announcement_lost(callback: CallbackQuery, db: mdb, state: FSMContext):
    await callback.message.answer("Напиши какую вещь ты потерял(-а)?", reply_markup=await reply_keyboard(["Отмена"], (1, )))
    await callback.answer()
    await state.set_state(CreateAnnouncementLost.name)


@call.message(CreateAnnouncementLost.name, F.text)
async def add_name_announcement_lost(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    await state.update_data(name=message.text)
    await message.answer("Хорошо! Теперь опиши свою вещь. Также можешь написать какие-либо пожелания", reply_markup=await reply_keyboard(["Пропустить", "Отмена"], (1, )))
    await state.set_state(CreateAnnouncementLost.description)


@call.message(CreateAnnouncementLost.description, F.text)
async def add_desc_announcement_lost(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    if message.text == "Пропустить":
        desc = ""
    else:
        desc = message.text
    await state.update_data(desc=desc)
    await message.answer("Отлично! Теперь отправь фото своей вещи", reply_markup=await reply_keyboard(["Отмена"], (1, )))
    await state.set_state(CreateAnnouncementLost.photo)


@call.message(CreateAnnouncementLost.photo, F.photo)
async def add_photo_announcement_lost(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    await state.update_data(photo=message.photo[-1].file_id)
    await message.answer("Хорошо! Теперь выбери корпус, в котором или на территории которого ты потерял(-а) вещь: ", reply_markup=await reply_keyboard(ncfu_frames, (2, )))
    await state.set_state(CreateAnnouncementLost.frame)

@call.message(CreateAnnouncementLost.frame, F.text.in_(ncfu_frames))
async def add_frame_announcement_lost(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    await state.update_data(frame=message.text)
    await message.answer("Отлично! Теперь введи аудиторию, в которой ты потерял(-а) вещь: ", reply_markup=await reply_keyboard(["Отмена"], (1, )))
    await state.set_state(CreateAnnouncementLost.audience)

@call.message(CreateAnnouncementLost.audience, F.text)
async def wait_decision_announcement(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    await state.update_data(aud=message.text)
    data = await state.get_data()
    await message.answer_photo(data["photo"], caption=f'{data["name"]}\n\n{data["desc"]}\n{data["frame"]}. Аудитория: {message.text}', reply_markup=await reply_keyboard(["Опубликовать", "Отмена"], (2, )))
    await state.set_state(CreateAnnouncementLost.decision)


@call.message(CreateAnnouncementLost.decision, (F.text == "Опубликовать"))
async def finish_create_announcement_lost(message: Message, db: mdb, state: FSMContext):
    await message.delete()
    data = await state.get_data()
    if message.text == "Опубликовать":
            await db["announcements"].insert_one({
                'user_id': message.from_user.id,
                'username': message.from_user.username,
                'announcements': {
                    'type': '❌ Потеряная вещь',
                    'status': 'active',
                    'name': data["name"],
                    'description': data["desc"],
                    'photo_id': data["photo"],
                    'frame': data["frame"],
                    'audience': data["aud"],
                    'datetime': datetime.datetime.today().strftime("%d.%m.%y %H:%M")
                }
            })
    await state.clear()
    await message.answer('🎉 Объявление успешно опубликовано! Теперь другие студенты смогут увидеть его в разделе «Найти вещь».', reply_markup=ReplyKeyboardRemove())


@call.callback_query(StateFilter(None), F.data == 'search')
async def choice_type_announcements(callback: CallbackQuery, db: mdb):
    await callback.message.edit_text('Выбери, какие объявления ты хочешь промотреть:', reply_markup=await choice_type_announcements_kbd())
    await callback.answer()


@call.callback_query(StateFilter(None), F.data == 'board_found')
async def search_found_announcements(callback: CallbackQuery, db: mdb):
    announcements = await db["announcements"].find({'announcements.type': '✅ Найденная вещь'}).to_list()
    
    if len(announcements) == 0:
        await callback.message.answer("Объявлений пока что нет 😢")
        await callback.answer()
    
    else:
        global ids
        ids = []
        for an in announcements:
            ids.append(str(an["_id"]))
        
        announcement = await db["announcements"].find_one({"_id": ObjectId(ids[0])})
        await callback.message.answer_photo(announcement["announcements"]["photo_id"], caption=f'СТАТУС: {announcement["announcements"]["type"]}\n\n{announcement["announcements"]["name"]}\n\n{announcement["announcements"]["description"]}\n{announcement["announcements"]["frame"]}. Аудитория: {announcement["announcements"]["audience"]}\n\n⏱️Время размещения объявления: {announcement["announcements"]["datetime"]}', 
                                        reply_markup=await keyboard_for_announcements(ids, ids[0]))
    

@call.callback_query(StateFilter(None), F.data.startswith('next_'))
async def handler_next_to_announcements(callback: CallbackQuery, db: mdb):
    ann_id = callback.data.split('_')[1]
    
    announcement = await db["announcements"].find_one({"_id": ObjectId(ann_id)})
    await callback.message.edit_media(InputMediaPhoto(media=announcement["announcements"]["photo_id"], caption=f'СТАТУС: {announcement["announcements"]["type"]}\n\n{announcement["announcements"]["name"]}\n\n{announcement["announcements"]["description"]}\n{announcement["announcements"]["frame"]}. Аудитория: {announcement["announcements"]["audience"]}\n\n⏱️Время размещения объявления: {announcement["announcements"]["datetime"]}'), 
                                            reply_markup=await keyboard_for_announcements(ids, ann_id))

@call.callback_query(StateFilter(None), F.data.startswith('back_'))
async def handler_back_to_announcements(callback: CallbackQuery, db: mdb):
    ann_id = callback.data.split('_')[1]
    
    announcement = await db["announcements"].find_one({"_id": ObjectId(ann_id)})
    await callback.message.edit_media(InputMediaPhoto(media=announcement["announcements"]["photo_id"], caption=f'СТАТУС: {announcement["announcements"]["type"]}\n\n{announcement["announcements"]["name"]}\n\n{announcement["announcements"]["description"]}\n{announcement["announcements"]["frame"]}. Аудитория: {announcement["announcements"]["audience"]}\n\n⏱️Время размещения объявления: {announcement["announcements"]["datetime"]}'), 
                                            reply_markup=await keyboard_for_announcements(ids, ann_id))


@call.callback_query(StateFilter(None), F.data == 'board_lost')
async def search_lost_announcements(callback: CallbackQuery, db: mdb):
    announcements = await db["announcements"].find({'announcements.type': '❌ Потеряная вещь'}).to_list()
    if len(announcements) == 0:
        await callback.message.answer("Объявлений пока что нет 😢")
        await callback.answer()
    
    else:
        global ids
        ids = []
        for an in announcements:
            ids.append(str(an["_id"]))
        
        announcement = await db["announcements"].find_one({"_id": ObjectId(ids[0])})
        await callback.message.answer_photo(announcement["announcements"]["photo_id"], caption=f'СТАТУС: {announcement["announcements"]["type"]}\n\n{announcement["announcements"]["name"]}\n\n{announcement["announcements"]["description"]}\n{announcement["announcements"]["frame"]}. Аудитория: {announcement["announcements"]["audience"]}\n\n⏱️Время размещения объявления: {announcement["announcements"]["datetime"]}', 
                                        reply_markup=await keyboard_for_announcements(ids, ids[0]))
        
        