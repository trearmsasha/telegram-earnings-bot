# handlers/currency.py
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from keyboards.settings import settings_keyboard

async def currency_settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data == "currency_settings":
        # Показываем выбор валюты
        keyboard = [
            [InlineKeyboardButton("🇵🇱 PLN (злотые)", callback_data="currency_pln")],
            [InlineKeyboardButton("🇺🇸 USD (доллары)", callback_data="currency_usd")],
            [InlineKeyboardButton("🇪🇺 EUR (евро)", callback_data="currency_eur")],
            [InlineKeyboardButton("🔙 Назад", callback_data="settings")]
        ]
        
        await query.edit_message_text(
            "💰 Выбор валюты:\n\nВыберите валюту для отображения сумм:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    elif data.startswith("currency_"):
        # Обрабатываем выбор валюты
        currency_map = {
            "currency_pln": "PLN (злотые)",
            "currency_usd": "USD (доллары)", 
            "currency_eur": "EUR (евро)"
        }
        
        currency_name = currency_map.get(data, "PLN (злотые)")
        
        await query.edit_message_text(
            f"✅ Валюта изменена на: {currency_name}\n\n"
            "Теперь все суммы будут отображаться в выбранной валюте.",
            reply_markup=settings_keyboard()
        )
