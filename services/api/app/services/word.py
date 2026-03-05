"""词库服务模块"""

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.word import Word, WordBook, WordBookWord, WordDefinition, WordTag, WordTagRelation
from app.models.user import UserWordBook
from app.schemas.word import WordBookCreate, WordDefinitionBase


async def get_word_by_id(db: AsyncSession, word_id: int) -> Word | None:
    """通过ID获取词汇"""
    result = await db.execute(
        select(Word)
        .options(selectinload(Word.definitions))
        .where(Word.id == word_id)
    )
    return result.scalar_one_or_none()


async def get_word_by_text(db: AsyncSession, word: str) -> Word | None:
    """通过单词文本获取词汇"""
    result = await db.execute(
        select(Word)
        .options(selectinload(Word.definitions))
        .where(Word.word == word)
    )
    return result.scalar_one_or_none()


async def list_words(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    keyword: str | None = None,
    tag_id: int | None = None,
) -> tuple[list[Word], int]:
    """获取词汇列表"""
    query = select(Word).options(selectinload(Word.definitions))

    if keyword:
        query = query.where(Word.word.ilike(f"%{keyword}%"))

    if tag_id:
        query = query.join(WordTagRelation).where(WordTagRelation.tag_id == tag_id)

    # 统计总数
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # 分页
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    words = list(result.scalars().all())

    return words, total


async def get_word_book_by_id(db: AsyncSession, book_id: int) -> WordBook | None:
    """通过ID获取词书"""
    result = await db.execute(select(WordBook).where(WordBook.id == book_id))
    return result.scalar_one_or_none()


async def list_word_books(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 20,
    is_public: bool | None = None,
    keyword: str | None = None,
) -> tuple[list[WordBook], int]:
    """获取词书列表"""
    query = select(WordBook)

    if is_public is not None:
        query = query.where(WordBook.is_public == is_public)

    if keyword:
        query = query.where(WordBook.name.ilike(f"%{keyword}%"))

    # 统计总数
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # 分页
    query = query.order_by(WordBook.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    books = list(result.scalars().all())

    return books, total


async def get_word_book_detail(db: AsyncSession, book_id: int) -> WordBook | None:
    """获取词书详情（包含词汇）"""
    result = await db.execute(
        select(WordBook)
        .options(
            selectinload(WordBook.words).selectinload(WordBookWord.word).selectinload(Word.definitions)
        )
        .where(WordBook.id == book_id)
    )
    return result.scalar_one_or_none()


async def create_word_book(db: AsyncSession, book_data: WordBookCreate, author: str | None = None) -> WordBook:
    """创建词书"""
    book = WordBook(
        name=book_data.name,
        description=book_data.description,
        cover_url=book_data.cover_url,
        is_public=book_data.is_public,
        author=author,
    )
    db.add(book)
    await db.flush()
    await db.refresh(book)
    return book


async def update_word_book(db: AsyncSession, book: WordBook, **kwargs: Any) -> WordBook:
    """更新词书"""
    for key, value in kwargs.items():
        if value is not None and hasattr(book, key):
            setattr(book, key, value)
    await db.flush()
    await db.refresh(book)
    return book


async def delete_word_book(db: AsyncSession, book: WordBook) -> None:
    """删除词书"""
    await db.delete(book)


async def add_word_to_book(
    db: AsyncSession,
    book_id: int,
    word_id: int,
    order: int = 0,
) -> WordBookWord:
    """向词书添加词汇"""
    relation = WordBookWord(book_id=book_id, word_id=word_id, order=order)
    db.add(relation)
    await db.flush()

    # 更新词书词汇数量
    book = await get_word_book_by_id(db, book_id)
    if book:
        book.word_count += 1

    return relation


async def remove_word_from_book(db: AsyncSession, book_id: int, word_id: int) -> None:
    """从词书移除词汇"""
    result = await db.execute(
        select(WordBookWord).where(
            WordBookWord.book_id == book_id,
            WordBookWord.word_id == word_id,
        )
    )
    relation = result.scalar_one_or_none()
    if relation:
        await db.delete(relation)

        # 更新词书词汇数量
        book = await get_word_book_by_id(db, book_id)
        if book and book.word_count > 0:
            book.word_count -= 1


async def list_tags(db: AsyncSession) -> list[WordTag]:
    """获取标签列表"""
    result = await db.execute(select(WordTag).order_by(WordTag.name))
    return list(result.scalars().all())


async def get_or_create_tag(db: AsyncSession, name: str) -> WordTag:
    """获取或创建标签"""
    result = await db.execute(select(WordTag).where(WordTag.name == name))
    tag = result.scalar_one_or_none()
    if not tag:
        tag = WordTag(name=name)
        db.add(tag)
        await db.flush()
        await db.refresh(tag)
    return tag


async def add_tag_to_word(db: AsyncSession, word_id: int, tag_id: int) -> None:
    """为词汇添加标签"""
    relation = WordTagRelation(word_id=word_id, tag_id=tag_id)
    db.add(relation)
    await db.flush()


async def get_user_word_books(
    db: AsyncSession,
    user_id: int,
) -> list[UserWordBook]:
    """获取用户词书列表"""
    result = await db.execute(
        select(UserWordBook)
        .options(selectinload(UserWordBook.word_book))
        .where(UserWordBook.user_id == user_id)
    )
    return list(result.scalars().all())


async def add_user_word_book(
    db: AsyncSession,
    user_id: int,
    book_id: int,
    daily_goal: int = 20,
) -> UserWordBook:
    """用户添加词书"""
    user_book = UserWordBook(
        user_id=user_id,
        book_id=book_id,
        daily_goal=daily_goal,
    )
    db.add(user_book)
    await db.flush()
    await db.refresh(user_book)
    return user_book


async def remove_user_word_book(db: AsyncSession, user_id: int, book_id: int) -> None:
    """用户移除词书"""
    result = await db.execute(
        select(UserWordBook).where(
            UserWordBook.user_id == user_id,
            UserWordBook.book_id == book_id,
        )
    )
    user_book = result.scalar_one_or_none()
    if user_book:
        await db.delete(user_book)


async def update_user_word_book_progress(
    db: AsyncSession,
    user_id: int,
    book_id: int,
    progress: int,
) -> UserWordBook | None:
    """更新用户词书学习进度"""
    result = await db.execute(
        select(UserWordBook).where(
            UserWordBook.user_id == user_id,
            UserWordBook.book_id == book_id,
        )
    )
    user_book = result.scalar_one_or_none()
    if user_book:
        user_book.progress = progress
        await db.flush()
        await db.refresh(user_book)
    return user_book