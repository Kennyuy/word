"""词汇相关Schema"""

from datetime import datetime

from pydantic import BaseModel, Field


class WordDefinitionBase(BaseModel):
    """词汇释义基础Schema"""

    pos: str | None = None
    definition: str
    definition_cn: str | None = None
    example: str | None = None
    example_cn: str | None = None


class WordDefinitionResponse(WordDefinitionBase):
    """词汇释义响应Schema"""

    id: int
    word_id: int

    model_config = {"from_attributes": True}


class WordBase(BaseModel):
    """词汇基础Schema"""

    word: str = Field(..., min_length=1, max_length=100)
    phonetic_us: str | None = None
    phonetic_uk: str | None = None


class WordResponse(WordBase):
    """词汇响应Schema"""

    id: int
    definitions: list[WordDefinitionResponse] = []

    model_config = {"from_attributes": True}


class WordWithTagResponse(WordResponse):
    """词汇带标签响应Schema"""

    tags: list[str] = []


class WordBookBase(BaseModel):
    """词书基础Schema"""

    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = None
    cover_url: str | None = None


class WordBookCreate(WordBookBase):
    """词书创建Schema"""

    is_public: bool = True


class WordBookResponse(WordBookBase):
    """词书响应Schema"""

    id: int
    author: str | None = None
    word_count: int
    is_public: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class WordBookDetailResponse(WordBookResponse):
    """词书详情响应Schema"""

    words: list[WordResponse] = []


class WordTagBase(BaseModel):
    """词汇标签基础Schema"""

    name: str = Field(..., min_length=1, max_length=50)


class WordTagResponse(WordTagBase):
    """词汇标签响应Schema"""

    id: int

    model_config = {"from_attributes": True}


class UserWordBookCreate(BaseModel):
    """用户添加词书Schema"""

    book_id: int
    daily_goal: int = Field(default=20, ge=5, le=200)


class UserWordBookResponse(BaseModel):
    """用户词书响应Schema"""

    id: int
    book_id: int
    book_name: str
    progress: int
    daily_goal: int
    word_count: int

    model_config = {"from_attributes": True}