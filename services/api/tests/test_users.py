"""用户模块接口测试"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_user(client: AsyncClient) -> None:
    """测试用户注册"""
    response = await client.post(
        "/users/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "Test123456",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["username"] == "testuser"
    assert "id" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient) -> None:
    """测试重复邮箱注册"""
    # 第一次注册
    await client.post(
        "/users/register",
        json={
            "email": "duplicate@example.com",
            "username": "user1",
            "password": "Test123456",
        },
    )

    # 第二次使用相同邮箱注册
    response = await client.post(
        "/users/register",
        json={
            "email": "duplicate@example.com",
            "username": "user2",
            "password": "Test123456",
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_login_user(client: AsyncClient) -> None:
    """测试用户登录"""
    # 先注册用户
    await client.post(
        "/users/register",
        json={
            "email": "login@example.com",
            "username": "loginuser",
            "password": "Test123456",
        },
    )

    # 登录
    response = await client.post(
        "/users/login",
        json={
            "email": "login@example.com",
            "password": "Test123456",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient) -> None:
    """测试错误密码登录"""
    # 先注册用户
    await client.post(
        "/users/register",
        json={
            "email": "wrongpass@example.com",
            "username": "wrongpassuser",
            "password": "Test123456",
        },
    )

    # 使用错误密码登录
    response = await client.post(
        "/users/login",
        json={
            "email": "wrongpass@example.com",
            "password": "WrongPassword",
        },
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user(client: AsyncClient) -> None:
    """测试获取当前用户信息"""
    # 注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "me@example.com",
            "username": "meuser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "me@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 获取当前用户信息
    response = await client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "me@example.com"
    assert data["username"] == "meuser"


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient) -> None:
    """测试刷新Token"""
    # 注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "refresh@example.com",
            "username": "refreshuser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "refresh@example.com",
            "password": "Test123456",
        },
    )
    refresh_token = login_response.json()["refresh_token"]

    # 刷新Token
    response = await client.post(
        "/users/refresh",
        headers={"Authorization": f"Bearer {refresh_token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data