import asyncio

import aiohttp
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import (
    Message
)
import aiosqlite
from aiogram import Bot
import asyncio

router = Router()

async def notifier (bot : Bot):
    while True:
        if subscribers:
            for user_id in list(subscribers):
                try:
                    await bot.send_message( user_id,'Повідомлення')
                except Exception:
                    pass
        await asyncio.sleep(10)


subscribers = set()

@router.message(Command('start'))
async def start(message: Message):
    await message.answer(
        "Привіт я бот"
    )

@router.message(Command('subscribe'))
async def subscribe(message: Message):
    user_id = message.from_user.id

    subscribers.add(user_id)
    await message.answer("Підписалися")


@router.message(Command('unsubscribe'))
async def unsubscribe(message: Message):
    user_id = message.from_user.id

    subscribers.discard(user_id)
    await message.answer("Відписалися")



@router.message(Command('subscribers'))
async def subscribers_cmd(message: Message):
    if not subscribers:
        await message.answer("Нема нікого")
        return

    text = 'Подписки:\n'
    for uid in subscribers:
        text += f'{uid}'
        await message.answer(text)
























#
# # ----
#
# DB_NAME = 'database.db'
# async def init_db():
#     async with aiosqlite.connect(DB_NAME) as db:
#         await db.execute("""
#                          CREATE TABLE IF NOT EXISTS users (
#                                                               id INTEGER PRIMARY KEY,
#                                                               full_name TEXT,
#                                                               age INTEGER
#                          )
#                          """)
#         await db.commit()
#
#
#
# async def add_user(full_name, age):
#     async with aiosqlite.connect(DB_NAME) as db:
#         await db.execute("INSERT INTO users (full_name,age) VALUES (?,?)", (full_name, age) )
#         await db.commit()
#
#
# async def get_user():
#     async with aiosqlite.connect(DB_NAME) as db:
#         cursor = await db.execute("SELECT full_name, age FROM users")
#         result  = await  cursor.fetchall()
#         return result
# #-----
# #
#
# @router.message(Command('start'))
# async def start(message: Message):
#     await init_db()
#     await message.answer(' привіт я бот магазін /reg AGE')
#
#
#
# @router.message(Command('reg'))
# async def reg(message: Message):
#     parts = message.text.strip().split()
#
#     if len(parts) != 2 or not parts[1].isdigit():
#         await message.answer(' Введено неправлеьно')
#         return
#     await add_user(message.from_user.full_name, int(parts[1]))
#
#     await message.answer("Все ок")
#
#
# @router.message(Command('users'))
# async def users(message: Message):
#     users = await get_user()
#
#     if not users:
#         await message.answer("В базе нет пользователя")
#         return
#
#     text = "Пользователі в базі:\n\n"
#     for full_name, age in users:
#         text+= f"{full_name}:    {age}\n"
#     await message.answer(text)


# ----
# async def get_product(product_id):
#     url = f'https://fakestoreapi.com/products/{product_id}'
#     async  with aiohttp.ClientSession() as session:
#         async with session.get(url) as resp:
#             if resp.status == 404:
#                 return None
#
#             data = await resp.json()
#             return data
#
#
# # ----
# @router.message(Command('start'))
# async def start(message: Message):
#     await message.answer(' привіт я бот магазін')
#     parse_mode = "HTML"
#
#
# @router.message(Command('product'))
# async def get_product_cmd(message: Message):
#     parts = message.text.strip().split()
#
#     if len(parts) != 2:
#         await message.answer("Ошібка")
#         return
#
#     product_id = parts[1]
#     if not product_id.isdigit():
#         await message.answer("Ошібка")
#         return
#
#     await message.answer("все ок, шукаю")
#
#     try:
#         product = await get_product(int(product_id))
#     except Exception:
#         await  message.answer("Не удалося знайти")
#         return
#
#     if product is None:
#         await  message.answer("ПОмилка, товара немає")
#         return
#
#     title = product.get('title', 'Без назви')
#     price = product.get('price', '0.00')
#     desc = product.get('description', 'Без description')
#     category = product.get('category', 'Без category')
#     image = product.get('image')
#
#     text = (
#         f"<b>{title}</b>\n\n"
#         f"Категорія: <i>{category}</i>\n"
#         f"Ціна: <b>{price}</b>\n"
#         f"{desc}"
#     )
#     # if image:
#     #     await message.answer_photo(photo=image, caption=text, parse_mode="HTML")
#     # else:
#     await message.answer(text, parse_mode="HTML")

