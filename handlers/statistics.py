# handlers/statistics.py
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from keyboards.statistics import statistics_keyboard
from datetime import datetime
from database.json_manager import load_user_data

async def statistics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    data = query.data
    
    if data == "statistics":
        # Главное меню статистики
        await query.edit_message_text(
            "📊 Статистика\n\nВыберите период:",
            reply_markup=statistics_keyboard()
        )
    elif data == "stats_today":
        today_incomes = get_today_incomes(user_id)
        today = datetime.now().strftime("%d.%m.%Y")
        
        total_income = sum(income.get('total_income', 0) for income in today_incomes)
        total_hours = sum(income.get('work_hours', 0) for income in today_incomes)
        records_count = len(today_incomes)
        
        if records_count == 0:
            await query.edit_message_text(
                f"📊 Статистика за сегодня:\n\n"
                f"📅 Дата: {today}\n"
                f"💰 Общий доход: 0.00 PLN\n"
                f"⏱️ Отработано часов: 0\n"
                f"📈 Записей: 0\n\n"
                f"ℹ️ Данные отсутствуют\n"
                f"Добавьте первую запись через '💰 Добавить доход'",
                reply_markup=statistics_keyboard()
            )
        else:
            await query.edit_message_text(
                f"📊 Статистика за сегодня:\n\n"
                f"📅 Дата: {today}\n"
                f"💰 Общий доход: {total_income:.2f} PLN\n"
                f"⏱️ Отработано часов: {total_hours:.1f}\n"
                f"📈 Записей: {records_count}\n\n"
                f"📋 Последние записи:\n" +
                "\n".join([f"• {income.get('start_time', 'N/A')}-{income.get('end_time', 'N/A')}: {income.get('total_income', 0):.2f} PLN" 
                          for income in today_incomes[-3:]]) +
                f"\n\n💡 Всего записей за сегодня: {records_count}",
                reply_markup=statistics_keyboard()
            )
    
    elif data == "stats_week":
        week_incomes = get_week_incomes(user_id)
        total_income = sum(income.get('total_income', 0) for income in week_incomes)
        total_hours = sum(income.get('work_hours', 0) for income in week_incomes)
        records_count = len(week_incomes)
        
        if records_count == 0:
            await query.edit_message_text(
                "📊 Статистика за неделю:\n\n"
                "💰 Общий доход: 0.00 PLN\n"
                "📈 Средний в день: 0.00 PLN\n"
                "⏱️ Всего часов: 0\n"
                "📊 Записей: 0\n\n"
                "ℹ️ Данные отсутствуют\n"
                "Добавьте первую запись через '💰 Добавить доход'",
                reply_markup=statistics_keyboard()
            )
        else:
            avg_per_day = total_income / 7  # Просто делим на 7 дней
            await query.edit_message_text(
                f"📊 Статистика за неделю:\n\n"
                f"💰 Общий доход: {total_income:.2f} PLN\n"
                f"📈 Средний в день: {avg_per_day:.2f} PLN\n"
                f"⏱️ Всего часов: {total_hours:.1f}\n"
                f"📊 Записей: {records_count}\n\n"
                f"💡 Всего записей за неделю: {records_count}",
                reply_markup=statistics_keyboard()
            )
    
    elif data == "stats_month":
        month_incomes = get_month_incomes(user_id)
        total_income = sum(income.get('total_income', 0) for income in month_incomes)
        total_hours = sum(income.get('work_hours', 0) for income in month_incomes)
        records_count = len(month_incomes)
        current_month = datetime.now().strftime("%m.%Y")
        
        if records_count == 0:
            await query.edit_message_text(
                f"📊 Статистика за месяц ({current_month}):\n\n"
                f"💰 Общий доход: 0.00 PLN\n"
                f"📈 Средний в день: 0.00 PLN\n"
                f"⏱️ Всего часов: 0\n"
                f"📊 Записей: 0\n\n"
                f"ℹ️ Данные отсутствуют\n"
                f"Добавьте первую запись через '💰 Добавить доход'",
                reply_markup=statistics_keyboard()
            )
        else:
            days_in_month = 30  # Упрощенный расчет
            avg_per_day = total_income / days_in_month
            await query.edit_message_text(
                f"📊 Статистика за месяц ({current_month}):\n\n"
                f"💰 Общий доход: {total_income:.2f} PLN\n"
                f"📈 Средний в день: {avg_per_day:.2f} PLN\n"
                f"⏱️ Всего часов: {total_hours:.1f}\n"
                f"📊 Записей: {records_count}\n\n"
                f"💡 Всего записей за месяц: {records_count}",
                reply_markup=statistics_keyboard()
            )
    
    elif data == "stats_custom":
        # Запрашиваем даты для произвольного периода
        context.user_data['waiting_for_custom_dates'] = True
        
        keyboard = [
            [InlineKeyboardButton("🔙 Назад", callback_data="statistics")]
        ]
        
        await query.edit_message_text(
            "📅 Выбор дат для статистики\n\n"
            "Введите период в формате:\n"
            "ДД.ММ.ГГГГ-ДД.ММ.ГГГГ\n\n"
            "Пример: 01.12.2024-07.12.2024\n\n"
            "Или одну дату для просмотра за конкретный день:\n"
            "Пример: 19.10.2025",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

async def handle_custom_dates_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get('waiting_for_custom_dates'):
        user_id = update.message.from_user.id
        dates_text = update.message.text.strip()
        
        try:
            # Сбрасываем флаг ожидания
            context.user_data['waiting_for_custom_dates'] = False
            
            # Проверяем формат (одна дата или диапазон)
            if '-' in dates_text:
                # Диапазон дат
                start_date_str, end_date_str = dates_text.split('-')
                start_date_str = start_date_str.strip()
                end_date_str = end_date_str.strip()
                
                # Валидация формата дат
                if not validate_date(start_date_str) or not validate_date(end_date_str):
                    raise ValueError("Неверный формат дат")
                
                # Получаем статистику за период
                period_stats = get_period_statistics(user_id, start_date_str, end_date_str)
                
                await update.message.reply_text(
                    f"📊 Статистика за период:\n"
                    f"📅 С {start_date_str} по {end_date_str}\n\n"
                    f"💰 Общий доход: {period_stats['total_income']:.2f} PLN\n"
                    f"⏱️ Всего часов: {period_stats['total_hours']:.1f}\n"
                    f"📊 Записей: {period_stats['records_count']}\n"
                    f"📈 Средний в день: {period_stats['avg_per_day']:.2f} PLN\n\n"
                    f"💡 Период: {period_stats['days_count']} дней",
                    reply_markup=statistics_keyboard()
                )
                
            else:
                # Одна дата
                if not validate_date(dates_text):
                    raise ValueError("Неверный формат даты")
                
                # Получаем статистику за один день
                day_stats = get_day_statistics(user_id, dates_text)
                
                if day_stats['records_count'] == 0:
                    await update.message.reply_text(
                        f"📊 Статистика за {dates_text}:\n\n"
                        f"💰 Общий доход: 0.00 PLN\n"
                        f"⏱️ Отработано часов: 0\n"
                        f"📈 Записей: 0\n\n"
                        f"ℹ️ Данные отсутствуют",
                        reply_markup=statistics_keyboard()
                    )
                else:
                    records_text = "\n".join([
                        f"• {income.get('start_time', 'N/A')}-{income.get('end_time', 'N/A')}: "
                        f"{income.get('total_income', 0):.2f} PLN "
                        f"({income.get('work_hours', 0):.1f}ч)"
                        for income in day_stats['incomes']
                    ])
                    
                    await update.message.reply_text(
                        f"📊 Статистика за {dates_text}:\n\n"
                        f"💰 Общий доход: {day_stats['total_income']:.2f} PLN\n"
                        f"⏱️ Отработано часов: {day_stats['total_hours']:.1f}\n"
                        f"📈 Записей: {day_stats['records_count']}\n\n"
                        f"📋 Записи:\n{records_text}",
                        reply_markup=statistics_keyboard()
                    )
            
        except ValueError as e:
            await update.message.reply_text(
                f"❌ {str(e)}!\n\n"
                "Введите период в формате:\n"
                "ДД.ММ.ГГГГ-ДД.ММ.ГГГГ\n\n"
                "Пример: 01.12.2024-07.12.2024\n\n"
                "Или одну дату:\n"
                "Пример: 19.10.2025\n\n"
                "Попробуйте снова:"
            )

def validate_date(date_str):
    """Проверяет корректность формата даты ДД.ММ.ГГГГ"""
    try:
        if len(date_str) != 10 or date_str[2] != '.' or date_str[5] != '.':
            return False
        
        day = int(date_str[:2])
        month = int(date_str[3:5])
        year = int(date_str[6:])
        
        if day < 1 or day > 31 or month < 1 or month > 12 or year < 2000 or year > 2100:
            return False
            
        return True
    except:
        return False

def get_day_statistics(user_id, date_str):
    """Получает статистику за конкретный день"""
    user_data = load_user_data(user_id)
    incomes = user_data.get("incomes", [])
    
    day_incomes = [income for income in incomes if income.get("date") == date_str]
    
    total_income = sum(income.get('total_income', 0) for income in day_incomes)
    total_hours = sum(income.get('work_hours', 0) for income in day_incomes)
    
    return {
        'incomes': day_incomes,
        'total_income': total_income,
        'total_hours': total_hours,
        'records_count': len(day_incomes)
    }

def get_period_statistics(user_id, start_date_str, end_date_str):
    """Получает статистику за период"""
    user_data = load_user_data(user_id)
    incomes = user_data.get("incomes", [])
    
    # Фильтруем записи по периоду
    period_incomes = []
    for income in incomes:
        income_date = income.get("date", "")
        if start_date_str <= income_date <= end_date_str:
            period_incomes.append(income)
    
    total_income = sum(income.get('total_income', 0) for income in period_incomes)
    total_hours = sum(income.get('work_hours', 0) for income in period_incomes)
    
    # Простой расчет количества дней (можно улучшить)
    days_count = 7  # Упрощенный расчет
    
    avg_per_day = total_income / days_count if days_count > 0 else 0
    
    return {
        'total_income': total_income,
        'total_hours': total_hours,
        'records_count': len(period_incomes),
        'avg_per_day': avg_per_day,
        'days_count': days_count
    }

# Функции для получения данных (добавляем импорты)
def get_today_incomes(user_id):
    user_data = load_user_data(user_id)
    today = datetime.now().strftime("%d.%m.%Y")
    return [income for income in user_data.get("incomes", []) if income.get("date") == today]

def get_week_incomes(user_id):
    # Простая реализация - возвращаем все доходы
    user_data = load_user_data(user_id)
    return user_data.get("incomes", [])

def get_month_incomes(user_id):
    # Простая реализация - возвращаем все доходы  
    user_data = load_user_data(user_id)
    return user_data.get("incomes", [])
