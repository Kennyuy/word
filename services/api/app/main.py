"""FastAPI应用入口"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

from app.cache import close_redis
from app.config import get_settings
from app.database import close_db, init_db
from app.logging_config import setup_logging
from app.middleware.security import (
    AuditLogMiddleware,
    AuthRateLimitMiddleware,
    MaxBodySizeMiddleware,
    RateLimitMiddleware,
    RequestIDMiddleware,
    RequestLoggingMiddleware,
    SecurityHeadersMiddleware,
)
from app.routers import achievements, favorites, health, leaderboard, learning, oauth, stats, users, words

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """应用生命周期管理"""
    # 启动时初始化
    setup_logging()
    await init_db()

    yield

    # 关闭时清理
    await close_db()
    await close_redis()


app = FastAPI(
    title=settings.app_name,
    description="智能背单词应用后端API - 基于SM-2算法实现科学复习",
    version="0.1.0",
    docs_url="/docs" if settings.is_development else None,
    redoc_url="/redoc" if settings.is_development else None,
    openapi_url="/openapi.json" if settings.is_development else None,
    lifespan=lifespan,
)

# 安全中间件（注意顺序：后添加的先执行）
app.add_middleware(RequestIDMiddleware)
app.add_middleware(MaxBodySizeMiddleware, max_size=1024 * 1024)  # 1MB
app.add_middleware(AuditLogMiddleware)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware, requests_per_minute=100)

# 为认证端点添加更严格的速率限制
app.add_middleware(AuthRateLimitMiddleware, requests_per_minute=5)

# CORS中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

# 注册路由（使用 API 版本前缀）
api_v1_prefix = "/api/v1"
app.include_router(health.router, tags=["健康检查"])
app.include_router(users.router, prefix=f"{api_v1_prefix}/users", tags=["用户"])
app.include_router(words.router, prefix=f"{api_v1_prefix}/words", tags=["词库"])
app.include_router(learning.router, prefix=f"{api_v1_prefix}/learning", tags=["学习"])
app.include_router(stats.router, prefix=f"{api_v1_prefix}/stats", tags=["统计"])
app.include_router(achievements.router, prefix=f"{api_v1_prefix}/achievements", tags=["成就"])
app.include_router(leaderboard.router, prefix=f"{api_v1_prefix}/leaderboard", tags=["排行榜"])
app.include_router(oauth.router, prefix=f"{api_v1_prefix}/oauth", tags=["OAuth认证"])
app.include_router(favorites.router, prefix=f"{api_v1_prefix}/favorites", tags=["生词本"])