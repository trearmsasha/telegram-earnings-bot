# test_simple.py
print("=== ТЕСТ РАБОТОСПОСОБНОСТИ ===")
import sys
print(f"Python version: {sys.version}")

try:
    import telegram
    print("✅ telegram - OK")
    from telegram.ext import Application
    print("✅ telegram.ext - OK")
    import json
    print("✅ json - OK")
    print("\n✅ ВСЕ БИБЛИОТЕКИ ЗАГРУЖЕНЫ!")
except Exception as e:
    print(f"❌ Ошибка: {e}")
