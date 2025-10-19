# handlers/data_management.py
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from keyboards.settings import settings_keyboard
from database.json_manager import load_user_data, save_user_data

async def data_management(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data == "data_management":
        # Показываем меню управления данными
        keyboard = [
            [InlineKeyboardButton("🗑️ Сброс всей статистики", callback_data="reset_all")],
            [InlineKeyboardButton("📅 Сброс за конкретную дату", callback_data="reset_date")],
            [InlineKeyboardButton("🔙 Назад", callback_data="settings")]
        ]
        
        await query.edit_message_text(
            "🗑️ Управление данными:\n\nВыберите действие:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    elif data == "reset_all":
        # Подтверждение сброса всей статистики
        keyboard = [
            [InlineKeyboardButton("✅ Да, сбросить все", callback_data="confirm_reset_all")],
            [InlineKeyboardButton("❌ Отмена", callback_data="data_management")]
        ]
        
        await query.edit_message_text(
            "⚠️ ВНИМАНИЕ!\n\n"
            "Вы собираетесь удалить ВСЮ статистику.\n"
            "Это действие нельзя отменить!\n\n"
            "Вы уверены?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    elif data == "reset_date":
        # Запрашиваем дату для сброса
        context.user_data['waiting_for_reset_date'] = True
        
        keyboard = [
            [InlineKeyboardButton("🔙 Назад", callback_data="data_management")]
        ]
        
        await query.edit_message_text(
            "📅 Сброс за конкретную дату:\n\n"
            "Введите дату в формате ДД.ММ.ГГГГ\n"
            "Пример: 19.10.2025\n\n"
            "Все данные за указанную дату будут удалены.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    elif data == "confirm_reset_all":
        # Сбрасываем всю статистику
        user_id = query.from_user.id
        save_user_data(user_id, {"incomes": []})
        
        await query.edit_message_text(
            "✅ Вся статистика успешно сброшена!\n\n"
            "Все данные удалены.",
            reply_markup=settings_keyboard()
        )

async def handle_reset_date_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get('waiting_for_reset_date'):
        user_id = update.message.from_user.id
        date_text = update.message.text.strip()
        
        # Валидация даты
        try:
            # Проверяем формат ДД.ММ.ГГГГ
            if len(date_text) != 10 or date_text[2] != '.' or date_text[5] != '.':
                raise ValueError("Неверный формат")
            
            day = int(date_text[:2])
            month = int(date_text[3:5])
            year = int(date_text[6:])
            
            if day < 1 or day > 31 or month < 1 or month > 12 or year < 2000 or year > 2100:
                raise ValueError("Неверная дата")
            
            # Загружаем данные пользователя
            user_data = load_user_data(user_id)
            incomes = user_data.get("incomes", [])
            
            # Считаем сколько записей будет удалено
            initial_count = len(incomes)
            
            # Удаляем записи за указанную дату
            filtered_incomes = [income for income in incomes if income.get("date") != date_text]
            deleted_count = initial_count - len(filtered_incomes)
            
            # Сохраняем обновленные данные
            user_data["incomes"] = filtered_incomes
            save_user_data(user_id, user_data)
            
            # Сбрасываем флаг ожидания
            context.user_data['waiting_for_reset_date'] = False
            
            keyboard = [
                [InlineKeyboardButton("⚙️ В настройки", callback_data="settings")],
                [InlineKeyboardButton("🗑️ Управление данными", callback_data="data_management")]
            ]
            
            if deleted_count > 0:
                await update.message.reply_text(
                    f"✅ Данные за {date_text} успешно удалены!\n\n"
                    f"🗑️ Удалено записей: {deleted_count}\n"
                    f"📊 Осталось записей: {len(filtered_incomes)}",
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            else:
                await update.message.reply_text(
                    f"ℹ️ За {date_text} записей не найдено.\n\n"
                    f"Проверьте правильность даты и формат (ДД.ММ.ГГГГ)",
                    reply_markup=InlineKeyboardMarkup(keyboard)
                )
            
        except ValueError:
            await update.message.reply_text(
                "❌ Неверный формат даты!\n\n"
                "Введите дату в формате ДД.ММ.ГГГГ\n"
                "Пример: 19.10.2025\n\n"
                "Попробуйте снова:"
            )
