import asyncio
import hashlib
from aiogram import Bot, Dispatcher, types, F
from aiogram.client.bot import DefaultBotProperties
from aiogram.types import Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

BOT_TOKEN = "8316457297:AAGmIrjNhfufboSiGkDv9FCvnTcQoSJf1nA"
CHANNEL_LINK = "https://t.me/peregonwiktraff"
CHANNEL_USERNAME = "peregonwiktraff"

# FreeKassa настройки
SHOP_ID = "64576"  # твой shop_id
SECRET_1 = "qo%6)v+i4CC7O2o"  # твой секретный ключ 1
PAYMENT_URL = "https://pay.freekassa.ru"  # адрес оплаты FreeKassa

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode="HTML")
)
dp = Dispatcher()

LESSONS = {
    1: "Здесь содержимое урока №1",
    2: "Здесь содержимое урока №2",
    3: "Здесь содержимое урока №3",
    4: "Здесь содержимое урока №4",
    5: "Здесь содержимое урока №5",
}

# Цены подписок
PRICES = {
    "standard": 199.00,
    "premium": 399.00,
    "mentorship": 999.00,
}

def subscription_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="Подписаться", url=CHANNEL_LINK)
    builder.button(text="Проверить подписку", callback_data="check_subscription")
    return builder.as_markup()

def lesson_keyboard(lesson_number: int, total: int):
    builder = InlineKeyboardBuilder()
    if lesson_number < total:
        builder.button(text="Далее", callback_data=f"next_lesson:{lesson_number + 1}")
    else:
        builder.button(text="Купить подписку", callback_data="buy_subscription")
    return builder.as_markup()

def buy_subscription_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="Стандарт - 199₽", callback_data="sub_standard")
    builder.button(text="Премиум - 399₽", callback_data="sub_premium")
    builder.button(text="Личное наставничество - 999₽", callback_data="sub_mentorship")
    return builder.as_markup()

def generate_payment_link(user_id: int, option: str) -> str:
    # Формируем уникальный order_id на основе user_id и опции
    order_id = f"{user_id}_{option}"
    amount = PRICES[option]
    sign_str = f"{SHOP_ID}:{amount}:{order_id}:{SECRET_1}"
    sign = hashlib.md5(sign_str.encode('utf-8')).hexdigest()
    link = (f"{PAYMENT_URL}?m={SHOP_ID}&oa={amount}&o={order_id}&s={sign}&currency=RUB")
    return link

async def check_subscription(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=f"@{CHANNEL_USERNAME}", user_id=user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False

@dp.message(F.text == "/start")
async def start_handler(message: Message):
    if await check_subscription(message.from_user.id):
        await message.answer(
            f"Урок 1 из {len(LESSONS)}:\n\n{LESSONS[1]}",
            reply_markup=lesson_keyboard(1, len(LESSONS))
        )
    else:
        await message.answer(
            "Пожалуйста, подпишитесь на наш канал для доступа к урокам.",
            reply_markup=subscription_keyboard()
        )

@dp.callback_query(F.data == "check_subscription")
async def check_subscription_handler(callback: types.CallbackQuery):
    if await check_subscription(callback.from_user.id):
        await callback.message.edit_text(
            f"Спасибо за подписку!\n\nУрок 1 из {len(LESSONS)}:\n\n{LESSONS[1]}",
            reply_markup=lesson_keyboard(1, len(LESSONS))
        )
    else:
        await callback.answer("Вы не подписаны на канал.", show_alert=True)

@dp.callback_query(F.data.startswith("next_lesson:"))
async def next_lesson_handler(callback: types.CallbackQuery):
    lesson_number = int(callback.data.split(":")[1])
    total = len(LESSONS)
    if lesson_number <= total:
        await callback.message.edit_text(
            f"Урок {lesson_number} из {total}:\n\n{LESSONS[lesson_number]}",
            reply_markup=lesson_keyboard(lesson_number, total)
        )
    else:
        await callback.answer("Это последний урок.", show_alert=True)

@dp.callback_query(F.data == "buy_subscription")
async def buy_subscription_handler(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "Выберите вариант подписки:",
        reply_markup=buy_subscription_keyboard()
    )

@dp.callback_query(F.data.startswith("sub_"))
async def subscription_option_handler(callback: types.CallbackQuery):
    option = callback.data[4:]  # убираем "sub_"
    if option not in PRICES:
        await callback.answer("Неизвестный вариант подписки.", show_alert=True)
        return
    payment_link = generate_payment_link(callback.from_user.id, option)
    text = (f"Вы выбрали подписку <b>{option.capitalize()}</b> стоимостью <b>{PRICES[option]} ₽</b>.\n"
            f"Нажмите кнопку ниже, чтобы перейти к оплате:")
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="Оплатить", url=payment_link)
    await callback.message.edit_text(text, reply_markup=keyboard.as_markup())

async def main():
    print("Бот запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
