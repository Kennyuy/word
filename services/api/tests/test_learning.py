"""学习模块API测试"""

import pytest
from httpx import AsyncClient


# ============ 今日词汇测试 ============


@pytest.mark.asyncio
async def test_get_today_words(client: AsyncClient) -> None:
    """测试获取今日学习词汇"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "today@example.com",
            "username": "todayuser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "today@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 获取今日词汇
    response = await client.get(
        "/learning/today",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "new_words" in data
    assert "review_words" in data
    assert "total_new" in data
    assert "total_review" in data


@pytest.mark.asyncio
async def test_get_today_words_with_limits(client: AsyncClient) -> None:
    """测试获取今日词汇（带限制参数）"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "limits@example.com",
            "username": "limitsuser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "limits@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 获取今日词汇（带限制）
    response = await client.get(
        "/learning/today?new_limit=10&review_limit=20",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200


# ============ 复习提交测试 ============


@pytest.mark.asyncio
async def test_submit_review(client: AsyncClient) -> None:
    """测试提交复习结果"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "review@example.com",
            "username": "reviewuser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "review@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 提交复习结果
    response = await client.post(
        "/learning/review",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "word_id": 1,
            "is_correct": True,
            "response_time": 2500,
            "quality": 5,
            "mode": "card",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["word_id"] == 1
    assert data["is_correct"] is True
    assert data["quality"] == 5


@pytest.mark.asyncio
async def test_submit_review_invalid_quality(client: AsyncClient) -> None:
    """测试提交无效质量评分"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "invalid@example.com",
            "username": "invaliduser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "invalid@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 提交无效质量评分
    response = await client.post(
        "/learning/review",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "word_id": 1,
            "is_correct": True,
            "response_time": 2500,
            "quality": 6,  # 无效值
            "mode": "card",
        },
    )
    assert response.status_code == 422  # Validation error


# ============ 学习统计测试 ============


@pytest.mark.asyncio
async def test_get_learning_stats(client: AsyncClient) -> None:
    """测试获取学习统计"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "stats@example.com",
            "username": "statsuser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "stats@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 获取统计
    response = await client.get(
        "/learning/stats",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "total_words" in data
    assert "mastered_words" in data
    assert "current_streak" in data
    assert "accuracy" in data


@pytest.mark.asyncio
async def test_get_daily_stats(client: AsyncClient) -> None:
    """测试获取每日统计"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "daily@example.com",
            "username": "dailyuser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "daily@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 获取每日统计
    response = await client.get(
        "/learning/stats/daily",
        headers={"Authorization": f"Bearer {token}"},
    )
    # 可能返回200或404（无数据）
    assert response.status_code in [200, 404]


# ============ 打卡日历测试 ============


@pytest.mark.asyncio
async def test_get_calendar(client: AsyncClient) -> None:
    """测试获取打卡日历"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "calendar@example.com",
            "username": "calendaruser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "calendar@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 获取当月日历
    from datetime import datetime
    now = datetime.now()

    response = await client.get(
        f"/learning/calendar?year={now.year}&month={now.month}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


# ============ 学习会话测试 ============


@pytest.mark.asyncio
async def test_start_learning_session(client: AsyncClient) -> None:
    """测试开始学习会话"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "session@example.com",
            "username": "sessionuser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "session@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 开始会话
    response = await client.post(
        "/learning/start",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "mode": "card",
            "new_limit": 10,
            "review_limit": 20,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert data["mode"] == "card"
    assert data["status"] == "active"


@pytest.mark.asyncio
async def test_get_session_progress(client: AsyncClient) -> None:
    """测试获取会话进度"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "progress@example.com",
            "username": "progressuser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "progress@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 开始会话
    start_response = await client.post(
        "/learning/start",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "mode": "card",
        },
    )
    session_id = start_response.json()["session_id"]

    # 获取进度
    response = await client.get(
        f"/learning/session/{session_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == session_id


# ============ 选择题模式测试 ============


@pytest.mark.asyncio
async def test_get_choice_question(client: AsyncClient) -> None:
    """测试获取选择题题目"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "choice@example.com",
            "username": "choiceuser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "choice@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 获取选择题
    response = await client.get(
        "/learning/choice/1",
        headers={"Authorization": f"Bearer {token}"},
    )
    # 可能返回200或404（词汇不存在）
    assert response.status_code in [200, 404]

    if response.status_code == 200:
        data = response.json()
        assert "word_id" in data
        assert "word" in data
        assert "options" in data
        assert len(data["options"]) == 4


@pytest.mark.asyncio
async def test_submit_choice_answer(client: AsyncClient) -> None:
    """测试提交选择题答案"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "choiceanswer@example.com",
            "username": "choiceansweruser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "choiceanswer@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 提交答案
    response = await client.post(
        "/learning/choice/answer",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "word_id": 1,
            "selected_option_id": 1,
            "response_time": 3000,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "is_correct" in data
    assert "quality" in data


# ============ 拼写模式测试 ============


@pytest.mark.asyncio
async def test_get_spelling_question(client: AsyncClient) -> None:
    """测试获取拼写题题目"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "spell@example.com",
            "username": "spelluser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "spell@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 获取拼写题
    response = await client.get(
        "/learning/spell/1",
        headers={"Authorization": f"Bearer {token}"},
    )
    # 可能返回200或404（词汇不存在）
    assert response.status_code in [200, 404]

    if response.status_code == 200:
        data = response.json()
        assert "word_id" in data
        assert "definition" in data


@pytest.mark.asyncio
async def test_submit_spelling_answer(client: AsyncClient) -> None:
    """测试提交拼写答案"""
    # 先注册并登录
    await client.post(
        "/users/register",
        json={
            "email": "spellanswer@example.com",
            "username": "spellansweruser",
            "password": "Test123456",
        },
    )

    login_response = await client.post(
        "/users/login",
        json={
            "email": "spellanswer@example.com",
            "password": "Test123456",
        },
    )
    token = login_response.json()["access_token"]

    # 提交拼写答案
    response = await client.post(
        "/learning/spell/answer",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "word_id": 1,
            "user_input": "test",
            "response_time": 5000,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "is_correct" in data
    assert "correct_word" in data
    assert "similarity" in data
    assert "quality" in data


# ============ 未授权访问测试 ============


@pytest.mark.asyncio
async def test_unauthorized_access(client: AsyncClient) -> None:
    """测试未授权访问"""
    # 不带token访问
    response = await client.get("/learning/today")
    assert response.status_code == 401

    response = await client.get("/learning/stats")
    assert response.status_code == 401

    response = await client.post(
        "/learning/review",
        json={
            "word_id": 1,
            "is_correct": True,
            "response_time": 2500,
            "quality": 5,
        },
    )
    assert response.status_code == 401