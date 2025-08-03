"import asyncio
import os
import asyncpg
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiocache import Cache
from aiocache.decorators import cached

# Configuration - Replace with your actual values
BOT_TOKEN = os.getenv('BOT_TOKEN', 'your_telegram_bot_token_here')
DB_URL = os.getenv('DB_URL', 'postgresql://user:password@localhost:5432/your_database_name')

# Initialize cache (in-memory for simplicity)
cache = Cache(Cache.MEMORY)

async def create_pool():
    return await asyncpg.create_pool(DB_URL)

# Cached function to check authorization
@cached(ttl=300)  # Cache for 5 minutes
async def is_authorized(pool, user_id):
    async with pool.acquire() as conn:
        # Assume 'users' table exists: CREATE TABLE users (id BIGINT PRIMARY KEY, authorized BOOLEAN DEFAULT FALSE);
        row = await conn.fetchrow('SELECT authorized FROM users WHERE id = $1', user_id)
        return row['authorized'] if row else False

# Bot setup
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command('start'))
async def start(message: types.Message):
    pool = dp['pool']
    user_id = message.from_user.id
    if await is_authorized(pool, user_id):
        await message.reply(\"Welcome, authorized user!\")
    else:
        await message.reply(\"You are not authorized. Use /login to authorize.\")

@dp.message(Command('login'))
async def login(message: types.Message):
    pool = dp['pool']
    user_id = message.from_user.id
    async with pool.acquire() as conn:
        await conn.execute(
            'INSERT INTO users (id, authorized) VALUES ($1, $2) ON CONFLICT (id) DO UPDATE SET authorized = $2',
            user_id, True
        )
    # Invalidate cache for this user if needed
    await cache.delete(f'is_authorized:{user_id}')
    await message.reply(\"You are now authorized!\")

async def main():
    pool = await create_pool()
    dp['pool'] = pool
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
"