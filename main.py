
import logging
import sqlite3
from aiogram import Bot, Dispatcher, types
from aiogram.utils.executor import start_webhook
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup

API_TOKEN = "8582788595:AAHj_xUlF4XSfgYd56_gmguqfSzzKM36ggM"
CHANNEL_USERNAME = "@Xorazm_ish_bozor1"
ADMIN_ID = 7858117466

WEBHOOK_HOST = "https://your-app-name.onrender.com"
WEBHOOK_PATH = f"/webhook/{API_TOKEN}"
WEBHOOK_URL = f"{WEBHOOK_HOST}{WEBHOOK_PATH}"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

# DATABASE
conn = sqlite3.connect("users.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    hdp INTEGER DEFAULT 0,
    omon INTEGER DEFAULT 0
)
""")
conn.commit()

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    user_id = message.from_user.id
    cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    conn.commit()

    member = await bot.get_chat_member(CHANNEL_USERNAME, user_id)
    
    if member.status in ["member", "administrator", "creator"]:
        keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
        keyboard.add("HDP LC", "Omon School")
        await message.answer("Bo'limni tanlang:", reply_markup=keyboard)
    else:
        keyboard = InlineKeyboardMarkup()
        keyboard.add(InlineKeyboardButton("Obuna bo'lish", url="https://t.me/Xorazm_ish_bozor1"))
        keyboard.add(InlineKeyboardButton("Tekshirish", callback_data="check"))
        await message.answer("Avval kanalga obuna bo'ling:", reply_markup=keyboard)

@dp.callback_query_handler(lambda c: c.data == "check")
async def check(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    member = await bot.get_chat_member(CHANNEL_USERNAME, user_id)

    if member.status in ["member", "administrator", "creator"]:
        keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
        keyboard.add("HDP LC", "Omon School")
        await bot.send_message(user_id, "Rahmat! Tanlang:", reply_markup=keyboard)
    else:
        await callback.answer("Hali obuna bo'lmagansiz!", show_alert=True)

@dp.message_handler(lambda m: m.text == "HDP LC")
async def hdp(m: types.Message):
    cursor.execute("UPDATE users SET hdp = hdp + 1 WHERE user_id=?", (m.from_user.id,))
    conn.commit()
    await m.answer("HDP LC formasi:\nhttps://forms.gle/f6ZiQtiqCAH1CLy87")

@dp.message_handler(lambda m: m.text == "Omon School")
async def omon(m: types.Message):
    cursor.execute("UPDATE users SET omon = omon + 1 WHERE user_id=?", (m.from_user.id,))
    conn.commit()
    await m.answer("Omon School formasi:\nhttps://forms.gle/97m9hCsBFovYKKrX7")

@dp.message_handler(commands=['admin'])
async def admin_panel(m: types.Message):
    if m.from_user.id == ADMIN_ID:
        total = cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        hdp_total = cursor.execute("SELECT SUM(hdp) FROM users").fetchone()[0] or 0
        omon_total = cursor.execute("SELECT SUM(omon) FROM users").fetchone()[0] or 0

        text = f"""
👥 Foydalanuvchilar: {total}
📊 HDP LC bosilgan: {hdp_total}
📊 Omon School bosilgan: {omon_total}
"""
        await m.answer(text)

async def on_startup(dp):
    await bot.set_webhook(WEBHOOK_URL)

async def on_shutdown(dp):
    await bot.delete_webhook()

if __name__ == "__main__":
    start_webhook(
        dispatcher=dp,
        webhook_path=WEBHOOK_PATH,
        on_startup=on_startup,
        on_shutdown=on_shutdown,
        skip_updates=True,
        host="0.0.0.0",
        port=8000,
    )
