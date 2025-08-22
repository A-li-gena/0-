import aiosqlite
import asyncio

async def check_db():
    async with aiosqlite.connect("bot.db") as db:
        cursor = await db.execute("PRAGMA table_info(users)")
        columns = await cursor.fetchall()
        print("Колонки таблицы users:")
        for col in columns:
            print(f"  {col[1]} ({col[2]})")

asyncio.run(check_db())
EOF && python check_db.py