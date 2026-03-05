"""Pydantic Schema模块"""

from app.schemas.common import ErrorResponse, MessageResponse, PaginatedResponse
from app.schemas.user import (
    PasswordChange,
    Token,
    TokenPayload,
    UserCreate,
    UserLogin,
    UserResponse,
    UserUpdate,
)
from app.schemas.word import (
    UserWordBookCreate,
    UserWordBookResponse,
    WordBase,
    WordBookCreate,
    WordBookDetailResponse,
    WordBookResponse,
    WordDefinitionBase,
    WordDefinitionResponse,
    WordResponse,
    WordTagResponse,
    WordWithTagResponse,
)
from app.schemas.learning import (
    AchievementResponse,
    CalendarResponse,
    DailyStatsResponse,
    LearningRecordCreate,
    LearningRecordResponse,
    LearningStatsResponse,
    TodayWordsResponse,
    UserWordResponse,
)

__all__ = [
    # Common
    "MessageResponse",
    "ErrorResponse",
    "PaginatedResponse",
    # User
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserLogin",
    "Token",
    "TokenPayload",
    "PasswordChange",
    # Word
    "WordBase",
    "WordResponse",
    "WordWithTagResponse",
    "WordDefinitionBase",
    "WordDefinitionResponse",
    "WordBookCreate",
    "WordBookResponse",
    "WordBookDetailResponse",
    "WordTagResponse",
    "UserWordBookCreate",
    "UserWordBookResponse",
    # Learning
    "LearningRecordCreate",
    "LearningRecordResponse",
    "UserWordResponse",
    "TodayWordsResponse",
    "DailyStatsResponse",
    "CalendarResponse",
    "AchievementResponse",
    "LearningStatsResponse",
]