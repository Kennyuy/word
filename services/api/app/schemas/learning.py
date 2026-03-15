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


# ============ 选择题模式 ============


class ChoiceOption(BaseModel):
    """选择题选项"""

    id: int
    text: str
    is_correct: bool = False


class ChoiceQuestionResponse(BaseModel):
    """选择题题目响应"""

    word_id: int
    word: str
    question_type: str  # definition_to_word / word_to_definition
    options: list[ChoiceOption]


class ChoiceAnswerSubmit(BaseModel):
    """选择题答案提交"""

    word_id: int
    selected_option_id: int
    response_time: int = Field(..., ge=0)  # 毫秒


class ChoiceAnswerResponse(BaseModel):
    """选择题答案响应"""

    word_id: int
    is_correct: bool
    correct_option_id: int
    quality: int  # 根据答题结果计算的SM-2质量评分


# ============ 拼写模式 ============


class SpellingQuestionResponse(BaseModel):
    """拼写题题目响应"""

    word_id: int
    definition: str  # 显示释义让用户拼写单词
    phonetic: str | None  # 音标提示（可选）
    hint: str | None = None  # 首字母提示等


class SpellingAnswerSubmit(BaseModel):
    """拼写答案提交"""

    word_id: int
    user_input: str  # 用户输入的单词
    response_time: int = Field(..., ge=0)  # 毫秒


class SpellingAnswerResponse(BaseModel):
    """拼写答案响应"""

    word_id: int
    is_correct: bool
    correct_word: str
    user_input: str
    similarity: float  # 相似度 0-1
    quality: int  # 根据答题结果计算的SM-2质量评分


# ============ 学习会话 ============


class SessionStartRequest(BaseModel):
    """开始学习会话请求"""

    mode: str = "card"  # card / choice / spell
    book_id: int | None = None
    new_limit: int = Field(20, ge=1, le=100)
    review_limit: int = Field(50, ge=1, le=200)


class SessionProgressResponse(BaseModel):
    """学习会话进度响应"""

    session_id: str
    status: str
    mode: str
    total_words: int
    completed_words: int
    correct_words: int
    progress_percentage: float
    total_time_seconds: int
    started_at: datetime | None
    completed_at: datetime | None


class SessionResultResponse(BaseModel):
    """学习会话结果响应"""

    session_id: str
    status: str
    mode: str
    total_words: int
    completed_words: int
    correct_words: int
    accuracy: float
    avg_quality: float
    total_time_seconds: int
    started_at: datetime | None
    completed_at: datetime | None
    word_results: list[dict] = []