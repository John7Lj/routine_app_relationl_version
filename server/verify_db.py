import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from src.database.config import settings

async def test_connection():
    try:
        url = settings.DB_URL
        print(f"Connecting to {url}...")
        engine = create_async_engine(url)
        async with engine.connect() as conn:
            print("Connection successful!")
            result = await conn.execute("SELECT 1")
            print(f"Query result: {result.scalar()}")
    except Exception as e:
        print(f"Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_connection())
