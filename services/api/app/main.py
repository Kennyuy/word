"""FastAPI应用入口"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.cache import close_redis
from app.config import get_settings
from app.database import close_db, init_db
from app.logging_config import setup_logging
from app.routers import health, learning, users, words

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
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# CORS中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(health.router, tags=["健康检查"])
app.include_router(users.router, prefix="/users", tags=["用户"])
app.include_router(words.router, prefix="/words", tags=["词库"])
app.include_router(learning.router, prefix="/learning", tags=["学习"])