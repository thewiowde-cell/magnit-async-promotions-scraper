import asyncio
import aiohttp
from pathlib import Path
from aiogram.filters import Command
from aiogram.enums import ParseMode
from aiogram import Bot, Dispatcher, F, types
from aiogram.client.default import DefaultBotProperties
from scraper import get_moscow_parameters, get_spb_parameters
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, FSInputFile


token_path = Path(__file__).resolve().parent.parent / 'token.txt'

TOKEN = token_path.read_text(encoding='utf-8').strip()

bot = Bot(
    token=TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML,)
)
dp = Dispatcher()


@dp.message(Command('start'))
async def start(message: types.Message):
    start_buttons = ['Moscow', 'Saint-Petersburg']
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=button) for button in start_buttons]
        ],
        resize_keyboard=True
    )

    await message.answer(
        "Select a city",
        reply_markup=keyboard,
    )


@dp.message(F.text == 'Moscow')
async def moscow_city(message: types.Message):
    await message.answer("⏳ Get current discounts in Moscow...")

    async with aiohttp.ClientSession() as session:
        csv_path = await get_moscow_parameters(session=session)

    document = FSInputFile(csv_path)
    await message.answer_document(document, caption="Magnit Discounts - Moscow")
    await asyncio.to_thread(Path(csv_path).unlink, missing_ok=True)


@dp.message(F.text == 'Saint-Petersburg')
async def saint_Petersburg_city(message: types.Message):
    await message.answer("⏳ Get current discounts in St. Petersburg...")

    async with aiohttp.ClientSession() as session:
        csv_path = await get_spb_parameters(session=session)

    document = FSInputFile(csv_path)
    await message.answer_document(document, caption="Magnit Discounts - St. Petersburg")
    await asyncio.to_thread(Path(csv_path).unlink, missing_ok=True)


async def main():
    await dp.start_polling(bot, polling_timeout=60)


if __name__ == '__main__':
    asyncio.run(main())
