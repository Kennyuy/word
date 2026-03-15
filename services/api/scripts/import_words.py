"""词汇数据导入脚本

支持从CSV文件导入词汇和词书数据到数据库。

使用方法:
    python -m scripts.import_words --book data/cet4.csv
    python -m scripts.import_words --book data/cet6.csv --name "六级词汇"
"""

import argparse
import asyncio
import csv
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session_maker
from app.models.word import Word, WordBook, WordBookWord, WordDefinition, WordTag


async def import_words_from_csv(
    session: AsyncSession,
    csv_path: str,
    book_name: str | None = None,
    book_description: str | None = None,
) -> int:
    """从CSV文件导入词汇

    CSV格式:
        word,phonetic_us,phonetic_uk,pos,definition,definition_cn,example,example_cn

    Args:
        session: 数据库会话
        csv_path: CSV文件路径
        book_name: 词书名称（可选，如果不提供则不创建词书）
        book_description: 词书描述

    Returns:
        导入的词汇数量
    """
    csv_file = Path(csv_path)
    if not csv_file.exists():
        raise FileNotFoundError(f"CSV文件不存在: {csv_path}")

    # 检查词书是否已存在
    existing_book = None
    if book_name:
        result = await session.execute(select(WordBook).where(WordBook.name == book_name))
        existing_book = result.scalar_one_or_none()

    book = existing_book
    if not existing_book and book_name:
        # 创建词书
        book = WordBook(
            name=book_name,
            description=book_description or f"{book_name}词库",
            is_public=True,
        )
        session.add(book)
        await session.flush()

    imported_count = 0
    order = 0
    processed_words = set()  # 跟踪已处理的词汇，避免重复

    with open(csv_file, encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            word_text = row.get("word", "").strip().lower()  # 统一转小写
            if not word_text:
                continue

            # 跳过已处理的词汇（CSV中的重复项）
            if word_text in processed_words:
                continue
            processed_words.add(word_text)

            # 检查词汇是否已存在
            result = await session.execute(select(Word).where(Word.word == word_text))
            existing_word = result.scalar_one_or_none()

            if existing_word:
                word = existing_word
            else:
                # 创建新词汇
                word = Word(
                    word=word_text,
                    phonetic_us=row.get("phonetic_us", "").strip() or None,
                    phonetic_uk=row.get("phonetic_uk", "").strip() or None,
                )
                session.add(word)
                await session.flush()

                # 添加释义
                pos = row.get("pos", "").strip()
                definition = row.get("definition", "").strip()
                definition_cn = row.get("definition_cn", "").strip()
                example = row.get("example", "").strip()
                example_cn = row.get("example_cn", "").strip()

                if definition:
                    word_def = WordDefinition(
                        word_id=word.id,
                        pos=pos or None,
                        definition=definition,
                        definition_cn=definition_cn or None,
                        example=example or None,
                        example_cn=example_cn or None,
                    )
                    session.add(word_def)

            # 添加到词书（检查是否已存在）
            if book:
                existing_relation = await session.execute(
                    select(WordBookWord).where(
                        WordBookWord.book_id == book.id,
                        WordBookWord.word_id == word.id,
                    )
                )
                if not existing_relation.scalar_one_or_none():
                    book_word = WordBookWord(
                        book_id=book.id,
                        word_id=word.id,
                        order=order,
                    )
                    session.add(book_word)
                    order += 1

            imported_count += 1

    # 更新词书词汇数量
    if book:
        book.word_count = order

    await session.commit()
    return imported_count


async def create_tags(session: AsyncSession) -> None:
    """创建常用标签"""
    tags = ["四级", "六级", "考研", "托福", "雅思", "GRE", "商务英语", "日常用语"]

    for tag_name in tags:
        result = await session.execute(select(WordTag).where(WordTag.name == tag_name))
        if not result.scalar_one_or_none():
            tag = WordTag(name=tag_name)
            session.add(tag)

    await session.commit()


async def main() -> None:
    parser = argparse.ArgumentParser(description="导入词汇数据")
    parser.add_argument("--book", "-b", help="CSV文件路径", required=False)
    parser.add_argument("--name", "-n", help="词书名称", default=None)
    parser.add_argument("--description", "-d", help="词书描述", default=None)
    parser.add_argument("--tags", "-t", help="创建常用标签", action="store_true")
    parser.add_argument("--all", "-a", help="导入所有预置词书", action="store_true")

    args = parser.parse_args()

    async with async_session_maker() as session:
        if args.tags:
            print("创建常用标签...")
            await create_tags(session)
            print("标签创建完成")

        if args.all:
            # 导入所有预置词书
            data_dir = Path(__file__).parent.parent / "data"

            books = [
                ("cet4.csv", "四级词汇", "大学英语四级词汇，共4500词"),
                ("cet6.csv", "六级词汇", "大学英语六级词汇，共5500词"),
            ]

            for filename, name, desc in books:
                csv_path = data_dir / filename
                if csv_path.exists():
                    print(f"正在导入 {name}...")
                    count = await import_words_from_csv(
                        session, str(csv_path), name, desc
                    )
                    print(f"  导入完成: {count} 个词汇")
                else:
                    print(f"  跳过 {name}: 文件不存在 {csv_path}")

        elif args.book:
            count = await import_words_from_csv(
                session, args.book, args.name, args.description
            )
            print(f"导入完成: {count} 个词汇")

        else:
            parser.print_help()


if __name__ == "__main__":
    asyncio.run(main())