# @router.message(Command('start'))
# async def start(message: Message, state: FSMContext):
#     await message.answer(' Почніть вводити дані')
#     await state.set_state(Form.name)

#
# @router.message(Command('cancle'))
# async def cancle(message: Message, state: FSMContext):
# await state.clear()
# await message.answer('Відміна')
#
#
# @router.message(Form.name, F.text)
# async def procces_name(message: Message, state: FSMContext):
# await state.update_data(name=message.text)
#
# await message.answer(' Ok, тепер введіть Ваш вік')
# await state.set_state(Form.age)
#
#
# @router.message(Form.age, F.text)
# async def procces_age(message: Message, state: FSMContext):
# await state.update_data(age=message.text)
#
# await message.answer(' Ok, тепер введіть елекьтронну пошту')
# await state.set_state(Form.email)
#
#
# @router.message(Form.email, F.text)
# async def procces_email(message: Message, state: FSMContext):
# await state.update_data(email=message.text)
#
# data = await  state.get_data()
# name = data["name"]
# age = data["age"]
# email = data["email"]
#
# await message.answer(f"Готово', {name}, {age}, {email}")
# await state.clear()
#
#
# @router.message(F.photo)
# async def proccess_photo(message: Message):
# photo = message.photo[-1]
# file_id = photo.file_id
#
# await message.answer(
#     f"Ви отправили фото{file_id}",
#     parse_mode="HTML"
# )
#
# await message.answer_photo(file_id, caption='Ваше фото')
#
#
# @router.message(F.video)
# async def process_video(message: Message):
# video = message.video
# file_id = video.file_id
# duration = video.duration
#
# await message.answer(
#     f"Ви надіслали відео\n"
#     f"ID: <code>{file_id}</code>\n"
#     f"Тривалість: {duration} сек",
#     parse_mode="HTML"
# )
#
# await message.answer_video(
#     video=file_id,
#     caption="Ваше відео"
# )
#
#
# @router.message(F.animation)
# async def process_animation(message: Message):
# animation = message.animation
#
# await message.answer(
#     f"Ви надіслали animation\n"
#     f"ID: <code>{animation.file_id}</code>\n",
#     parse_mode="HTML"
# )
#
# await message.answer_animation(
#     animation.file_id,
#     caption="Ваша animation"
# )
#
#
# @router.message(F.document)
# async def process_document(message: Message, bot: Bot):
# document = message.document
# file_id = document.file_id
#
# file = await bot.get_file(file_id)
# file_path = file.file_path
#
# local_path = f'downloads/{document.file_name}'
#
# await bot.download_file(file_path=file_path, destination=local_path)
#
# await message.answer('Файл збережено!')
#
# @router.message(Command('file'))
# async def send_file(message: Message):
# file = FSInputFile('files/example.txt')
#
# await message.answer_document(file)
# #
# def get_main_keyboard():
#     keyboard = InlineKeyboardMarkup(
#         inline_keyboard=[
#             [InlineKeyboardButton(text='/abaut', url='https://prom.ua')],
#             [InlineKeyboardButton(text='/help', callback_data='info_more')],
#         ]
#     )
#     return keyboard
#
#
# def get_keyboard():
#     keyboard = ReplyKeyboardMarkup(
#
#         keyboard=[
#             [KeyboardButton(text='O боте')],
#             [KeyboardButton(text='Прийняти замовлення'), KeyboardButton(text='Статус замовлення')]
#         ],
#         resize_keyboard=True,
#     )
#
#     return keyboard
#
#
# @router.message(Command("Start"))
# @router.message(F.text.lower() == 'старт')
# async def start(message: Message):
#     await message.answer("Привіт!", reply_markup=get_keyboard())
#
#
# @router.message(Command("help"))
# async def start(message: Message):
#     await message.answer("Команда:\n/start\n/help", reply_markup=get_main_keyboard())
#
#
# @router.callback_query(lambda q: q.data == 'info_more')
# async def info_more(callback: CallbackQuery):
#     await callback.message.answer('Ось інфа')
#     await callback.answer()
