from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from aiogram.enums import ButtonStyle
from aiogram.filters.callback_data import CallbackData

    
async def start_inline_keyboard():
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔍 Найти вещь", callback_data="search", style=ButtonStyle.PRIMARY)],
        [InlineKeyboardButton(text="🔴 Разместить объявление о находке", callback_data="place_found", style=ButtonStyle.PRIMARY)],
        [InlineKeyboardButton(text="🔵 Разместить объявление о пропаже", callback_data="place_lost", style=ButtonStyle.PRIMARY)],
        [InlineKeyboardButton(text="📝 Мои объявления", callback_data="my_announcements"), InlineKeyboardButton(text="ℹ️ Помощь", callback_data="help")]
    ])
    return markup


async def choice_type_announcements_kbd():
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔴 Доска найденных вещей", callback_data="board_found")],
        [InlineKeyboardButton(text="🔵 Доска потеряных вещей", callback_data="board_lost")],
        [InlineKeyboardButton(text="На главную", callback_data="main_menu")]
    ])
    return markup



async def reply_keyboard(btn: list[str], size):
    kbd = ReplyKeyboardBuilder()
    for text in btn:
        kbd.add(KeyboardButton(text=text))
    return kbd.adjust(*size).as_markup(resize_keyboard=True)


async def keyboard_for_announcements(ids: list, current_ann_id):
    
    current_ann_index = ids.index(current_ann_id)

    if current_ann_index == 0 and len(ids) != 1:
        markup = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Связаться", callback_data=f"contact_")],
            [InlineKeyboardButton(text=f"{current_ann_index+1}/{len(ids)}", callback_data="-"), InlineKeyboardButton(text=f"->", callback_data=f"next_{ids[current_ann_index+1]}")]
        ])
    elif current_ann_index == len(ids)-1 and len(ids) != 1:
        markup = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="Связаться", callback_data=f"contact_")],
                    [InlineKeyboardButton(text=f"<-", callback_data=f"back_{ids[current_ann_index-1]}"), InlineKeyboardButton(text=f"{current_ann_index+1}/{len(ids)}", callback_data="-")]
                ])
    elif len(ids) != 1:
        markup = InlineKeyboardMarkup(inline_keyboard=[
                            [InlineKeyboardButton(text="Связаться", callback_data=f"contact_")],
                            [InlineKeyboardButton(text=f"<-", callback_data=f"back_{ids[current_ann_index-1]}"), InlineKeyboardButton(text=f"{current_ann_index+1}/{len(ids)}", callback_data="-"), InlineKeyboardButton(text=f"->", callback_data=f"next_{ids[current_ann_index+1]}")]
                        ])
    elif len(ids) == 1:
        markup = InlineKeyboardMarkup(inline_keyboard=[
                            [InlineKeyboardButton(text="Связаться", callback_data=f"contact_")],
                            [InlineKeyboardButton(text=f"{current_ann_index+1}/{len(ids)}", callback_data="-")]
                        ])

    return markup


