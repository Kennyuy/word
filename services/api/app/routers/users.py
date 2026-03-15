"""用户模块路由"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from redis.asyncio import Redis

from app.cache import get_redis
from app.database import get_db
from app.schemas.user import (
    PasswordChange,
    Token,
    UserCreate,
    UserLogin,
    UserResponse,
    UserUpdate,
)
from app.services.auth import (
    add_token_to_blacklist,
    create_tokens,
    decode_token,
    get_current_refresh_token,
    invalidate_user_tokens,
    is_token_blacklisted,
    store_refresh_token,
    verify_password,
)
from app.services.user import create_user, get_user_by_email, get_user_by_id, update_user

router = APIRouter()
security = HTTPBearer()


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Annotated[AsyncSession, Depends(get_db)],
    redis: Annotated[object, Depends(get_redis)],
) -> UserResponse:
    """获取当前用户依赖"""
    token = credentials.credentials

    # 检查 token 是否在黑名单中
    if await is_token_blacklisted(redis, token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token 已失效",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_token(token)

    if not payload or payload.type != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = await get_user_by_id(db, payload.sub)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return UserResponse.model_validate(user)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_in: UserCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserResponse:
    """用户注册"""
    existing = await get_user_by_email(db, user_in.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email 已被使用")
    user = await create_user(db, user_in)
    return UserResponse.model_validate(user)


@router.post("/login", response_model=Token)
async def login(
    payload: UserLogin,
    db: Annotated[AsyncSession, Depends(get_db)],
    redis: Annotated[Redis, Depends(get_redis)],
    response: Response,
) -> Token:
    """用户登录"""
    import logging
    logger = logging.getLogger(__name__)

    user = await get_user_by_email(db, payload.email)
    if not user:
        logger.warning(f"登录失败：用户不存在 - email={payload.email}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="凭证错误")
    if not verify_password(payload.password, user.hashed_password):
        logger.warning(f"登录失败：密码错误 - user_id={user.id}")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="凭证错误")

    tokens = create_tokens(user.id)

    # 存储当前 refresh token 用于检测重放攻击
    await store_refresh_token(redis, user.id, tokens["refresh_token"])

    # 设置 HttpOnly Cookie
    response.set_cookie(
        key="access_token",
        value=tokens["access_token"],
        max_age=settings.jwt_access_token_expire_minutes * 60,
        httponly=True,
        secure=settings.is_production,
        samesite="strict",
    )
    response.set_cookie(
        key="refresh_token",
        value=tokens["refresh_token"],
        max_age=settings.jwt_refresh_token_expire_days * 24 * 60 * 60,
        httponly=True,
        secure=settings.is_production,
        samesite="strict",
    )

    logger.info(f"用户登录成功 - user_id={user.id}")
    return Token(**tokens)


@router.post("/logout")
async def logout(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    redis: Annotated[Redis, Depends(get_redis)],
) -> dict:
    """用户登出 - 将当前 access token 加入黑名单"""
    token = credentials.credentials
    payload = decode_token(token)

    if payload:
        # 将 access token 加入黑名单，有效期使用剩余时间
        from datetime import datetime, timezone

        now = datetime.now(timezone.utc)
        remaining_seconds = int((payload.exp - now).total_seconds())
        if remaining_seconds > 0:
            await add_token_to_blacklist(redis, token, remaining_seconds)

    return {"message": "用户已登出"}


@router.post("/refresh", response_model=Token)
async def refresh_token(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Annotated[AsyncSession, Depends(get_db)],
    redis: Annotated[Redis, Depends(get_redis)],
    response: Response,
) -> Token:
    """刷新Token"""
    token = credentials.credentials

    # 检查 token 是否在黑名单中
    if await is_token_blacklisted(redis, token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token 已失效",
        )

    payload = decode_token(token)

    if not payload or payload.type != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新凭证",
        )

    user = await get_user_by_id(db, payload.sub)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在")

    # 检测重放攻击：验证是否为当前有效的 refresh token
    current_token = await get_current_refresh_token(redis, user.id)
    import hashlib
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    if current_token is None or current_token != token_hash:
        # 检测到重放攻击，撤销该用户所有 token
        await invalidate_user_tokens(redis, user.id)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="检测到安全风险，请重新登录",
        )

    # 将旧的 refresh token 加入黑名单
    from app.config import get_settings

    settings = get_settings()
    expire_seconds = settings.jwt_refresh_token_expire_days * 24 * 60 * 60
    await add_token_to_blacklist(redis, token, expire_seconds)

    # 生成新的 token 对
    tokens = create_tokens(user.id)

    # 存储新的 refresh token
    await store_refresh_token(redis, user.id, tokens["refresh_token"])

    # 设置 HttpOnly Cookie
    response.set_cookie(
        key="access_token",
        value=tokens["access_token"],
        max_age=settings.jwt_access_token_expire_minutes * 60,
        httponly=True,
        secure=settings.is_production,
        samesite="strict",
    )
    response.set_cookie(
        key="refresh_token",
        value=tokens["refresh_token"],
        max_age=settings.jwt_refresh_token_expire_days * 24 * 60 * 60,
        httponly=True,
        secure=settings.is_production,
        samesite="strict",
    )

    return Token(**tokens)


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> UserResponse:
    """获取当前用户信息"""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_user_info(
    user_update: UserUpdate,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> UserResponse:
    """更新用户信息"""
    user = await get_user_by_id(db, current_user.id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    updated_user = await update_user(
        db,
        user,
        username=user_update.username,
        avatar_url=user_update.avatar_url,
        bio=user_update.bio,
    )
    return UserResponse.model_validate(updated_user)


@router.post("/me/password")
async def change_password(
    password_data: PasswordChange,
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    redis: Annotated[Redis, Depends(get_redis)],
) -> dict:
    """修改密码 - 修改后所有 token 失效"""
    from app.services.auth import hash_password

    user = await get_user_by_id(db, current_user.id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    if not verify_password(password_data.old_password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="原密码错误")

    user.hashed_password = hash_password(password_data.new_password)
    await db.flush()

    # 清除当前 access token
    token = credentials.credentials
    payload = decode_token(token)
    if payload:
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        remaining_seconds = int((payload.exp - now).total_seconds())
        if remaining_seconds > 0:
            await add_token_to_blacklist(redis, token, remaining_seconds)

    # 使该用户所有 refresh token 失效
    await invalidate_user_tokens(redis, user.id)

    return {"message": "密码修改成功，请重新登录"}