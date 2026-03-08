import asyncio
from pydoc import describe
import aiohttp

from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton

from datetime import datetime
from aiogram import Router, F
from aiogram.filters import Command, CommandStart,or_f
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
    ReplyKeyboardMarkup,
    KeyboardButton
)
import aiosqlite
from aiogram import Bot
import asyncio

from forms.user import Form, CloseOrder, FormNotes

router = Router()

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="➕ Додати замовлення"),
            KeyboardButton(text="📦 Мої замовлення"),
        ],
        [
            KeyboardButton(text="📝 Додати замітки"),
            KeyboardButton(text="📭 Ваші замітки")

        ]
    ],
    resize_keyboard=True
)




# main_keyboard = ReplyKeyboardMarkup(
#     keyboard=[
#         [KeyboardButton(text="/add"), KeyboardButton(text="/order")]
#     ],
#     resize_keyboard=True,
#     is_persistent=True
# )


@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        f"Меню бота\n\n",
        reply_markup=main_keyboard
    )








# ----
#/Creating a database
DB_NAME = 'database.db'
async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
                         CREATE TABLE IF NOT EXISTS users (
                                                              id INTEGER PRIMARY KEY,
                                                              user_id TEXT,
                                                              full_name TEXT,
                                                              tel TEXT,
                                                              date TEXT,
                                                              description TEXT,
                                                              state INTEGER DEFAULT 0,
                                                              close_description TEXT
                         )
                           
                         """)
        await db.execute("""CREATE TABLE IF NOT EXISTS notes( id INTEGER PRIMARY KEY, text TEXT,  user_id TEXT)
                         """)
        await db.commit()



#/Data writing function in the database
async def add_user(user_id, full_name, tel, description):
    now = datetime.now()
    year = now.year
    month = now.month
    day = now.day
    date = f"{year}-{month}-{day}"
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT INTO users (user_id, full_name, tel, date, description ) VALUES (?,?,?,?,?)",
                         (user_id, full_name, tel, date, description) )
        await db.commit()




async def add_note(note: str, user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO notes(text, user_id) VALUES(?,?)",
            (note,user_id)
        )
        await db.commit()


async def view_note(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(f"SELECT id, text FROM notes WHERE user_id = {user_id}")
        result = await  cursor.fetchall()
        return result



#-----
# async def close_order_db(order_id):
#     async with aiosqlite.connect(DB_NAME) as db:
#         await db.execute( "UPDATE users SET state = 1 WHERE id = ?", (order_id,) )
#         await db.commit()

async def close_order_db(order_id, close_description):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET state = 1, close_description = ? WHERE id = ?",
            (close_description, order_id)
        )
        await db.commit()

async def get_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(f"SELECT id, full_name, tel, date, description FROM users WHERE state = 0 AND user_id = {user_id}")
        result  = await  cursor.fetchall()
        return result

async def delete_note_by_id(note_id: int):
    # Убедитесь, что db определена внутри функции или передается
    async with aiosqlite.connect(DB_NAME) as db:
        # Параметр (note_id,) — это кортеж. Запятая обязательна!
        await db.execute("DELETE FROM notes WHERE id = ?", (int(note_id),))
        await db.commit()


@router.message(Command('reg'))
async def reg(message: Message):
    parts = message.text.strip().split()

    await add_user(message.from_user.full_name, int(parts[1]))

    await message.answer("Все ок")


@router.message(or_f(Command('add'), F.text == "➕ Додати замовлення"))
async def add(message: Message, state: FSMContext):
    await init_db()
    await message.answer(f"Давай додамо нове замовлення:\n\nВведи імя:")
    await state.set_state(Form.full_name)
    await state.update_data(user_id=message.from_user.id)


@router.message(Form.full_name, F.text)
async def procces_name(message: Message, state: FSMContext):
    await state.update_data(full_name=message.text)

    await message.answer(' Ok, тепер введіть телефон')
    await state.set_state(Form.tel)

@router.message(Form.tel, F.text)
async def procces_tel(message: Message, state: FSMContext):
    await state.update_data(tel=message.text)

    await message.answer(' Ok, тепер введіть опис/примітку')
    await state.set_state(Form.description)


@router.message(Form.description, F.text)
async def procces_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    data = await  state.get_data()
    full_name= data["full_name"]
    tel = data["tel"]
    description = data["description"]
    user_id = data["user_id"]

    await add_user(user_id, full_name, tel, description)
    await message.answer(f"Готово!!!'\n, {full_name},\n\n {tel},\n {description}")
    await state.clear()
    await message.answer(
        "Меню:",
        reply_markup=main_keyboard
    )


#

#

@router.message(or_f(Command('order'), F.text == "📦 Мої замовлення"))
async def order(message: Message):
    users = await get_user(message.from_user.id)

    if not users:
        await message.answer("Не має закритих відкритих замовлень ")
        return

    text = "Відкрите замовлення  "
    for id, full_name, tel, date, description in users:
        text += (
            f"ID  ({id})\n"
            f"{full_name}\n\n{tel}\n{date}\n{description}\n\n"

        )
    # await message.answer(text)

    # 🔥 кнопка під повідомленням
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(
                    text="✅ Закрити замовлення",
                    callback_data=f"close_order:{id}"
                )]
            ]
        )

        await message.answer(text, reply_markup=kb)
        text = "Відкрите замовлення  "


@router.callback_query(F.data.startswith("close_order:"))
async def close_order(callback: CallbackQuery, state: FSMContext):
    await callback.answer()

    order_id = int(callback.data.split(":")[1])

    await state.update_data(order_id=order_id)

    await callback.message.answer("Введіть опис закриття замовлення:")
    await state.set_state(CloseOrder.description)


@router.message(CloseOrder.description, F.text)
async def procces_close_description(message: Message, state: FSMContext):
    data = await state.get_data()

    order_id = data["order_id"]
    close_description = message.text

    await close_order_db(order_id, close_description)

    await message.answer("✅ Замовлення закрито")

    await state.clear()

    await message.answer(
        "Меню:",
        reply_markup=main_keyboard
    )


@router.message(or_f(Command('add_notes'), F.text == "📝 Додати замітки"))
async def add_notes(message: Message, state: FSMContext):
    await message.answer(f"Давай додамо нову замітку:\n")
    # await state.update_data(user_id=message.from_user.id)
    await state.set_state(FormNotes.notes)

@router.message(FormNotes.notes)
async def save_notes(message: Message, state: FSMContext):

    await init_db()
    await add_note(message.text, message.from_user.id)
    await message.answer("✅ Замітку збережено")
    await state.clear()
    await message.answer(
        "Меню:",
        reply_markup=main_keyboard
    )


@router.message(or_f(Command('view_note'), F.text == "📭 Ваші замітки"))
async def view_notes(message: Message):
    notes = await view_note(message.from_user.id)

    if not notes:
        await message.answer("У вас немає заміток.")
        return

    builder = InlineKeyboardBuilder()

    for note in notes:
        # note[0] - это id, note[1] - это текст замітки
        note_id = note[0]
        note_text = note[1]

        builder.row(InlineKeyboardButton(
            text=f"🗑 {note_text}",
            callback_data=f"delete_note_{note_id}"
        ))

    await message.answer(
        "Натисніть на замітку, щоб видалити її:",
        reply_markup=builder.as_markup()
    )

@router.callback_query(F.data.startswith("delete_note_"))
async def process_delete_note(callback: CallbackQuery):
    # Извлекаем ID и сразу конвертируем в int
    try:
        note_id = int(callback.data.replace("delete_note_", ""))
        await delete_note_by_id(note_id)
        await callback.answer("Замітку видалено")
        await callback.message.delete()
        await view_notes(callback.message)
    except Exception as e:
        print(f"Помилка при видаленні: {e}")
        await callback.answer("Помилка при видаленні", show_alert=True)



# @router.callback_query(F.data.startswith("close_order:"))
# async def close_order(callback: CallbackQuery):
#     await callback.answer()
#     order_id = int(callback.data.split(":")[1])
#     # await close_order_db(order_id)
#
#     # 🔥 редагуємо повідомлення і прибираємо кнопку
#     await callback.message.edit_text(
#         callback.message.text + "\n\n✅ Замовлення закрито"
#     )
#     await state.clear()
#
#
# async def close(order_id):
#     @router.message(CloseOrder.description, F.text)
#     async def procces_description(message: Message, state: FSMContext):
#         await state.update_data(description=message.text)
#         await close_order_db(order_id, CloseOrder.description)

# ----
#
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
