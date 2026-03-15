"""学习模块路由"""

from datetime import date
from typing import Annotated
import random

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.learning import UserWord
from app.models.word import Word, WordDefinition
from app.routers.users import get_current_user
from app.schemas.common import MessageResponse
from app.schemas.learning import (
    AchievementResponse,
    CalendarResponse,
    ChoiceAnswerResponse,
    ChoiceAnswerSubmit,
    ChoiceOption,
    ChoiceQuestionResponse,
    DailyStatsResponse,
    LearningRecordCreate,
    LearningRecordResponse,
    LearningStatsResponse,
    SessionProgressResponse,
    SessionResultResponse,
    SessionStartRequest,
    SpellingAnswerResponse,
    SpellingAnswerSubmit,
    SpellingQuestionResponse,
    TodayWordsResponse,
    UserWordResponse,
)
from app.schemas.user import UserResponse
from app.services.learning import (
    check_and_unlock_achievements,
    get_achievements,
    get_calendar,
    get_daily_stats,
    get_learning_stats,
    get_today_new_words,
    get_today_review_words,
    submit_review,
)
from app.services.session import (
    LearningSession,
    SessionStatus,
    create_session,
    get_session,
    get_session_statistics,
    record_word_result,
    complete_session,
    pause_session,
    resume_session,
)

router = APIRouter()


@router.get("/today", response_model=TodayWordsResponse)
async def get_today_words(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    new_limit: int = Query(20, ge=1, le=100),
    review_limit: int = Query(50, ge=1, le=200),
) -> TodayWordsResponse:
    """获取今日学习词汇"""
    new_words = await get_today_new_words(db, current_user.id, limit=new_limit)
    review_words = await get_today_review_words(db, current_user.id, limit=review_limit)

    return TodayWordsResponse(
        new_words=[UserWordResponse.model_validate(w) for w in new_words],
        review_words=[UserWordResponse.model_validate(w) for w in review_words],
        total_new=len(new_words),
        total_review=len(review_words),
    )


