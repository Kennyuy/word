"""学习相关Schema"""

from datetime import date, datetime

from pydantic import BaseModel, Field


class LearningRecordCreate(BaseModel):
    """学习记录创建Schema"""

    word_id: int
    is_correct: bool
    response_time: int = Field(..., ge=0)  # 毫秒
    quality: int = Field(..., ge=0, le=5)  # SM-2质量评分
    mode: str = "card"  # card/choice/spell/listen


class LearningRecordResponse(LearningRecordCreate):
    """学习记录响应Schema"""

    id: int
    user_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class UserWordResponse(BaseModel):
    """用户词汇状态响应Schema"""

    id: int
    word_id: int
    word: str
    status: int  # 0:新词 1:学习中 2:已掌握
    mastery_level: float
    easiness_factor: float
    interval: int
    next_review_at: date | None

    model_config = {"from_attributes": True}


class TodayWordsResponse(BaseModel):
    """今日学习词汇响应Schema"""

    new_words: list[UserWordResponse]
    review_words: list[UserWordResponse]
    total_new: int
    total_review: int


class DailyStatsResponse(BaseModel):
    """每日统计响应Schema"""

    date: date
    words_learned: int
    words_reviewed: int
    words_correct: int
    words_wrong: int
    accuracy: float
    study_time: int  # 秒

    model_config = {"from_attributes": True}


class CalendarResponse(BaseModel):
    """打卡日历响应Schema"""

    date: date
    words_learned: int
    words_reviewed: int
    study_time: int
    has_record: bool


class AchievementResponse(BaseModel):
    """成就响应Schema"""

    id: int
    code: str
    name: str
    description: str
    icon: str | None
    points: int
    unlocked: bool = False
    unlocked_at: datetime | None = None

    model_config = {"from_attributes": True}


class LearningStatsResponse(BaseModel):
    """学习统计汇总响应Schema"""

    total_words: int
    mastered_words: int
    learning_words: int
    new_words: int
    total_study_time: int  # 秒
    total_days: int
    current_streak: int
    longest_streak: int
    accuracy: float