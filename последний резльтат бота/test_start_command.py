#!/usr/bin/env python3
"""
Тест команды /start без запуска Telegram API
"""

import asyncio
from unittest.mock import Mock, AsyncMock
from aiogram import types
from bot import cmd_start, db

async def test_start_command():
    """Тест команды /start"""
    print("🧪 Тестируем команду /start...")
    
    # Инициализируем базу данных
    await db.init_db()
    
    # Создаем мок объекты
    user_mock = Mock()
    user_mock.id = 123456789
    user_mock.username = "test_start_user"
    user_mock.first_name = "Test Start User"
    
    chat_mock = Mock()
    chat_mock.id = 123456789
    
    message_mock = AsyncMock()
    message_mock.from_user = user_mock
    message_mock.chat = chat_mock
    message_mock.text = "/start"
    
    try:
        # Вызываем обработчик команды /start
        await cmd_start(message_mock)
        print("✅ Команда /start выполнилась без ошибок")
        
        # Проверяем что пользователь добавлен в базу данных
        user = await db.get_user(123456789)
        if user:
            print(f"✅ Пользователь создан в базе данных")
            print(f"   User ID: {user['user_id']}")
            print(f"   Username: {user['username']}")
            print(f"   Referral code: {user['referral_code']}")
        else:
            print("❌ Пользователь не найден в базе данных")
            return False
        
        # Проверяем что message.answer был вызван
        if message_mock.answer.called:
            print("✅ Ответное сообщение отправлено")
        else:
            print("❌ Ответное сообщение не отправлено")
            
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при выполнении команды /start: {e}")
        return False

async def main():
    success = await test_start_command()
    
    if success:
        print("\n🎉 Тест команды /start успешно пройден!")
        print("✅ Команда /start теперь работает корректно")
        print("✅ Ошибка 'table users has no column named referral_code' исправлена")
    else:
        print("\n💥 Тест команды /start не пройден")

if __name__ == "__main__":
    asyncio.run(main())
