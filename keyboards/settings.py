# keyboards/settings.py
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def settings_keyboard():
    keyboard = [
        [InlineKeyboardButton("💰 Валюта", callback_data="currency_settings")],
        [InlineKeyboardButton("⏰ Почасовая оплата", callback_data="hourly_rate")],
        [InlineKeyboardButton("🗑️ Управление данными", callback_data="data_management")],
        [InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]
    ]
    return InlineKeyboardMarkup(keyboard)
