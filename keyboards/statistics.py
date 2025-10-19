# keyboards/statistics.py
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def statistics_keyboard():
    keyboard = [
        [InlineKeyboardButton("📈 Сегодня", callback_data="stats_today")],
        [InlineKeyboardButton("📅 Неделя", callback_data="stats_week")],
        [InlineKeyboardButton("🗓️ Месяц", callback_data="stats_month")],
        [InlineKeyboardButton("📅 Выбрать даты", callback_data="stats_custom")],
        [InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]
    ]
    return InlineKeyboardMarkup(keyboard)
