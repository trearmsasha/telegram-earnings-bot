# handlers/hourly_rate.py
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from keyboards.settings import settings_keyboard

# Временное хранилище для данных пользователей
user_hourly_rates = {}

async def hourly_rate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    current_rate = user_hourly_rates.get(user_id, "не установлена")
    
    keyboard = [
        [InlineKeyboardButton("💵 Установить почасовую оплату", callback_data="set_hourly_rate")],
        [InlineKeyboardButton("📊 Показать текущую ставку", callback_data="show_hourly_rate")],
        [InlineKeyboardButton("🔙 Назад", callback_data="settings")]
    ]
    
    await query.edit_message_text(
        f"⏰ Почасовая оплата\n\n"
        f"Текущая ставка: {current_rate}\n\n"
        f"Здесь вы можете установить сколько получаете за час работы. "
        f"Это поможет в расчетах и анализе заработка.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def set_hourly_rate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    # Устанавливаем флаг ожидания ввода
    context.user_data['waiting_for_hourly_rate'] = True
    
    await query.edit_message_text(
        "💵 Установка почасовой оплаты\n\n"
        "Введите сумму за один час работы (в формате 00.00):\n\n"
        "Пример: 25.50 или 30.00\n"
        "Максимум: 200.00 PLN/час"
    )

async def show_hourly_rate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    current_rate = user_hourly_rates.get(user_id, "не установлена")
    
    keyboard = [
        [InlineKeyboardButton("💵 Изменить ставку", callback_data="set_hourly_rate")],
        [InlineKeyboardButton("🔙 Назад", callback_data="hourly_rate")]
    ]
    
    await query.edit_message_text(
        f"📊 Текущая почасовая оплата\n\n"
        f"Ваша ставка: {current_rate}\n\n"
        f"Эта сумма используется для расчетов "
        f"и анализа эффективности работы.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_hourly_rate_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text
    
    try:
        # Проверяем формат ввода
        rate = float(text)
        if rate <= 0 or rate > 200:
            await update.message.reply_text(
                "❌ Ошибка! Ставка должна быть от 0.01 до 200.00 PLN\n"
                "Попробуйте снова:"
            )
            return
        
        # Сохраняем ставку
        user_hourly_rates[user_id] = f"{rate:.2f} PLN/час"
        
        # Сбрасываем флаг ожидания
        context.user_data['waiting_for_hourly_rate'] = False
        
        keyboard = [
            [InlineKeyboardButton("⏰ К почасовой оплате", callback_data="hourly_rate")],
            [InlineKeyboardButton("⚙️ В настройки", callback_data="settings")]
        ]
        
        await update.message.reply_text(
            f"✅ Почасовая оплата установлена!\n\n"
            f"Ваша ставка: {rate:.2f} PLN/час\n\n"
            f"Теперь вы можете анализировать эффективность работы.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        
    except ValueError:
        await update.message.reply_text(
            "❌ Ошибка формата! Введите число в формате 00.00\n"
            "Пример: 25.50 или 30.00\n\n"
            "Попробуйте снова:"
        )
