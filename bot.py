import os
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.enums import ParseMode

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Токен бота и ID группы
BOT_TOKEN = os.getenv('8553544238:AAEwlt19gj51EhGEJUQwLDvTN-99tcNENPc')
GROUP_ID = os.getenv('-1003446201344')  # ID группы "Delaware RP Admins"

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN, parse_mode=ParseMode.HTML)
dp = Dispatcher()

# Создаем состояния
class Form(StatesGroup):
    waiting_for_appeal = State()

# Создаем клавиатуру
def get_main_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Отправить обращение в тех раздел")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    return keyboard

# Обработчик команды !начать
@dp.message(Command("начать"))
async def cmd_start(message: types.Message):
    user_name = message.from_user.first_name
    await message.answer(
        f"Привет, {user_name}, как я могу помочь?",
        reply_markup=get_main_keyboard()
    )

# Обработчик кнопки "Отправить обращение в тех раздел"
@dp.message(F.text == "Отправить обращение в тех раздел")
async def start_appeal(message: types.Message, state: FSMContext):
    await message.answer("Введите обращение:")
    await state.set_state(Form.waiting_for_appeal)

# Обработчик текста обращения
@dp.message(Form.waiting_for_appeal)
async def process_appeal(message: types.Message, state: FSMContext):
    appeal_text = message.text
    
    # Отправляем подтверждение пользователю
    await message.answer(f"Ваше сообщение отправлено. Сообщение: {appeal_text}")
    
    # Отправляем обращение в группу
    try:
        await bot.send_message(
            chat_id=GROUP_ID,
            text=f"<b>Новое обращение от @{message.from_user.username}:</b>\n\n{appeal_text}"
        )
        logger.info(f"Обращение отправлено в группу от пользователя {message.from_user.id}")
    except Exception as e:
        logger.error(f"Ошибка при отправке в группу: {e}")
        await message.answer("Произошла ошибка при отправке обращения. Попробуйте позже.")
    
    await state.clear()

# Основная функция
async def main():
    logger.info("Бот запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
