"""学习统计API测试"""

import pytest
from httpx import AsyncClient


class TestStatsAPI:
    """学习统计API测试"""

    @pytest.fixture
    async def auth_headers(self, client: AsyncClient) -> dict[str, str]:
        """获取认证头"""
        await client.post(
            "/users/register",
            json={
                "username": "testuser_stats",
                "email": "test_stats@example.com",
                "password": "Test123456",
            },
        )
        login_response = await client.post(
            "/users/login",
            json={
                "email": "test_stats@example.com",
                "password": "Test123456",
            },
        )
        token = login_response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    @pytest.mark.asyncio
    async def test_get_learning_stats(self, client: AsyncClient) -> None:
        """测试获取学习统计"""
        # 注册登录
        await client.post(
            "/users/register",
            json={
                "username": "testuser_stat",
                "email": "test_stat@example.com",
                "password": "Test123456",
            },
        )
        login_response = await client.post(
            "/users/login",
            json={
                "email": "test_stat@example.com",
                "password": "Test123456",
            },
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = await client.get("/learning/stats", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "total_words" in data
        assert "mastered_words" in data
        assert "learning_words" in data
        assert "new_words" in data
        assert "total_study_time" in data
        assert "total_days" in data
        assert "current_streak" in data
        assert "longest_streak" in data
        assert "accuracy" in data

    @pytest.mark.asyncio
    async def test_get_daily_stats(self, client: AsyncClient) -> None:
        """测试获取每日统计"""
        # 注册登录
        await client.post(
            "/users/register",
            json={
                "username": "testuser_daily",
                "email": "test_daily@example.com",
                "password": "Test123456",
            },
        )
        login_response = await client.post(
            "/users/login",
            json={
                "email": "test_daily@example.com",
                "password": "Test123456",
            },
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = await client.get("/learning/stats/daily", headers=headers)
        # 可能返回404如果没有统计数据
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_get_calendar(self, client: AsyncClient) -> None:
        """测试获取打卡日历"""
        # 注册登录
        await client.post(
            "/users/register",
            json={
                "username": "testuser_cal",
                "email": "test_cal@example.com",
                "password": "Test123456",
            },
        )
        login_response = await client.post(
            "/users/login",
            json={
                "email": "test_cal@example.com",
                "password": "Test123456",
            },
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = await client.get(
            "/learning/calendar?year=2026&month=3",
            headers=headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_achievements(self, client: AsyncClient) -> None:
        """测试获取成就列表"""
        # 注册登录
        await client.post(
            "/users/register",
            json={
                "username": "testuser_ach",
                "email": "test_ach@example.com",
                "password": "Test123456",
            },
        )
        login_response = await client.post(
            "/users/login",
            json={
                "email": "test_ach@example.com",
                "password": "Test123456",
            },
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = await client.get("/learning/achievements", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)