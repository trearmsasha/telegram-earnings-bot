# main.py
import logging
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters
from handlers.start import start
from handlers.add_income import add_income, handle_time_selection
from handlers.statistics import statistics
from handlers.settings import settings
from handlers.navigation import back_to_main
from handlers.currency import currency_settings
from handlers.data_management import data_management
from handlers.hourly_rate import hourly_rate, set_hourly_rate, show_hourly_rate
from handlers.message_handler import handle_all_messages
import config

logging.basicConfig(level=logging.INFO)

def main():
    application = Application.builder().token(config.TOKEN).build()
    
    # Обработчики команд
    application.add_handler(CommandHandler("start", start))
    
    # Обработчики callback кнопок
    application.add_handler(CallbackQueryHandler(add_income, pattern="add_income"))
    application.add_handler(CallbackQueryHandler(handle_time_selection, pattern="start_time_11:00"))
    application.add_handler(CallbackQueryHandler(handle_time_selection, pattern="input_custom_start_time"))
    application.add_handler(CallbackQueryHandler(statistics, pattern="statistics"))
    application.add_handler(CallbackQueryHandler(settings, pattern="settings"))
    application.add_handler(CallbackQueryHandler(back_to_main, pattern="back_to_main"))
    application.add_handler(CallbackQueryHandler(currency_settings, pattern="currency_settings"))
    application.add_handler(CallbackQueryHandler(data_management, pattern="data_management"))
    application.add_handler(CallbackQueryHandler(hourly_rate, pattern="hourly_rate"))
    application.add_handler(CallbackQueryHandler(set_hourly_rate, pattern="set_hourly_rate"))
    application.add_handler(CallbackQueryHandler(show_hourly_rate, pattern="show_hourly_rate"))
    
    # Обработчики статистики
    application.add_handler(CallbackQueryHandler(statistics, pattern="stats_today"))
    application.add_handler(CallbackQueryHandler(statistics, pattern="stats_week"))
    application.add_handler(CallbackQueryHandler(statistics, pattern="stats_month"))
    application.add_handler(CallbackQueryHandler(statistics, pattern="stats_custom"))
    
    # Обработчики валюты
    application.add_handler(CallbackQueryHandler(currency_settings, pattern="currency_pln"))
    application.add_handler(CallbackQueryHandler(currency_settings, pattern="currency_usd"))
    application.add_handler(CallbackQueryHandler(currency_settings, pattern="currency_eur"))
    
    # Обработчики управления данными
    application.add_handler(CallbackQueryHandler(data_management, pattern="reset_all"))
    application.add_handler(CallbackQueryHandler(data_management, pattern="reset_date"))
    application.add_handler(CallbackQueryHandler(data_management, pattern="confirm_reset_all"))
    
    # Обработчики сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_all_messages))
    
    logging.info("Бот запущен")
    
    # Запускаем polling (старый стиль без asyncio.run)
    application.run_polling()

if __name__ == "__main__":
    main()
