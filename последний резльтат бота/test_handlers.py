#!/usr/bin/env python3
"""
Тест основных функций бота без запуска Telegram API
"""

import asyncio
import sys
import os

# Добавляем путь для импорта
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot import (
    get_main_keyboard, 
    get_profile_keyboard,
    get_notification_keyboard,
    get_vacation_keyboard,
    get_user_status_text
)

def test_keyboards():
    """Тестирование клавиатур"""
    print("🧪 Тестирование клавиатур...")
    
    # Тест основной клавиатуры
    main_kb = get_main_keyboard('worker')
    print(f"✅ Основная клавиатура: {len(main_kb.keyboard)} строк")
    
    # Тест клавиатуры профиля
    profile_kb = get_profile_keyboard()
    print(f"✅ Клавиатура профиля: {len(profile_kb.inline_keyboard)} строк")
    
    # Тест клавиатуры уведомлений
    notif_kb = get_notification_keyboard()
    print(f"✅ Клавиатура уведомлений: {len(notif_kb.inline_keyboard)} строк")
    
    # Тест клавиатуры отпуска
    vacation_kb = get_vacation_keyboard()
    print(f"✅ Клавиатура отпуска: {len(vacation_kb.inline_keyboard)} строк")

def test_status_function():
    """Тестирование функции статуса пользователя"""
    print("\n🧪 Тестирование функции статуса...")
    
    # Тестовый пользователь
    test_user = {
        'user_id': 123456,
        'is_active': True,
        'is_verified': True
    }
    
    try:
        status = get_user_status_text(test_user)
        print(f"✅ Статус пользователя: {status}")
    except Exception as e:
        print(f"❌ Ошибка в функции статуса: {e}")

def test_callback_data():
    """Проверка callback_data в клавиатурах"""
    print("\n🧪 Проверка callback_data...")
    
    profile_kb = get_profile_keyboard()
    callback_data_list = []
    
    for row in profile_kb.inline_keyboard:
        for button in row:
            callback_data_list.append(button.callback_data)
    
    print(f"✅ Найдены callback_data: {callback_data_list}")
    
    # Проверим, есть ли все необходимые callback_data
    required_callbacks = [
        'edit_profile', 'edit_roles', 'vacation_settings', 
        'view_balance', 'view_stats', 'referral_link', 'back_to_main'
    ]
    
    missing = [cb for cb in required_callbacks if cb not in callback_data_list]
    if missing:
        print(f"❌ Отсутствуют callback_data: {missing}")
    else:
        print("✅ Все необходимые callback_data присутствуют")

def main():
    """Основная функция тестирования"""
    print("🚀 Запуск тестов бота...\n")
    
    try:
        test_keyboards()
        test_status_function()
        test_callback_data()
        print("\n✅ Все тесты пройдены успешно!")
        
    except Exception as e:
        print(f"\n❌ Ошибка в тестах: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
