#!/usr/bin/env python3
"""
Исправление проблемы с referral_code колонкой
"""

import aiosqlite
import asyncio
import uuid

async def fix_referral_code():
    """Добавление referral_code колонки без ограничения UNIQUE"""
    db_path = "bot.db"
    
    print("🔄 Исправляем проблему с referral_code...")
    
    async with aiosqlite.connect(db_path) as db:
        try:
            # Сначала добавляем колонку без UNIQUE
            await db.execute("ALTER TABLE users ADD COLUMN referral_code TEXT")
            print("✅ Добавлена колонка referral_code")
            
            # Генерируем уникальные referral_code для всех пользователей
            users_cursor = await db.execute("SELECT user_id FROM users")
            users = await users_cursor.fetchall()
            
            used_codes = set()
            for user in users:
                # Генерируем уникальный код
                while True:
                    referral_code = str(uuid.uuid4())[:8].upper()
                    if referral_code not in used_codes:
                        used_codes.add(referral_code)
                        break
                
                await db.execute(
                    "UPDATE users SET referral_code = ? WHERE user_id = ?",
                    (referral_code, user[0])
                )
            
            await db.commit()
            print(f"🔗 Сгенерированы уникальные referral_code для {len(users)} пользователей")
            
            # Создаем индекс для быстрого поиска по referral_code
            try:
                await db.execute("CREATE UNIQUE INDEX idx_referral_code ON users(referral_code)")
                print("📚 Создан уникальный индекс для referral_code")
            except:
                print("📚 Индекс для referral_code уже существует")
                
            return True
            
        except Exception as e:
            if "duplicate column name" in str(e).lower():
                print("✅ Колонка referral_code уже существует")
                return True
            else:
                print(f"❌ Ошибка: {e}")
                return False

async def main():
    success = await fix_referral_code()
    if success:
        print("\n🎉 Проблема с referral_code исправлена!")
    else:
        print("\n💥 Не удалось исправить проблему")

if __name__ == "__main__":
    asyncio.run(main())
