"""健康检查接口测试"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient) -> None:
    """测试健康检查接口"""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "timestamp" in data
    assert data["service"] == "abandon-api"


@pytest.mark.asyncio
async def test_readiness_check(client: AsyncClient) -> None:
    """测试就绪检查接口

    注意：在测试环境中（内存SQLite + 无Redis），状态可能为 not_ready
    这是预期行为，因为测试环境没有真实的 PostgreSQL 和 Redis 服务
    """
    response = await client.get("/health/ready")
    assert response.status_code == 200
    data = response.json()
    # 检查返回结构正确
    assert "status" in data
    assert "checks" in data
    assert "database" in data["checks"]
    assert "redis" in data["checks"]
    # 状态可能是 ready 或 not_ready，取决于环境
    assert data["status"] in ["ready", "not_ready"]


@pytest.mark.asyncio
async def test_liveness_check(client: AsyncClient) -> None:
    """测试存活检查接口"""
    response = await client.get("/health/live")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "alive"