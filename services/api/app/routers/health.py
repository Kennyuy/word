"""健康检查路由"""

import os
import sys
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Response
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.cache import get_redis
from app.database import get_db, get_db_pool_status

router = APIRouter()

# 应用启动时间
START_TIME = datetime.utcnow()

# 应用版本（从环境变量或默认值）
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
APP_COMMIT = os.getenv("APP_COMMIT", "unknown")


def get_uptime() -> str:
    """计算应用运行时间"""
    delta = datetime.utcnow() - START_TIME
    days = delta.days
    hours, remainder = divmod(delta.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    parts.append(f"{seconds}s")

    return " ".join(parts)


@router.get("/health")
async def health_check(response: Response) -> dict[str, Any]:
    """健康检查接口 - 基本检查"""
    response.headers["Cache-Control"] = "no-cache"
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "abandon-api",
        "version": APP_VERSION,
    }


@router.get("/health/ready")
async def readiness_check(
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
) -> dict[str, Any]:
    """就绪检查接口 - 检查数据库和Redis连接"""
    response.headers["Cache-Control"] = "no-cache"

    checks: dict[str, Any] = {}
    is_healthy = True

    # 检查数据库连接
    try:
        result = await db.execute(text("SELECT 1"))
        result.fetchone()
        checks["database"] = {
            "status": "ok",
            "type": "postgresql",
        }
    except Exception as e:
        checks["database"] = {
            "status": "error",
            "message": str(e)[:100],
        }
        is_healthy = False

    # 检查Redis连接
    try:
        start = datetime.utcnow()
        await redis.ping()
        latency = (datetime.utcnow() - start).total_seconds() * 1000
        checks["redis"] = {
            "status": "ok",
            "latency_ms": round(latency, 2),
        }
    except Exception as e:
        checks["redis"] = {
            "status": "error",
            "message": str(e)[:100],
        }
        is_healthy = False

    status = "ready" if is_healthy else "not_ready"
    response.status_code = 200 if is_healthy else 503

    return {
        "status": status,
        "timestamp": datetime.utcnow().isoformat(),
        "checks": checks,
    }


@router.get("/health/live")
async def liveness_check(response: Response) -> dict[str, Any]:
    """存活检查接口 - 检查进程是否存活"""
    response.headers["Cache-Control"] = "no-cache"
    return {"status": "alive"}


@router.get("/health/details")
async def health_details(
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
) -> dict[str, Any]:
    """详细健康检查接口 - 包含完整系统信息"""
    response.headers["Cache-Control"] = "no-cache"

    details: dict[str, Any] = {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "uptime": get_uptime(),
        "started_at": START_TIME.isoformat(),
        "version": APP_VERSION,
        "commit": APP_COMMIT,
        "python": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "environment": os.getenv("APP_ENV", "development"),
    }

    # 数据库详情
    try:
        # 获取数据库版本
        result = await db.execute(text("SELECT version()"))
        db_version = result.scalar()

        # 获取连接数
        result = await db.execute(text("SELECT count(*) FROM pg_stat_activity WHERE datname = current_database()"))
        db_connections = result.scalar()

        # 获取连接池状态
        pool_status = await get_db_pool_status()

        details["database"] = {
            "status": "ok",
            "version": db_version.split(",")[0] if db_version else "unknown",
            "connections": db_connections,
            "pool": pool_status,
        }
    except Exception as e:
        details["database"] = {
            "status": "error",
            "message": str(e)[:100],
        }
        details["status"] = "degraded"

    # Redis 详情
    try:
        start = datetime.utcnow()
        await redis.ping()
        latency = (datetime.utcnow() - start).total_seconds() * 1000

        # 获取 Redis 信息
        info = await redis.info("memory")
        used_memory = info.get("used_memory_human", "unknown")

        details["redis"] = {
            "status": "ok",
            "latency_ms": round(latency, 2),
            "memory_used": used_memory,
        }
    except Exception as e:
        details["redis"] = {
            "status": "error",
            "message": str(e)[:100],
        }
        details["status"] = "degraded"

    return details