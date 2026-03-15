#!/usr/bin/env python3
"""词库导入脚本

支持从 CSV 和 JSON 文件导入词汇数据到数据库。

使用方法:
    # 导入 JSON 文件
    python scripts/import_vocabulary.py --file data/vocabulary.json --format json

    # 导入 CSV 文件
    python scripts/import_vocabulary.py --file data/vocabulary.csv --format csv

    # 创建预置词书
    python scripts/import_vocabulary.py --preset

JSON 格式示例:
{
    "book_name": "四级核心词汇",
    "book_description": "大学英语四级核心词汇",
    "words": [
        {
            "word": "abandon",
            "phonetic_us": "əˈbændən",
            "phonetic_uk": "əˈbændən",
            "definitions": [
                {
                    "pos": "v.",
                    "definition": "to leave behind or give up",
                    "definition_cn": "放弃；抛弃",
                    "example": "He abandoned his family.",
                    "example_cn": "他抛弃了他的家人。"
                }
            ]
        }
    ]
}

CSV 格式示例:
    word,phonetic_us,phonetic_uk,pos,definition,definition_cn,example,example_cn
    abandon,əˈbændən,əˈbændən,v.,to leave behind or give up,放弃；抛弃,He abandoned his family.,他抛弃了他的家人。
"""

import argparse
import asyncio
import csv
import json
import sys
from pathlib import Path
from typing import Any

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.models.word import Word, WordBook, WordBookWord, WordDefinition

settings = get_settings()

