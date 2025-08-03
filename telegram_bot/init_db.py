import asyncio
import asyncpg

# Replace with your actual DB URL
DB_URL = 'postgresql://user:password@localhost:5432/your_database_name'

async def init_db():
    conn = await asyncpg.connect(DB_URL)
    await conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id BIGINT PRIMARY KEY,
            authorized BOOLEAN DEFAULT FALSE
        )
    ''')
    await conn.close()
    print(\"Table created successfully.\")

if __name__ == '__main__':
    asyncio.run(init_db())
