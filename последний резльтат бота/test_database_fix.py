#!/usr/bin/env python3
"""
Тест исправления базы данных
"""

import asyncio
from database import Database

async def test_add_user():
    """Тест добавления пользователя"""
    print("🧪 Тестируем добавление пользователя...")
    
    db = Database()
    await db.init_db()
    
    # Тестовые данные
    test_user_id = 999999999
    test_username = "test_user"
    test_first_name = "Test User"
    
    try:
        # Удаляем тестового пользователя если существует
        await db.delete_user(test_user_id)
        
        # Добавляем пользователя
        await db.add_user(test_user_id, test_username, test_first_name)
        print("✅ Пользователь успешно добавлен")
        
        # Получаем пользователя
        user = await db.get_user(test_user_id)
        if user:
            print(f"✅ Пользователь найден: {user['user_id']}")
            print(f"   Username: {user['username']}")
            print(f"   First name: {user['first_name']}")
            print(f"   Referral code: {user['referral_code']}")
            print(f"   Balance: {user['balance']}")
            print(f"   Bonus balance: {user['bonus_balance']}")
        else:
            print("❌ Пользователь не найден")
            return False
        
        # Очищаем после теста
        await db.delete_user(test_user_id)
        print("🧹 Тестовые данные очищены")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
        return False

async def main():
    """Главная функция теста"""
    print("🚀 Запуск теста исправления базы данных\n")
    
    success = await test_add_user()
    
    if success:
        print("\n🎉 Все тесты прошли успешно! База данных работает корректно.")
        print("✅ Проблема с referral_code исправлена")
        print("✅ Команда /start теперь должна работать без ошибок")
    else:
        print("\n💥 Тесты завершились с ошибками")

if __name__ == "__main__":
    asyncio.run(main())
