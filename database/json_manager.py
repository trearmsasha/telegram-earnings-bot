# database/json_manager.py
import json
import os
from datetime import datetime

DATA_FILE = "user_data.json"

def load_user_data(user_id):
    if not os.path.exists(DATA_FILE):
        return {"incomes": []}
    
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
            return data.get(str(user_id), {"incomes": []})
        except json.JSONDecodeError:
            return {"incomes": []}

def save_user_data(user_id, user_data):
    all_data = {}
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            try:
                all_data = json.load(f)
            except json.JSONDecodeError:
                all_data = {}
    
    all_data[str(user_id)] = user_data
    
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

def add_income(user_id, income_data):
    user_data = load_user_data(user_id)
    user_data["incomes"].append(income_data)
    save_user_data(user_id, user_data)

def get_today_incomes(user_id):
    user_data = load_user_data(user_id)
    today = datetime.now().strftime("%d.%m.%Y")
    
    today_incomes = []
    for income in user_data.get("incomes", []):
        if income.get("date") == today:
            today_incomes.append(income)
    
    return today_incomes

def get_week_incomes(user_id):
    # Простая реализация - возвращаем все доходы
    user_data = load_user_data(user_id)
    return user_data.get("incomes", [])

def get_month_incomes(user_id):
    # Простая реализация - возвращаем все доходы  
    user_data = load_user_data(user_id)
    return user_data.get("incomes", [])
