"""学习会话管理服务

管理学习会话的创建、暂停、恢复和统计。
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from enum import Enum


class SessionStatus(str, Enum):
    """会话状态"""
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


@dataclass
class LearningSession:
    """学习会话"""
    session_id: str
    user_id: int
    book_id: int | None = None
    mode: str = "card"  # card, choice, spell
    status: SessionStatus = SessionStatus.ACTIVE
    started_at: datetime = field(default_factory=datetime.utcnow)
    paused_at: datetime | None = None
    completed_at: datetime | None = None
    total_words: int = 0
    completed_words: int = 0
    correct_words: int = 0
    total_time_seconds: int = 0
    word_results: list[dict[str, Any]] = field(default_factory=list)


# 内存存储学习会话（生产环境应使用 Redis）
_sessions: dict[str, LearningSession] = {}


def generate_session_id(user_id: int) -> str:
    """生成会话ID"""
    import uuid
    return f"session_{user_id}_{uuid.uuid4().hex[:8]}"


async def create_session(
    user_id: int,
    mode: str = "card",
    book_id: int | None = None,
    total_words: int = 0,
) -> LearningSession:
    """
    创建学习会话

    Args:
        user_id: 用户ID
        mode: 学习模式 (card/choice/spell)
        book_id: 词书ID（可选）
        total_words: 总词汇数

    Returns:
        学习会话对象
    """
    session_id = generate_session_id(user_id)
    session = LearningSession(
        session_id=session_id,
        user_id=user_id,
        book_id=book_id,
        mode=mode,
        status=SessionStatus.ACTIVE,
        started_at=datetime.utcnow(),
        total_words=total_words,
    )
    _sessions[session_id] = session
    return session


async def get_session(session_id: str) -> LearningSession | None:
    """获取学习会话"""
    return _sessions.get(session_id)


async def pause_session(session_id: str) -> LearningSession | None:
    """暂停学习会话"""
    session = _sessions.get(session_id)
    if session and session.status == SessionStatus.ACTIVE:
        session.status = SessionStatus.PAUSED
        session.paused_at = datetime.utcnow()
    return session


async def resume_session(session_id: str) -> LearningSession | None:
    """恢复学习会话"""
    session = _sessions.get(session_id)
    if session and session.status == SessionStatus.PAUSED:
        session.status = SessionStatus.ACTIVE
        session.paused_at = None
    return session


async def complete_session(
    session_id: str,
    final_results: list[dict[str, Any]] | None = None,
) -> LearningSession | None:
    """
    完成学习会话

    Args:
        session_id: 会话ID
        final_results: 最终学习结果列表

    Returns:
        完成的会话对象
    """
    session = _sessions.get(session_id)
    if not session:
        return None

    session.status = SessionStatus.COMPLETED
    session.completed_at = datetime.utcnow()

    if final_results:
        session.word_results = final_results
        session.completed_words = len(final_results)
        session.correct_words = sum(1 for r in final_results if r.get("is_correct", False))

    # 计算总学习时间
    if session.started_at:
        time_diff = session.completed_at - session.started_at
        session.total_time_seconds = int(time_diff.total_seconds())

    return session


async def abandon_session(session_id: str) -> LearningSession | None:
    """放弃学习会话"""
    session = _sessions.get(session_id)
    if session:
        session.status = SessionStatus.ABANDONED
        session.completed_at = datetime.utcnow()
    return session


async def record_word_result(
    session_id: str,
    word_id: int,
    is_correct: bool,
    quality: int,
    response_time_ms: int = 0,
) -> LearningSession | None:
    """
    记录单词学习结果

    Args:
        session_id: 会话ID
        word_id: 词汇ID
        is_correct: 是否正确
        quality: 回答质量 (0-5)
        response_time_ms: 响应时间（毫秒）

    Returns:
        更新后的会话对象
    """
    session = _sessions.get(session_id)
    if not session:
        return None

    session.word_results.append({
        "word_id": word_id,
        "is_correct": is_correct,
        "quality": quality,
        "response_time_ms": response_time_ms,
        "recorded_at": datetime.utcnow().isoformat(),
    })
    session.completed_words = len(session.word_results)
    if is_correct:
        session.correct_words += 1

    return session


async def get_session_statistics(session_id: str) -> dict[str, Any] | None:
    """
    获取会话统计

    Args:
        session_id: 会话ID

    Returns:
        会话统计数据
    """
    session = _sessions.get(session_id)
    if not session:
        return None

    accuracy = 0.0
    if session.completed_words > 0:
        accuracy = round(session.correct_words / session.completed_words * 100, 1)

    avg_quality = 0.0
    if session.word_results:
        avg_quality = round(
            sum(r.get("quality", 0) for r in session.word_results) / len(session.word_results),
            1
        )

    return {
        "session_id": session.session_id,
        "status": session.status.value,
        "mode": session.mode,
        "started_at": session.started_at.isoformat() if session.started_at else None,
        "completed_at": session.completed_at.isoformat() if session.completed_at else None,
        "total_words": session.total_words,
        "completed_words": session.completed_words,
        "correct_words": session.correct_words,
        "accuracy": accuracy,
        "avg_quality": avg_quality,
        "total_time_seconds": session.total_time_seconds,
        "progress_percentage": round(session.completed_words / session.total_words * 100, 1) if session.total_words > 0 else 0,
    }


async def get_user_active_sessions(user_id: int) -> list[LearningSession]:
    """获取用户的活动会话"""
    return [
        s for s in _sessions.values()
        if s.user_id == user_id and s.status == SessionStatus.ACTIVE
    ]


async def cleanup_old_sessions(max_age_hours: int = 24) -> int:
    """
    清理过期会话

    Args:
        max_age_hours: 最大保留时间（小时）

    Returns:
        清理的会话数量
    """
    from datetime import timedelta

    cutoff = datetime.utcnow() - timedelta(hours=max_age_hours)
    to_remove = [
        sid for sid, s in _sessions.items()
        if s.started_at < cutoff and s.status in [SessionStatus.COMPLETED, SessionStatus.ABANDONED]
    ]

    for sid in to_remove:
        del _sessions[sid]

    return len(to_remove)