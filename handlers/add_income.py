# handlers/add_income.py
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from datetime import datetime
import uuid

# Временное хранилище для данных пользователей
user_states = {}

# Импортируем данные почасовой оплаты
from handlers.hourly_rate import user_hourly_rates

async def add_income(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    user_states[user_id] = {
        'step': 'waiting_start_time',
        'data': {}
    }
    
    keyboard = [
        [InlineKeyboardButton("🕚 11:00", callback_data="start_time_11:00")],
        [InlineKeyboardButton("✏️ Ввести свое время", callback_data="input_custom_start_time")],
        [InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]
    ]
    
    await query.edit_message_text(
        "💰 Добавление дохода\n\n"
        "🕐 Введите время НАЧАЛА работы:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_time_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    # Проверяем, что пользователь в процессе добавления дохода
    if user_id not in user_states:
        await query.edit_message_text("❌ Сессия устарела. Начните заново.")
        return
    
    data = query.data
    
    if data == "start_time_11:00":
        # Сохраняем время начала 11:00
        user_states[user_id]['data']['start_time'] = "11:00"
        user_states[user_id]['step'] = 'waiting_card_tips'
        
        await query.edit_message_text(
            "✅ Время начала сохранено: 11:00\n\n"
            "💳 Введите сумму чаевых на карту (формат 00.00):\n\n"
            "Пример: 150.50 или 200.00"
        )
    
    elif data == "input_custom_start_time":
        user_states[user_id]['step'] = 'waiting_custom_start_time'
        await query.edit_message_text(
            "✏️ Введите время НАЧАЛА работы (формат ЧЧ:ММ):\n\n"
            "Пример: 08:30 или 14:45\n"
            "Диапазон: 00:00 - 23:59"
        )

async def handle_custom_start_time_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    if user_id not in user_states or user_states[user_id]['step'] != 'waiting_custom_start_time':
        return
    
    text = update.message.text.strip()
    
    # Валидация времени
    try:
        # Проверяем формат ЧЧ:ММ
        if len(text) != 5 or text[2] != ':':
            raise ValueError("Неверный формат")
        
        hours = int(text[:2])
        minutes = int(text[3:])
        
        if hours < 0 or hours > 23 or minutes < 0 or minutes > 59:
            raise ValueError("Неверное время")
        
        # Сохраняем время начала
        user_states[user_id]['data']['start_time'] = text
        user_states[user_id]['step'] = 'waiting_card_tips'
        
        await update.message.reply_text(
            f"✅ Время начала сохранено: {text}\n\n"
            "💳 Введите сумму чаевых на карту (формат 00.00):\n\n"
            "Пример: 150.50 или 200.00"
        )
        
    except ValueError:
        await update.message.reply_text(
            "❌ Неверный формат времени!\n\n"
            "Введите время в формате ЧЧ:ММ\n"
            "Пример: 08:30 или 14:45\n\n"
            "Попробуйте снова:"
        )

async def handle_card_tips_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    if user_id not in user_states or user_states[user_id]['step'] != 'waiting_card_tips':
        return
    
    text = update.message.text.strip()
    
    # Валидация суммы
    try:
        amount = float(text)
        if amount < 0 or amount > 200000:
            raise ValueError("Сумма вне диапазона")
        
        # Сохраняем чаевые на карту
        user_states[user_id]['data']['card_tips'] = amount
        user_states[user_id]['step'] = 'waiting_banquet_tips'
        
        await update.message.reply_text(
            f"✅ Чаевые на карту: {amount:.2f} PLN\n\n"
            "🎉 Введите сумму чаевых с банкета (формат 00.00):\n\n"
            "Пример: 100.00 или 75.50"
        )
        
    except ValueError:
        await update.message.reply_text(
            "❌ Неверный формат суммы!\n\n"
            "Введите число в формате 00.00\n"
            "Пример: 150.50 или 200.00\n"
            "Максимум: 200000.00\n\n"
            "Попробуйте снова:"
        )

async def handle_banquet_tips_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    if user_id not in user_states or user_states[user_id]['step'] != 'waiting_banquet_tips':
        return
    
    text = update.message.text.strip()
    
    try:
        amount = float(text)
        if amount < 0 or amount > 200000:
            raise ValueError("Сумма вне диапазона")
        
        user_states[user_id]['data']['banquet_tips'] = amount
        user_states[user_id]['step'] = 'waiting_daily_utarg'
        
        await update.message.reply_text(
            f"✅ Чаевые с банкета: {amount:.2f} PLN\n\n"
            "📊 Введите дневной утарг (формат 00.00):\n\n"
            "Пример: 300.00 или 250.50\n\n"
            "ℹ️ Эта сумма НЕ входит в общий доход, только для статистики"
        )
        
    except ValueError:
        await update.message.reply_text(
            "❌ Неверный формат суммы!\n\n"
            "Введите число в формате 00.00\n"
            "Пример: 100.00 или 75.50\n"
            "Максимум: 200000.00\n\n"
            "Попробуйте снова:"
        )

async def handle_daily_utarg_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    if user_id not in user_states or user_states[user_id]['step'] != 'waiting_daily_utarg':
        return
    
    text = update.message.text.strip()
    
    try:
        amount = float(text)
        if amount < 0 or amount > 200000:
            raise ValueError("Сумма вне диапазона")
        
        user_states[user_id]['data']['daily_utarg'] = amount
        user_states[user_id]['step'] = 'waiting_cash_tips'
        
        await update.message.reply_text(
            f"✅ Дневной утарг: {amount:.2f} PLN\n\n"
            "💵 Введите наличные чаевые (формат 00.00):\n\n"
            "Пример: 50.00 или 25.50"
        )
        
    except ValueError:
        await update.message.reply_text(
            "❌ Неверный формат суммы!\n\n"
            "Введите число в формате 00.00\n"
            "Пример: 300.00 или 250.50\n"
            "Максимум: 200000.00\n\n"
            "Попробуйте снова:"
        )

async def handle_cash_tips_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    if user_id not in user_states or user_states[user_id]['step'] != 'waiting_cash_tips':
        return
    
    text = update.message.text.strip()
    
    try:
        amount = float(text)
        if amount < 0 or amount > 200000:
            raise ValueError("Сумма вне диапазона")
        
        # Сохраняем наличные чаевые
        user_states[user_id]['data']['cash_tips'] = amount
        user_states[user_id]['step'] = 'waiting_end_time'
        
        await update.message.reply_text(
            f"✅ Наличные чаевые: {amount:.2f} PLN\n\n"
            "🕐 Введите время ОКОНЧАНИЯ работы (формат ЧЧ:ММ):\n\n"
            "Пример: 20:00 или 23:30"
        )
        
    except ValueError:
        await update.message.reply_text(
            "❌ Неверный формат суммы!\n\n"
            "Введите число в формате 00.00\n"
            "Пример: 50.00 или 25.50\n"
            "Максимум: 200000.00\n\n"
            "Попробуйте снова:"
        )

async def handle_end_time_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    if user_id not in user_states or user_states[user_id]['step'] != 'waiting_end_time':
        return
    
    text = update.message.text.strip()
    
    # Валидация времени окончания
    try:
        # Проверяем формат ЧЧ:ММ
        if len(text) != 5 or text[2] != ':':
            raise ValueError("Неверный формат")
        
        hours = int(text[:2])
        minutes = int(text[3:])
        
        if hours < 0 or hours > 23 or minutes < 0 or minutes > 59:
            raise ValueError("Неверное время")
        
        # Сохраняем время окончания
        user_states[user_id]['data']['end_time'] = text
        
        # Завершаем ввод данных
        income_data = user_states[user_id]['data']
        income_data['id'] = str(uuid.uuid4())
        income_data['date'] = datetime.now().strftime("%d.%m.%Y")
        income_data['timestamp'] = datetime.now().isoformat()
        
        # Рассчитываем общее время работы
        start_time = income_data.get('start_time', '00:00')
        end_time = income_data.get('end_time', '00:00')
        
        # Расчет времени работы
        try:
            start_h, start_m = map(int, start_time.split(':'))
            end_h, end_m = map(int, end_time.split(':'))
            
            total_minutes = (end_h * 60 + end_m) - (start_h * 60 + start_m)
            if total_minutes < 0:
                total_minutes += 24 * 60  # если работа перешла через полночь
                
            work_hours = total_minutes // 60
            work_minutes = total_minutes % 60
            work_duration = f"{work_hours}ч {work_minutes}м"
            
            # Расчет часов в десятичном формате для почасовой оплаты
            work_hours_decimal = total_minutes / 60.0
            income_data['work_hours'] = work_hours_decimal
        except:
            work_duration = "рассчитывается"
            work_hours_decimal = 0
            income_data['work_hours'] = 0
        
        # Расчет от дневного утарга
        daily_utarg = income_data.get('daily_utarg', 0)
        card_tips = income_data.get('card_tips', 0)
        utarg_after_card = daily_utarg - card_tips
        two_percent_from_utarg = utarg_after_card * 0.02
        
        # Рассчитываем общий доход (чаевые + 2% от утарга после вычета карточных чаевых)
        total_income = (
            income_data.get('card_tips', 0) +
            income_data.get('banquet_tips', 0) + 
            income_data.get('cash_tips', 0) +
            two_percent_from_utarg
        )
        income_data['total_income'] = total_income
        
        # Сохраняем данные в базу
        from database.json_manager import add_income
        add_income(user_id, income_data)
        
        # Расчет почасовой оплаты (если установлена ставка)
        hourly_info = ""
        if user_id in user_hourly_rates:
            try:
                # Извлекаем число из строки "25.50 PLN/час"
                hourly_rate_str = user_hourly_rates[user_id].split()[0]
                hourly_rate_value = float(hourly_rate_str)
                
                hourly_earnings = work_hours_decimal * hourly_rate_value
                hourly_info = f"⏰ Почасовая оплата: {hourly_earnings:.2f} PLN ({hourly_rate_value:.2f} PLN/час × {work_hours_decimal:.1f}ч)\n"
            except:
                hourly_info = ""
        
        # Очищаем состояние
        del user_states[user_id]
        
        await update.message.reply_text(
            f"✅ Доход успешно добавлен!\n\n"
            f"📊 Итоги:\n"
            f"🕐 Начало работы: {income_data.get('start_time', 'N/A')}\n"
            f"🕐 Окончание работы: {income_data.get('end_time', 'N/A')}\n"
            f"⏱️ Время работы: {work_duration}\n\n"
            f"{hourly_info}"
            f"💳 Чаевые на карту: {income_data.get('card_tips', 0):.2f} PLN\n"
            f"🎉 Чаевые с банкета: {income_data.get('banquet_tips', 0):.2f} PLN\n"
            f"📊 Дневной утарг: {income_data.get('daily_utarg', 0):.2f} PLN\n"
            f"💵 Наличные чаевые: {income_data.get('cash_tips', 0):.2f} PLN\n\n"
            f"📈 Расчет от утарга:\n"
            f"• Утарг после карты: {utarg_after_card:.2f} PLN\n"
            f"• 2% от утарга: {two_percent_from_utarg:.2f} PLN\n\n"
            f"💰 Общий доход: {total_income:.2f} PLN\n\n"
            f"Дата: {income_data['date']}"
        )
        
    except ValueError:
        await update.message.reply_text(
            "❌ Неверный формат времени!\n\n"
            "Введите время в формате ЧЧ:ММ\n"
            "Пример: 20:00 или 23:30\n\n"
            "Попробуйте снова:"
        )
