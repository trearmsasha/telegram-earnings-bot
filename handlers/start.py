# handlers/start.py
from telegram import Update
from telegram.ext import ContextTypes
from keyboards.main_menu import main_menu_keyboard

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text(
        f"Привет, {user.first_name}! 👋\nЯ бот для учета заработков.\nВыберите действие:",
        reply_markup=main_menu_keyboard()
    )