@router.post("/review", response_model=LearningRecordResponse)
async def create_review(
    record_data: LearningRecordCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> LearningRecordResponse:
    """提交复习结果"""
    record, _ = await submit_review(db, current_user.id, record_data)

    # 检查成就解锁
    await check_and_unlock_achievements(db, current_user.id)

    return LearningRecordResponse.model_validate(record)


@router.get("/stats", response_model=LearningStatsResponse)
async def get_stats(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> LearningStatsResponse:
    """获取学习统计"""
    stats = await get_learning_stats(db, current_user.id)
    return LearningStatsResponse(**stats)


@router.get("/stats/daily", response_model=DailyStatsResponse | None)
async def get_daily(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    target_date: date | None = Query(None),
) -> DailyStatsResponse | None:
    """获取每日统计"""
    stats = await get_daily_stats(db, current_user.id, target_date)
    if not stats:
        return None

    accuracy = 0.0
    if stats.words_reviewed > 0:
        accuracy = round(stats.words_correct / stats.words_reviewed * 100, 1)

    return DailyStatsResponse(
        date=stats.date,
        words_learned=stats.words_learned,
        words_reviewed=stats.words_reviewed,
        words_correct=stats.words_correct,
        words_wrong=stats.words_wrong,
        accuracy=accuracy,
        study_time=stats.study_time,
    )


@router.get("/calendar", response_model=list[CalendarResponse])
async def get_learning_calendar(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    year: int = Query(..., ge=2020, le=2100),
    month: int = Query(..., ge=1, le=12),
) -> list[CalendarResponse]:
    """获取打卡日历"""
    stats_list = await get_calendar(db, current_user.id, year, month)
    return [
        CalendarResponse(
            date=s.date,
            words_learned=s.words_learned,
            words_reviewed=s.words_reviewed,
            study_time=s.study_time,
            has_record=True,
        )
        for s in stats_list
    ]


@router.get("/achievements", response_model=list[AchievementResponse])
async def get_user_achievements(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> list[AchievementResponse]:
    """获取成就列表"""
    achievements = await get_achievements(db, current_user.id)
    return [AchievementResponse(**a) for a in achievements]


@router.post("/start", response_model=SessionProgressResponse)
async def start_learning_session(
    request: SessionStartRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> SessionProgressResponse:
    """开始学习会话"""
    # 获取今日词汇
    new_words = await get_today_new_words(db, current_user.id, limit=request.new_limit)
    review_words = await get_today_review_words(db, current_user.id, limit=request.review_limit)
    total_words = len(new_words) + len(review_words)

    # 创建会话
    session = await create_session(
        user_id=current_user.id,
        mode=request.mode,
        book_id=request.book_id,
        total_words=total_words,
    )

    stats = await get_session_statistics(session.session_id)
    return SessionProgressResponse(**stats)


@router.post("/session/{session_id}/pause", response_model=SessionProgressResponse)
async def pause_learning_session(
    session_id: str,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> SessionProgressResponse:
    """暂停学习会话"""
    session = await pause_session(session_id)
    if not session:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="会话不存在")

    stats = await get_session_statistics(session_id)
    return SessionProgressResponse(**stats)


@router.post("/session/{session_id}/resume", response_model=SessionProgressResponse)
async def resume_learning_session(
    session_id: str,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> SessionProgressResponse:
    """恢复学习会话"""
    session = await resume_session(session_id)
    if not session:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="会话不存在")

    stats = await get_session_statistics(session_id)
    return SessionProgressResponse(**stats)


@router.post("/session/{session_id}/complete", response_model=SessionResultResponse)
async def complete_learning_session(
    session_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> SessionResultResponse:
    """完成学习会话"""
    session = await complete_session(session_id)
    if not session:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="会话不存在")

    # 检查成就解锁
    await check_and_unlock_achievements(db, current_user.id)

    stats = await get_session_statistics(session_id)
    return SessionResultResponse(**stats)


@router.get("/session/{session_id}", response_model=SessionProgressResponse)
async def get_session_progress(
    session_id: str,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> SessionProgressResponse:
    """获取会话进度"""
    stats = await get_session_statistics(session_id)
    if not stats:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="会话不存在")

    return SessionProgressResponse(**stats)


# ============ 选择题模式 ============


@router.get("/choice/{word_id}", response_model=ChoiceQuestionResponse)
async def get_choice_question(
    word_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    question_type: str = Query("definition_to_word", description="题目类型"),
) -> ChoiceQuestionResponse:
    """获取选择题题目

    question_type:
    - definition_to_word: 根据释义选单词
    - word_to_definition: 根据单词选释义
    """
    # 获取目标词汇
    result = await db.execute(
        select(Word)
        .options(selectinload(Word.definitions))
        .where(Word.id == word_id)
    )
    target_word = result.scalar_one_or_none()
    if not target_word:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="词汇不存在")

    # 获取干扰选项（随机选择其他词汇）
    distractors_result = await db.execute(
        select(Word)
        .options(selectinload(Word.definitions))
        .where(Word.id != word_id)
        .order_by(Word.id)
        .limit(10)
    )
    distractors = list(distractors_result.scalars().all())
    random.shuffle(distractors)
    distractors = distractors[:3]  # 取3个干扰项

    options = []

    if question_type == "definition_to_word":
        # 根据释义选单词
        correct_option = ChoiceOption(
            id=1,
            text=target_word.word,
            is_correct=True,
        )
        options.append(correct_option)

        for i, word in enumerate(distractors, start=2):
            options.append(ChoiceOption(
                id=i,
                text=word.word,
                is_correct=False,
            ))
    else:
        # 根据单词选释义
        definition = target_word.definitions[0].definition if target_word.definitions else "无释义"
        correct_option = ChoiceOption(
            id=1,
            text=definition,
            is_correct=True,
        )
        options.append(correct_option)

        for i, word in enumerate(distractors, start=2):
            text = word.definitions[0].definition if word.definitions else "无释义"
            options.append(ChoiceOption(
                id=i,
                text=text,
                is_correct=False,
            ))

    # 随机打乱选项顺序
    random.shuffle(options)

    return ChoiceQuestionResponse(
        word_id=word_id,
        word=target_word.word,
        question_type=question_type,
        options=options,
    )


@router.post("/choice/answer", response_model=ChoiceAnswerResponse)
async def submit_choice_answer(
    answer: ChoiceAnswerSubmit,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> ChoiceAnswerResponse:
    """提交选择题答案"""
    # 获取词汇
    result = await db.execute(
        select(Word)
        .options(selectinload(Word.definitions))
        .where(Word.id == answer.word_id)
    )
    word = result.scalar_one_or_none()
    if not word:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="词汇不存在")

    # 获取正确答案
    question_result = await get_choice_question(
        word_id=answer.word_id,
        db=db,
        current_user=current_user,
    )

    correct_option = next(
        (opt for opt in question_result.options if opt.is_correct),
        None
    )

    is_correct = correct_option and answer.selected_option_id == correct_option.id

    # 根据答题结果计算质量评分
    if is_correct:
        if answer.response_time < 3000:  # 3秒内
            quality = 5
        elif answer.response_time < 5000:  # 5秒内
            quality = 4
        else:
            quality = 3
    else:
        quality = 2 if answer.response_time > 10000 else 1

    # 提交学习记录
    record_data = LearningRecordCreate(
        word_id=answer.word_id,
        is_correct=is_correct,
        response_time=answer.response_time,
        quality=quality,
        mode="choice",
    )
    await submit_review(db, current_user.id, record_data)

    return ChoiceAnswerResponse(
        word_id=answer.word_id,
        is_correct=is_correct,
        correct_option_id=correct_option.id if correct_option else 0,
        quality=quality,
    )


# ============ 拼写模式 ============


@router.get("/spell/{word_id}", response_model=SpellingQuestionResponse)
async def get_spelling_question(
    word_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    show_hint: bool = Query(False, description="是否显示提示"),
) -> SpellingQuestionResponse:
    """获取拼写题题目"""
    # 获取词汇
    result = await db.execute(
        select(Word)
        .options(selectinload(Word.definitions))
        .where(Word.id == word_id)
    )
    word = result.scalar_one_or_none()
    if not word:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="词汇不存在")

    definition = word.definitions[0].definition if word.definitions else "无释义"

    hint = None
    if show_hint:
        # 首字母提示
        hint = f"首字母: {word.word[0].upper()}"

    return SpellingQuestionResponse(
        word_id=word_id,
        definition=definition,
        phonetic=word.phonetic_us,
        hint=hint,
    )


@router.post("/spell/answer", response_model=SpellingAnswerResponse)
async def submit_spelling_answer(
    answer: SpellingAnswerSubmit,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> SpellingAnswerResponse:
    """提交拼写答案"""
    # 获取词汇
    result = await db.execute(
        select(Word)
        .where(Word.id == answer.word_id)
    )
    word = result.scalar_one_or_none()
    if not word:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="词汇不存在")

    correct_word = word.word.lower()
    user_input = answer.user_input.strip().lower()

    # 计算相似度
    from difflib import SequenceMatcher
    similarity = SequenceMatcher(None, correct_word, user_input).ratio()

    # 判断是否正确（完全匹配或相似度超过90%）
    is_correct = user_input == correct_word or similarity >= 0.9

    # 根据答题结果计算质量评分
    if is_correct and user_input == correct_word:
        if answer.response_time < 5000:  # 5秒内完全正确
            quality = 5
        elif answer.response_time < 10000:  # 10秒内完全正确
            quality = 4
        else:
            quality = 3
    elif is_correct:  # 相似度高但有小错误
        quality = 3
    elif similarity >= 0.7:  # 有一定相似度
        quality = 2
    else:
        quality = 1

    # 提交学习记录
    record_data = LearningRecordCreate(
        word_id=answer.word_id,
        is_correct=is_correct,
        response_time=answer.response_time,
        quality=quality,
        mode="spell",
    )
    await submit_review(db, current_user.id, record_data)

    return SpellingAnswerResponse(
        word_id=answer.word_id,
        is_correct=is_correct,
        correct_word=word.word,
        user_input=answer.user_input,
        similarity=round(similarity, 2),
        quality=quality,
    )