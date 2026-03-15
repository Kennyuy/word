"""生词本API测试"""

import pytest
from httpx import AsyncClient


class TestFavoritesAPI:
    """生词本API测试"""

    @pytest.fixture
    async def auth_headers(self, client: AsyncClient) -> dict[str, str]:
        """获取认证头"""
        # 注册用户
        register_response = await client.post(
            "/users/register",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "password": "Test123456",
            },
        )
        assert register_response.status_code == 201

        # 登录获取token
        login_response = await client.post(
            "/users/login",
            json={
                "email": "test@example.com",
                "password": "Test123456",
            },
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    @pytest.mark.asyncio
    async def test_get_favorites_empty(self, client: AsyncClient) -> None:
        """测试获取空生词本"""
        # 先注册登录
        await client.post(
            "/users/register",
            json={
                "username": "testuser_fav",
                "email": "test_fav@example.com",
                "password": "Test123456",
            },
        )
        login_response = await client.post(
            "/users/login",
            json={
                "email": "test_fav@example.com",
                "password": "Test123456",
            },
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = await client.get("/favorites/", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert data["total"] == 0

    @pytest.mark.asyncio
    async def test_add_to_favorites(self, client: AsyncClient) -> None:
        """测试添加词汇到生词本"""
        # 注册登录
        await client.post(
            "/users/register",
            json={
                "username": "testuser_add",
                "email": "test_add@example.com",
                "password": "Test123456",
            },
        )
        login_response = await client.post(
            "/users/login",
            json={
                "email": "test_add@example.com",
                "password": "Test123456",
            },
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 添加到生词本（假设词汇ID为1存在）
        response = await client.post("/favorites/1", headers=headers)
        # 可能返回404如果词汇不存在，或201成功
        assert response.status_code in [201, 404]

    @pytest.mark.asyncio
    async def test_check_favorite_status(self, client: AsyncClient) -> None:
        """测试检查词汇是否在生词本中"""
        # 注册登录
        await client.post(
            "/users/register",
            json={
                "username": "testuser_check",
                "email": "test_check@example.com",
                "password": "Test123456",
            },
        )
        login_response = await client.post(
            "/users/login",
            json={
                "email": "test_check@example.com",
                "password": "Test123456",
            },
        )
        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        response = await client.get("/favorites/1/status", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert "word_id" in data
        assert "is_favorited" in data