# handlers/message_handler.py
from telegram import Update
from telegram.ext import ContextTypes
from handlers.add_income import handle_custom_start_time_input, handle_card_tips_input, handle_banquet_tips_input, handle_daily_utarg_input, handle_cash_tips_input, handle_end_time_input, user_states
from handlers.hourly_rate import handle_hourly_rate_input
from handlers.data_management import handle_reset_date_input
from handlers.statistics import handle_custom_dates_input

async def handle_all_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text.strip()
    
    # Проверяем контекст почасовой оплаты
    if context.user_data.get('waiting_for_hourly_rate'):
        await handle_hourly_rate_input(update, context)
        return
    
    # Проверяем контекст сброса по дате
    if context.user_data.get('waiting_for_reset_date'):
        await handle_reset_date_input(update, context)
        return
    
    # Проверяем контекст выбора дат для статистики
    if context.user_data.get('waiting_for_custom_dates'):
        await handle_custom_dates_input(update, context)
        return
    
    # Проверяем контекст добавления дохода
    if user_id in user_states:
        current_step = user_states[user_id]['step']
        
        if current_step == 'waiting_custom_start_time':
            await handle_custom_start_time_input(update, context)
        elif current_step == 'waiting_card_tips':
            await handle_card_tips_input(update, context)
        elif current_step == 'waiting_banquet_tips':
            await handle_banquet_tips_input(update, context)
        elif current_step == 'waiting_daily_utarg':
            await handle_daily_utarg_input(update, context)
        elif current_step == 'waiting_cash_tips':
            await handle_cash_tips_input(update, context)
        elif current_step == 'waiting_end_time':
            await handle_end_time_input(update, context)
        return
    
    # Если нет активного контекста
    await update.message.reply_text(
        "Выберите действие в меню 👆"
    )
