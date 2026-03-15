"""词库模块路由"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.routers.users import get_current_user
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.user import UserResponse
from app.schemas.word import (
    UserWordBookCreate,
    UserWordBookResponse,
    WordBookCreate,
    WordBookDetailResponse,
    WordBookResponse,
    WordResponse,
    WordTagResponse,
)
from app.services.word import (
    add_user_word_book,
    add_word_to_book,
    create_word_book,
    delete_word_book,
    get_user_word_books,
    get_word_book_by_id,
    get_word_book_detail,
    get_word_by_id,
    list_tags,
    list_word_books,
    list_words,
    remove_user_word_book,
    search_words,
)

router = APIRouter()


# ============ 词汇列表（放在最前面，避免路由冲突）=============

@router.get("/", response_model=PaginatedResponse[WordResponse])
async def get_words(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(None, min_length=1, max_length=100, description="关键词搜索"),
    tag_id: int | None = Query(None, ge=1, description="标签ID筛选"),
    pos: str | None = Query(None, max_length=20, description="词性筛选（如 n., v., adj.）"),
    book_id: int | None = Query(None, ge=1, description="词书ID筛选"),
) -> PaginatedResponse[WordResponse]:
    """获取词汇列表

    支持多种筛选条件：
    - keyword: 模糊搜索单词
    - tag_id: 按标签筛选
    - pos: 按词性筛选
    - book_id: 按词书筛选
    """
    words, total = await list_words(db, page, page_size, keyword, tag_id, pos, book_id)
    items = [WordResponse.model_validate(w) for w in words]
    return PaginatedResponse.create(items, total, page, page_size)


@router.get("/search", response_model=list[WordResponse])
async def search_vocabulary(
    db: Annotated[AsyncSession, Depends(get_db)],
    q: str = Query(..., min_length=1, description="搜索词"),
    limit: int = Query(10, ge=1, le=50, description="返回数量"),
) -> list[WordResponse]:
    """搜索词汇（自动补全）

    根据输入的前缀快速搜索匹配的词汇，用于搜索框自动补全。
    """
    words = await search_words(db, q, limit)
    return [WordResponse.model_validate(w) for w in words]


# ============ 词书相关（具体路径放在动态路径前面）=============

@router.get("/books", response_model=PaginatedResponse[WordBookResponse])
async def get_word_books(
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str | None = Query(None),
    is_public: bool | None = Query(None),
) -> PaginatedResponse[WordBookResponse]:
    """获取词书列表"""
    books, total = await list_word_books(db, page, page_size, is_public, keyword)
    items = [WordBookResponse.model_validate(b) for b in books]
    return PaginatedResponse.create(items, total, page, page_size)


@router.post("/books", response_model=WordBookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
    book_data: WordBookCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> WordBookResponse:
    """创建词书"""
    book = await create_word_book(db, book_data, author=current_user.username)
    return WordBookResponse.model_validate(book)


@router.get("/books/{book_id}", response_model=WordBookDetailResponse)
async def get_book_detail(
    book_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> WordBookDetailResponse:
    """获取词书详情"""
    book = await get_word_book_detail(db, book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="词书不存在")

    # 转换词汇列表
    words = []
    for bw in book.words:
        if bw.word:
            words.append(WordResponse.model_validate(bw.word))

    return WordBookDetailResponse(
        id=book.id,
        name=book.name,
        description=book.description,
        cover_url=book.cover_url,
        author=book.author,
        word_count=book.word_count,
        is_public=book.is_public,
        created_at=book.created_at,
        words=words,
    )


@router.delete("/books/{book_id}", response_model=MessageResponse)
async def delete_book(
    book_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> MessageResponse:
    """删除词书"""
    book = await get_word_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="词书不存在")

    await delete_word_book(db, book)
    return MessageResponse(message="词书已删除")


@router.post("/books/{book_id}/words", response_model=MessageResponse)
async def add_word(
    book_id: int,
    word_id: int = Query(..., description="词汇ID"),
    order: int = Query(0, description="排序"),
    db: Annotated[AsyncSession, Depends(get_db)] = None,
    current_user: Annotated[UserResponse, Depends(get_current_user)] = None,
) -> MessageResponse:
    """向词书添加词汇"""
    book = await get_word_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="词书不存在")

    word = await get_word_by_id(db, word_id)
    if not word:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="词汇不存在")

    await add_word_to_book(db, book_id, word_id, order)
    return MessageResponse(message="词汇已添加到词书")


# ============ 标签相关 ============

@router.get("/tags", response_model=list[WordTagResponse])
async def get_tags(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[WordTagResponse]:
    """获取标签列表"""
    tags = await list_tags(db)
    return [WordTagResponse.model_validate(t) for t in tags]


# ============ 用户词书相关 ============

@router.get("/my/books", response_model=list[UserWordBookResponse])
async def get_my_books(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> list[UserWordBookResponse]:
    """获取我的词书列表"""
    user_books = await get_user_word_books(db, current_user.id)
    return [
        UserWordBookResponse(
            id=ub.id,
            book_id=ub.book_id,
            book_name=ub.word_book.name if ub.word_book else "",
            progress=ub.progress,
            daily_goal=ub.daily_goal,
            word_count=ub.word_book.word_count if ub.word_book else 0,
        )
        for ub in user_books
    ]


@router.post("/my/books", response_model=UserWordBookResponse, status_code=status.HTTP_201_CREATED)
async def add_my_book(
    data: UserWordBookCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> UserWordBookResponse:
    """添加词书到我的学习列表"""
    book = await get_word_book_by_id(db, data.book_id)
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="词书不存在")

    user_book = await add_user_word_book(db, current_user.id, data.book_id, data.daily_goal)
    return UserWordBookResponse(
        id=user_book.id,
        book_id=user_book.book_id,
        book_name=book.name,
        progress=user_book.progress,
        daily_goal=user_book.daily_goal,
        word_count=book.word_count,
    )


@router.delete("/my/books/{book_id}", response_model=MessageResponse)
async def remove_my_book(
    book_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[UserResponse, Depends(get_current_user)],
) -> MessageResponse:
    """从我的学习列表移除词书"""
    await remove_user_word_book(db, current_user.id, book_id)
    return MessageResponse(message="词书已从学习列表移除")


# ============ 词汇详情（动态路径放在最后）=============

@router.get("/{word_id}", response_model=WordResponse)
async def get_word(
    word_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> WordResponse:
    """获取词汇详情"""
    word = await get_word_by_id(db, word_id)
    if not word:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="词汇不存在")
    return WordResponse.model_validate(word)