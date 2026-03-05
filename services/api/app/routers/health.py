"""健康检查路由"""

from datetime import datetime

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check() -> dict:
    """健康检查接口"""
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "abandon-api",
    }


@router.get("/health/ready")
async def readiness_check() -> dict:
    """就绪检查接口"""
    # TODO: 添加数据库和Redis连接检查
    return {
        "status": "ready",
        "checks": {
            "database": "ok",
            "redis": "ok",
        },
    }


@router.get("/health/live")
async def liveness_check() -> dict:
    """存活检查接口"""
    return {"status": "alive"}