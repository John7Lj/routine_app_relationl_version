import redis.asyncio as redis
from .config import settings
from redis.exceptions import ConnectionError


cache = redis.from_url(settings.redis_url, decode_responses=True) 


async def redis_connection():
    try:
        cache.ping()
        print("Redis connected")
    except ConnectionError as e:
        print(e)


async def blacklisting_token(jti:str, ex=3600):
    try:
        await cache.set(jti,'', ex=ex)
    except Exception as e:
        print(e)


async def check_in_blacklist(jti:str):
    try:
        return await cache.get(jti) is not None
    except Exception as e:
        print(e)
