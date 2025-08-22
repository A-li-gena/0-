#!/usr/bin/env python3
"""
Простой тест добавления пользователя
"""

import asyncio
from database import Database

async def test_add_user():
    """Простой тест добавления пользователя"""
    print("🧪 Тестируем добавление пользователя...")
    
    db = Database()
    await db.init_db()
    
    # Тестовые данные
    test_user_id = 888888888
    test_username = "test_fix_user"
    test_first_name = "Test Fix User"
    
    try:
        # Добавляем пользователя (или обновляем если существует)
        await db.add_user(test_user_id, test_username, test_first_name)
        print("✅ Функция add_user выполнилась без ошибок")
        
        # Получаем пользователя
        user = await db.get_user(test_user_id)
        if user and 'referral_code' in user:
            print(f"✅ Пользователь найден с referral_code: {user['referral_code']}")
            return True
        else:
            print("❌ Пользователь не найден или нет referral_code")
            return False
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

async def main():
    success = await test_add_user()
    
    if success:
        print("\n🎉 Тест успешно пройден!")
        print("✅ База данных исправлена")
        print("✅ Команда /start должна работать")
    else:
        print("\n💥 Тест не пройден")

if __name__ == "__main__":
    asyncio.run(main())
