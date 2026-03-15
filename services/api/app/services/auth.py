"""认证服务模块"""

from datetime import datetime, timedelta, timezone
from typing import Any
import hashlib

from jose import JWTError, jwt
from passlib.context import CryptContext
from redis.asyncio import Redis

from app.config import get_settings
from app.schemas.user import TokenPayload

settings = get_settings()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Token 黑名单 key 前缀
TOKEN_BLACKLIST_PREFIX = "token_blacklist:"
# 用户 refresh token family key 前缀（用于检测 token 重放攻击）
REFRESH_TOKEN_FAMILY_PREFIX = "refresh_family:"


def hash_password(password: str) -> str:
    """哈希密码"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(user_id: int) -> str:
    """创建访问令牌"""
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.jwt_access_token_expire_minutes)

    payload = {
        "sub": str(user_id),
        "exp": expire,
        "iat": now,
        "type": "access",
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_refresh_token(user_id: int) -> str:
    """创建刷新令牌"""
    now = datetime.now(timezone.utc)
    expire = now + timedelta(days=settings.jwt_refresh_token_expire_days)

    payload = {
        "sub": str(user_id),
        "exp": expire,
        "iat": now,
        "type": "refresh",
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> TokenPayload | None:
    """解码令牌"""
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return TokenPayload(
            sub=int(payload["sub"]),
            exp=datetime.fromtimestamp(payload["exp"], tz=timezone.utc),
            iat=datetime.fromtimestamp(payload["iat"], tz=timezone.utc),
            type=payload["type"],
        )
    except (JWTError, KeyError, ValueError):
        return None


def create_tokens(user_id: int) -> dict[str, str]:
    """创建访问和刷新令牌"""
    return {
        "access_token": create_access_token(user_id),
        "refresh_token": create_refresh_token(user_id),
        "token_type": "bearer",
    }


def _get_token_blacklist_key(token: str) -> str:
    """获取 token 黑名单 Redis key"""
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    return f"{TOKEN_BLACKLIST_PREFIX}{token_hash}"


def _get_refresh_family_key(user_id: int) -> str:
    """获取用户 refresh token family Redis key"""
    return f"{REFRESH_TOKEN_FAMILY_PREFIX}{user_id}"


async def add_token_to_blacklist(redis: Redis, token: str, expire_seconds: int | None = None) -> None:
    """将 token 加入黑名单

    Args:
        redis: Redis 客户端
        token: 要加入黑名单的 token
        expire_seconds: 过期时间（秒），默认使用 access token 过期时间
    """
    if expire_seconds is None:
        expire_seconds = settings.jwt_access_token_expire_minutes * 60

    key = _get_token_blacklist_key(token)
    await redis.set(key, "1", ex=expire_seconds)


async def is_token_blacklisted(redis: Redis, token: str) -> bool:
    """检查 token 是否在黑名单中"""
    key = _get_token_blacklist_key(token)
    return await redis.exists(key) > 0


async def store_refresh_token(redis: Redis, user_id: int, token: str) -> None:
    """存储当前有效的 refresh token（用于检测重放攻击）

    每次刷新时会更新此值，如果用户使用旧的 refresh token 刷新，
    说明可能存在 token 泄露，应撤销该用户所有 token。
    """
    key = _get_refresh_family_key(user_id)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    expire_seconds = settings.jwt_refresh_token_expire_days * 24 * 60 * 60
    await redis.set(key, token_hash, ex=expire_seconds)


async def get_current_refresh_token(redis: Redis, user_id: int) -> str | None:
    """获取用户当前有效的 refresh token 标识"""
    key = _get_refresh_family_key(user_id)
    return await redis.get(key)


async def invalidate_user_tokens(redis: Redis, user_id: int) -> None:
    """使用户所有 refresh token 失效（检测到重放攻击时调用）"""
    key = _get_refresh_family_key(user_id)
    await redis.delete(key)