#!/usr/bin/env python3
"""
Скрипт для обновления структуры базы данных
Добавляет недостающие колонки в существующие таблицы
"""

import aiosqlite
import asyncio
import os

async def update_database():
    """Обновление базы данных с добавлением недостающих колонок"""
    db_path = "bot.db"
    
    print("🔄 Начинаем обновление базы данных...")
    
    if not os.path.exists(db_path):
        print("❌ База данных не найдена! Создайте её сначала.")
        return False
    
    async with aiosqlite.connect(db_path) as db:
        try:
            # Получаем информацию о колонках таблицы users
            cursor = await db.execute("PRAGMA table_info(users)")
            columns = await cursor.fetchall()
            column_names = [col[1] for col in columns]
            
            print(f"📋 Текущие колонки в таблице users: {column_names}")
            
            # Список новых колонок, которые нужно добавить
            new_columns = [
                ("referral_code", "TEXT UNIQUE"),
                ("referred_by", "INTEGER"),
                ("login_token", "TEXT"),
                ("login_password", "TEXT"),
                ("admin_notes", "TEXT"),
                ("balance", "INTEGER DEFAULT 0"),
                ("bonus_balance", "INTEGER DEFAULT 0"),
                ("roles", "TEXT DEFAULT '[]'"),
                ("vacation_start", "DATE"),
                ("vacation_end", "DATE"),
                ("notifications", "TEXT DEFAULT '{}'"),
                ("is_verified", "BOOLEAN DEFAULT 0"),
                ("is_priority", "BOOLEAN DEFAULT 0"),
                ("completed_tasks", "INTEGER DEFAULT 0"),
                ("skipped_tasks", "INTEGER DEFAULT 0"),
                ("rating", "REAL DEFAULT 5.0")
            ]
            
            # Добавляем недостающие колонки
            added_columns = []
            for col_name, col_type in new_columns:
                if col_name not in column_names:
                    try:
                        await db.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}")
                        added_columns.append(col_name)
                        print(f"✅ Добавлена колонка: {col_name}")
                    except Exception as e:
                        print(f"❌ Ошибка при добавлении колонки {col_name}: {e}")
            
            if added_columns:
                print(f"🎉 Успешно добавлено {len(added_columns)} колонок: {', '.join(added_columns)}")
                
                # Генерируем referral_code для существующих пользователей
                import uuid
                users_cursor = await db.execute("SELECT user_id FROM users WHERE referral_code IS NULL")
                users = await users_cursor.fetchall()
                
                for user in users:
                    referral_code = str(uuid.uuid4())[:8].upper()
                    await db.execute(
                        "UPDATE users SET referral_code = ? WHERE user_id = ?",
                        (referral_code, user[0])
                    )
                
                if users:
                    print(f"🔗 Сгенерированы referral_code для {len(users)} пользователей")
                
            else:
                print("✅ Все необходимые колонки уже существуют")
            
            await db.commit()
            print("💾 Изменения сохранены в базе данных")
            
            # Проверяем результат
            cursor = await db.execute("PRAGMA table_info(users)")
            updated_columns = await cursor.fetchall()
            print(f"📊 Обновленная схема таблицы users содержит {len(updated_columns)} колонок")
            
            return True
            
        except Exception as e:
            print(f"❌ Критическая ошибка при обновлении базы данных: {e}")
            return False

async def main():
    """Главная функция"""
    success = await update_database()
    if success:
        print("\n🎉 База данных успешно обновлена! Теперь бот должен работать корректно.")
    else:
        print("\n💥 Обновление базы данных завершилось с ошибками.")

if __name__ == "__main__":
    asyncio.run(main())
