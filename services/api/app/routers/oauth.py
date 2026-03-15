"""OAuth 认证路由"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from redis.asyncio import Redis
from sqlalchemy import or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.cache import get_redis
from app.database import get_db
from app.models.user import User
from app.schemas.oauth import OAuthAuthorizeResponse, OAuthCallbackRequest
from app.schemas.user import Token, UserResponse
from app.services.auth import create_tokens, store_refresh_token
from app.services.oauth import get_oauth_provider
from app.services.user import create_user, get_user_by_id

router = APIRouter()
security = HTTPBearer()

# OAuth state 存储 key 前缀
OAUTH_STATE_PREFIX = "oauth_state:"


async def get_current_user_for_bind(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """获取当前用户（用于 OAuth 绑定）"""
    from app.services.auth import decode_token

    token = credentials.credentials
    payload = decode_token(token)

    if not payload or payload.type != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
        )

    user = await get_user_by_id(db, payload.sub)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
        )

    return user


@router.get("/{provider}/authorize", response_model=OAuthAuthorizeResponse)
async def oauth_authorize(
    provider: str,
    redis: Annotated[Redis, Depends(get_redis)],
) -> OAuthAuthorizeResponse:
    """获取 OAuth 授权 URL"""
    oauth_provider = get_oauth_provider(provider)
    if not oauth_provider:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的 OAuth 提供商: {provider}",
        )

    # 生成 state 并存储到 Redis（5分钟有效期）
    state = oauth_provider.generate_state()
    await redis.set(f"{OAUTH_STATE_PREFIX}{state}", provider, ex=300)

    authorize_url = oauth_provider.get_authorize_url(state)

    return OAuthAuthorizeResponse(authorize_url=authorize_url, state=state)


@router.get("/{provider}/callback", response_model=Token)
async def oauth_callback(
    provider: str,
    code: Annotated[str, Query(...)],
    state: Annotated[str, Query(...)],
    db: Annotated[AsyncSession, Depends(get_db)],
    redis: Annotated[Redis, Depends(get_redis)],
) -> Token:
    """OAuth 回调处理"""
    # 验证 state
    stored_data = await redis.get(f"{OAUTH_STATE_PREFIX}{state}")
    if not stored_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的 state 参数",
        )

    try:
        import json
        state_data = json.loads(stored_data)
        stored_provider = state_data.get("provider")
    except:
        stored_provider = stored_data

    if not stored_provider or stored_provider != provider:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的 state 参数",
        )

    # 删除已使用的 state
    await redis.delete(f"{OAUTH_STATE_PREFIX}{state}")

    oauth_provider = get_oauth_provider(provider)
    if not oauth_provider:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的 OAuth 提供商: {provider}",
        )

    try:
        # 用授权码换取 access token
        token_data = await oauth_provider.exchange_code(code)
        access_token = token_data.get("access_token")

        if not access_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="获取 access token 失败",
            )

        # 获取用户信息
        user_info = await oauth_provider.get_user_info(access_token)

    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OAuth 认证失败",
        )

    # 查找是否已存在该 OAuth 用户
    from sqlalchemy import select

    stmt = select(User).where(
        User.oauth_provider == provider,
        User.oauth_id == user_info.provider_user_id,
    )
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()

    if existing_user:
        # 已存在，直接登录
        tokens = create_tokens(existing_user.id)
        await store_refresh_token(redis, existing_user.id, tokens["refresh_token"])
        return Token(**tokens)

    # 检查邮箱是否已被使用
    stmt = select(User).where(User.email == user_info.email)
    result = await db.execute(stmt)
    email_user = result.scalar_one_or_none()

    if email_user:
        # 邮箱已存在，绑定 OAuth 账号
        email_user.oauth_provider = provider
        email_user.oauth_id = user_info.provider_user_id
        if user_info.avatar_url and not email_user.avatar_url:
            email_user.avatar_url = user_info.avatar_url
        await db.flush()

        tokens = create_tokens(email_user.id)
        await store_refresh_token(redis, email_user.id, tokens["refresh_token"])
        return Token(**tokens)

    # 创建新用户
    new_user = User(
        email=user_info.email,
        username=user_info.username,
        hashed_password=None,
        avatar_url=user_info.avatar_url,
        oauth_provider=provider,
        oauth_id=user_info.provider_user_id,
        is_active=True,
    )
    db.add(new_user)
    await db.flush()

    tokens = create_tokens(new_user.id)
    await store_refresh_token(redis, new_user.id, tokens["refresh_token"])
    return Token(**tokens)


@router.post("/bind/{provider}")
async def bind_oauth(
    provider: str,
    code_state: OAuthCallbackRequest,
    current_user: Annotated[User, Depends(get_current_user_for_bind)],
    db: Annotated[AsyncSession, Depends(get_db)],
    redis: Annotated[Redis, Depends(get_redis)],
) -> dict:
    """绑定 OAuth 账号（已登录用户）"""
    # 验证 state
    stored_provider = await redis.get(f"{OAUTH_STATE_PREFIX}{code_state.state}")
    if not stored_provider or stored_provider != provider:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的 state 参数",
        )

    # 删除已使用的 state
    await redis.delete(f"{OAUTH_STATE_PREFIX}{code_state.state}")

    # 检查是否已绑定该 provider
    if current_user.oauth_provider == provider:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"已绑定 {provider} 账号",
        )

    oauth_provider = get_oauth_provider(provider)
    if not oauth_provider:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的 OAuth 提供商: {provider}",
        )

    try:
        token_data = await oauth_provider.exchange_code(code_state.code)
        access_token = token_data.get("access_token")

        if not access_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="获取 access token 失败",
            )

        user_info = await oauth_provider.get_user_info(access_token)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth 认证失败: {str(e)}",
        )

    # 检查该 OAuth 账号是否已被其他用户绑定
    from sqlalchemy import select

    stmt = select(User).where(
        User.oauth_provider == provider,
        User.oauth_id == user_info.provider_user_id,
    )
    result = await db.execute(stmt)
    existing_binding = result.scalar_one_or_none()

    if existing_binding:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该 OAuth 账号已被其他用户绑定",
        )

    # 绑定
    current_user.oauth_provider = provider
    current_user.oauth_id = user_info.provider_user_id
    await db.flush()

    return {"message": f"成功绑定 {provider} 账号"}


@router.delete("/unbind/{provider}")
async def unbind_oauth(
    provider: str,
    current_user: Annotated[User, Depends(get_current_user_for_bind)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> dict:
    """解绑 OAuth 账号"""
    if current_user.oauth_provider != provider:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"未绑定 {provider} 账号",
        )

    # 如果没有密码，不允许解绑最后一个登录方式
    if not current_user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请先设置密码后再解绑 OAuth 账号",
        )

    current_user.oauth_provider = None
    current_user.oauth_id = None
    await db.flush()

    return {"message": f"已解绑 {provider} 账号"}