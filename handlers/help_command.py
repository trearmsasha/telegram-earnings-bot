# handlers/help_command.py
from telegram import Update
from telegram.ext import ContextTypes

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "ℹ️ Помощь по боту:\n\n"
        "💰 Добавить доход - внесение данных о заработке\n"
        "📊 Статистика - просмотр статистики за периоды\n"
        "⚙️ Настройки - настройки валюты и управление данными\n\n"
        "Форматы данных:\n• Время: ЧЧ:ММ\n• Суммы: 123.45\n• Дата: ДД.ММ.ГГГГ"
    )
    await update.message.reply_text(help_text)