# 创建异步引擎
engine = create_async_engine(settings.database_url, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def import_from_json(
    session: AsyncSession,
    data: dict[str, Any],
    book_name: str | None = None,
    book_description: str | None = None,
) -> WordBook:
    """从 JSON 数据导入词汇"""
    # 获取词书信息
    book_name = book_name or data.get("book_name", "未命名词书")
    book_description = book_description or data.get("book_description", "")

    # 检查词书是否已存在
    stmt = select(WordBook).where(WordBook.name == book_name)
    result = await session.execute(stmt)
    existing_book = result.scalar_one_or_none()

    if existing_book:
        print(f"词书 '{book_name}' 已存在，跳过创建")
        return existing_book

    # 创建词书
    word_book = WordBook(
        name=book_name,
        description=book_description,
        word_count=0,
        is_public=True,
    )
    session.add(word_book)
    await session.flush()

    words_data = data.get("words", [])
    imported_count = 0

    for word_data in words_data:
        word_text = word_data.get("word", "").strip().lower()
        if not word_text:
            continue

        # 检查词汇是否已存在
        stmt = select(Word).where(Word.word == word_text)
        result = await session.execute(stmt)
        word = result.scalar_one_or_none()

        if not word:
            # 创建新词汇
            word = Word(
                word=word_text,
                phonetic_us=word_data.get("phonetic_us"),
                phonetic_uk=word_data.get("phonetic_uk"),
            )
            session.add(word)
            await session.flush()

            # 添加释义
            for def_data in word_data.get("definitions", []):
                definition = WordDefinition(
                    word_id=word.id,
                    pos=def_data.get("pos"),
                    definition=def_data.get("definition", ""),
                    definition_cn=def_data.get("definition_cn"),
                    example=def_data.get("example"),
                    example_cn=def_data.get("example_cn"),
                )
                session.add(definition)

        # 添加词汇到词书
        book_word = WordBookWord(
            book_id=word_book.id,
            word_id=word.id,
            order=imported_count,
        )
        session.add(book_word)

        imported_count += 1
        if imported_count % 100 == 0:
            print(f"已导入 {imported_count} 个词汇...")

    # 更新词书词汇数量
    word_book.word_count = imported_count

    await session.commit()
    print(f"词书 '{book_name}' 导入完成，共 {imported_count} 个词汇")

    return word_book


async def import_from_csv(
    session: AsyncSession,
    file_path: Path,
    book_name: str,
    book_description: str = "",
) -> WordBook:
    """从 CSV 文件导入词汇"""
    # 检查词书是否已存在
    stmt = select(WordBook).where(WordBook.name == book_name)
    result = await session.execute(stmt)
    existing_book = result.scalar_one_or_none()

    if existing_book:
        print(f"词书 '{book_name}' 已存在，跳过创建")
        return existing_book

    # 创建词书
    word_book = WordBook(
        name=book_name,
        description=book_description,
        word_count=0,
        is_public=True,
    )
    session.add(word_book)
    await session.flush()

    imported_count = 0

    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            word_text = row.get("word", "").strip().lower()
            if not word_text:
                continue

            # 检查词汇是否已存在
            stmt = select(Word).where(Word.word == word_text)
            result = await session.execute(stmt)
            word = result.scalar_one_or_none()

            if not word:
                # 创建新词汇
                word = Word(
                    word=word_text,
                    phonetic_us=row.get("phonetic_us") or None,
                    phonetic_uk=row.get("phonetic_uk") or None,
                )
                session.add(word)
                await session.flush()

                # 添加释义
                definition = WordDefinition(
                    word_id=word.id,
                    pos=row.get("pos") or None,
                    definition=row.get("definition", ""),
                    definition_cn=row.get("definition_cn") or None,
                    example=row.get("example") or None,
                    example_cn=row.get("example_cn") or None,
                )
                session.add(definition)

            # 添加词汇到词书
            book_word = WordBookWord(
                book_id=word_book.id,
                word_id=word.id,
                order=imported_count,
            )
            session.add(book_word)

            imported_count += 1
            if imported_count % 100 == 0:
                print(f"已导入 {imported_count} 个词汇...")

    # 更新词书词汇数量
    word_book.word_count = imported_count

    await session.commit()
    print(f"词书 '{book_name}' 导入完成，共 {imported_count} 个词汇")

    return word_book


async def create_preset_books(session: AsyncSession) -> list[WordBook]:
    """创建预置词书"""
    preset_data = [
        {
            "book_name": "四级核心词汇",
            "book_description": "大学英语四级考试核心词汇，涵盖高频考点词汇",
            "words": [
                {
                    "word": "abandon",
                    "phonetic_us": "əˈbændən",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to leave behind or give up completely",
                            "definition_cn": "放弃；抛弃",
                            "example": "He abandoned his plan to study abroad.",
                            "example_cn": "他放弃了出国留学的计划。",
                        }
                    ],
                },
                {
                    "word": "ability",
                    "phonetic_us": "əˈbɪləti",
                    "definitions": [
                        {
                            "pos": "n.",
                            "definition": "the capacity to do something",
                            "definition_cn": "能力；才能",
                            "example": "She has the ability to solve complex problems.",
                            "example_cn": "她有解决复杂问题的能力。",
                        }
                    ],
                },
                {
                    "word": "abroad",
                    "phonetic_us": "əˈbrɔːd",
                    "definitions": [
                        {
                            "pos": "adv.",
                            "definition": "in or to a foreign country",
                            "definition_cn": "在国外；到国外",
                            "example": "He went abroad to study medicine.",
                            "example_cn": "他出国学医了。",
                        }
                    ],
                },
                {
                    "word": "absorb",
                    "phonetic_us": "əbˈsɔːrb",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to take in or soak up",
                            "definition_cn": "吸收；理解",
                            "example": "Plants absorb water through their roots.",
                            "example_cn": "植物通过根部吸收水分。",
                        }
                    ],
                },
                {
                    "word": "abstract",
                    "phonetic_us": "ˈæbstrækt",
                    "definitions": [
                        {
                            "pos": "adj.",
                            "definition": "existing in thought but not having physical reality",
                            "definition_cn": "抽象的",
                            "example": "Love is an abstract concept.",
                            "example_cn": "爱是一个抽象的概念。",
                        },
                        {
                            "pos": "n.",
                            "definition": "a summary of a text",
                            "definition_cn": "摘要",
                            "example": "Please write an abstract for your paper.",
                            "example_cn": "请为你的论文写一个摘要。",
                        },
                    ],
                },
                {
                    "word": "academic",
                    "phonetic_us": "ˌækəˈdemɪk",
                    "definitions": [
                        {
                            "pos": "adj.",
                            "definition": "relating to education and scholarship",
                            "definition_cn": "学术的；学业的",
                            "example": "Academic performance is important for scholarships.",
                            "example_cn": "学业表现对奖学金很重要。",
                        }
                    ],
                },
                {
                    "word": "accept",
                    "phonetic_us": "əkˈsept",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to consent to receive or undertake",
                            "definition_cn": "接受；承认",
                            "example": "She accepted the job offer.",
                            "example_cn": "她接受了这份工作邀请。",
                        }
                    ],
                },
                {
                    "word": "access",
                    "phonetic_us": "ˈækses",
                    "definitions": [
                        {
                            "pos": "n.",
                            "definition": "the means to enter or approach",
                            "definition_cn": "通道；访问权",
                            "example": "Students have access to the library.",
                            "example_cn": "学生可以使用图书馆。",
                        },
                        {
                            "pos": "v.",
                            "definition": "to obtain or retrieve",
                            "definition_cn": "获取；访问",
                            "example": "You can access the files online.",
                            "example_cn": "你可以在线访问这些文件。",
                        },
                    ],
                },
                {
                    "word": "achieve",
                    "phonetic_us": "əˈtʃiːv",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to successfully accomplish something",
                            "definition_cn": "实现；达到",
                            "example": "She achieved her goal of running a marathon.",
                            "example_cn": "她实现了跑马拉松的目标。",
                        }
                    ],
                },
                {
                    "word": "acknowledge",
                    "phonetic_us": "əkˈnɑːlɪdʒ",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to admit or recognize",
                            "definition_cn": "承认；感谢",
                            "example": "He acknowledged his mistake.",
                            "example_cn": "他承认了自己的错误。",
                        }
                    ],
                },
            ],
        },
        {
            "book_name": "六级核心词汇",
            "book_description": "大学英语六级考试核心词汇，提升阅读和写作能力",
            "words": [
                {
                    "word": "abbreviate",
                    "phonetic_us": "əˈbriːvieɪt",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to shorten a word or phrase",
                            "definition_cn": "缩写；简化",
                            "example": "We abbreviate 'United States' as 'US'.",
                            "example_cn": "我们把'United States'缩写为'US'。",
                        }
                    ],
                },
                {
                    "word": "accelerate",
                    "phonetic_us": "əkˈseləreɪt",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to increase speed or rate",
                            "definition_cn": "加速；促进",
                            "example": "The car accelerated quickly.",
                            "example_cn": "汽车迅速加速。",
                        }
                    ],
                },
                {
                    "word": "accessible",
                    "phonetic_us": "əkˈsesəbl",
                    "definitions": [
                        {
                            "pos": "adj.",
                            "definition": "able to be reached or obtained",
                            "definition_cn": "可接近的；可获得的",
                            "example": "The museum is accessible to all visitors.",
                            "example_cn": "博物馆对所有游客开放。",
                        }
                    ],
                },
                {
                    "word": "accommodate",
                    "phonetic_us": "əˈkɑːmədeɪt",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to provide lodging or make adjustments",
                            "definition_cn": "容纳；适应",
                            "example": "The hotel can accommodate 500 guests.",
                            "example_cn": "这家酒店可以容纳500位客人。",
                        }
                    ],
                },
                {
                    "word": "accumulate",
                    "phonetic_us": "əˈkjuːmjəleɪt",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to gather or collect over time",
                            "definition_cn": "积累；积聚",
                            "example": "He accumulated wealth through hard work.",
                            "example_cn": "他通过努力工作积累了财富。",
                        }
                    ],
                },
            ],
        },
        {
            "book_name": "考研核心词汇",
            "book_description": "研究生入学考试高频词汇，助力考研成功",
            "words": [
                {
                    "word": "adhere",
                    "phonetic_us": "ədˈhɪr",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to stick to or follow faithfully",
                            "definition_cn": "坚持；粘附",
                            "example": "We must adhere to the rules.",
                            "example_cn": "我们必须遵守规则。",
                        }
                    ],
                },
                {
                    "word": "adjacent",
                    "phonetic_us": "əˈdʒeɪsnt",
                    "definitions": [
                        {
                            "pos": "adj.",
                            "definition": "next to or adjoining",
                            "definition_cn": "邻近的；毗邻的",
                            "example": "The two buildings are adjacent.",
                            "example_cn": "这两栋建筑是相邻的。",
                        }
                    ],
                },
                {
                    "word": "advocate",
                    "phonetic_us": "ˈædvəkeɪt",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to publicly recommend or support",
                            "definition_cn": "提倡；主张",
                            "example": "He advocates for environmental protection.",
                            "example_cn": "他提倡环境保护。",
                        },
                        {
                            "pos": "n.",
                            "definition": "a person who supports a cause",
                            "definition_cn": "提倡者；支持者",
                            "example": "She is an advocate for human rights.",
                            "example_cn": "她是人权的倡导者。",
                        },
                    ],
                },
                {
                    "word": "aesthetic",
                    "phonetic_us": "esˈθetɪk",
                    "definitions": [
                        {
                            "pos": "adj.",
                            "definition": "concerned with beauty or art",
                            "definition_cn": "美学的；审美的",
                            "example": "The building has great aesthetic value.",
                            "example_cn": "这座建筑具有很高的审美价值。",
                        }
                    ],
                },
                {
                    "word": "affiliate",
                    "phonetic_us": "əˈfɪlieɪt",
                    "definitions": [
                        {
                            "pos": "v.",
                            "definition": "to officially attach or connect",
                            "definition_cn": "使附属；接纳",
                            "example": "The college is affiliated with the university.",
                            "example_cn": "这所学院附属于该大学。",
                        }
                    ],
                },
            ],
        },
    ]

    books = []
    for data in preset_data:
        book = await import_from_json(session, data)
        books.append(book)

    return books


async def main():
    parser = argparse.ArgumentParser(description="词库导入工具")
    parser.add_argument("--file", "-f", type=str, help="导入文件路径")
    parser.add_argument("--format", "-t", type=str, choices=["json", "csv"], default="json", help="文件格式")
    parser.add_argument("--book-name", "-n", type=str, help="词书名称")
    parser.add_argument("--book-desc", "-d", type=str, default="", help="词书描述")
    parser.add_argument("--preset", "-p", action="store_true", help="创建预置词书")

    args = parser.parse_args()

    async with AsyncSessionLocal() as session:
        if args.preset:
            print("正在创建预置词书...")
            await create_preset_books(session)
            print("预置词书创建完成")
        elif args.file:
            file_path = Path(args.file)
            if not file_path.exists():
                print(f"文件不存在: {file_path}")
                sys.exit(1)

            if args.format == "json":
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                await import_from_json(session, data, args.book_name, args.book_desc)
            else:
                book_name = args.book_name or file_path.stem
                await import_from_csv(session, file_path, book_name, args.book_desc)
        else:
            parser.print_help()


if __name__ == "__main__":
    asyncio.run(main())