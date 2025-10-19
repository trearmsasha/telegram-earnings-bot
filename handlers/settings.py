# handlers/settings.py
from telegram import Update
from telegram.ext import ContextTypes
from keyboards.settings import settings_keyboard

async def settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    await query.edit_message_text("⚙️ Настройки\n\nВыберите действие:", reply_markup=settings_keyboard())
