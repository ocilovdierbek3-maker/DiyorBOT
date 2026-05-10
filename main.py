import asyncio
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import FSInputFile
from config import TOKEN
from downloader import download_content

bot = Bot(token=TOKEN)
dp = Dispatcher()
user_requests = {}

@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer("Привет! Я готов качать из TikTok, Instagram и YouTube.\nПришли ссылку и выбери формат:")

@dp.message(F.text)
async def handle_text(message: types.Message):
    if message.text.startswith("/"): return
    user_requests[message.from_user.id] = message.text
    
    kb = InlineKeyboardBuilder()
    kb.row(
        types.InlineKeyboardButton(text="🎬 Видео", callback_data="v"),
        types.InlineKeyboardButton(text="🎵 Музыка", callback_data="a"),
        types.InlineKeyboardButton(text="🖼 Фото", callback_data="p")
    )
    await message.answer("Что именно нужно?", reply_markup=kb.as_markup())

@dp.callback_query(F.data.in_({"v", "a", "p"}))
async def download(call: types.Callback_query):
    query = user_requests.get(call.from_user.id)
    modes = {"v": "video", "a": "audio", "p": "photo"}
    mode = modes[call.data]
    
    status = await call.message.edit_text("⏳ Загружаю... Пожалуйста, подожди.")
    
    try:
        paths = await asyncio.to_thread(download_content, query, mode)
        
        for path in paths:
            if os.path.exists(path):
                file = FSInputFile(path)
                ext = path.split('.')[-1].lower()
                
                # Отправляем в зависимости от расширения
                if ext in ['jpg', 'jpeg', 'png', 'webp']:
                    await bot.send_photo(call.from_user.id, file)
                elif ext in ['mp4', 'mov', 'webm']:
                    await bot.send_video(call.from_user.id, file)
                else:
                    await bot.send_document(call.from_user.id, file)
                
                os.remove(path) # Удаляем файл с компьютера после отправки
                
        await status.delete()
    except Exception as e:
        await call.message.answer(f"Ошибка при скачивании. Проверь ссылку или тип контента!")

async def main():
    print("Бот запущен! (Видео + Аудио + Фото)")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())