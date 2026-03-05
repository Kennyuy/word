"""Redis缓存连接模块"""

from redis.asyncio import ConnectionPool, Redis

from app.config import get_settings

settings = get_settings()

redis_pool: ConnectionPool = ConnectionPool.from_url(
    settings.redis_url,
    decode_responses=True,
    max_connections=10,
)

redis_client: Redis = Redis(connection_pool=redis_pool)


async def get_redis() -> Redis:
    """获取Redis客户端依赖"""
    return redis_client


async def close_redis() -> None:
    """关闭Redis连接"""
    await redis_client.aclose()
    await redis_pool.disconnect()