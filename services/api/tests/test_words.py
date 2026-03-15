"""词库API测试"""

import pytest
from httpx import AsyncClient


class TestWordsAPI:
    """词汇API测试"""

    @pytest.mark.asyncio
    async def test_list_words(self, client: AsyncClient) -> None:
        """测试获取词汇列表"""
        response = await client.get("/words/")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data

    @pytest.mark.asyncio
    async def test_list_words_with_keyword(self, client: AsyncClient) -> None:
        """测试关键词搜索词汇"""
        response = await client.get("/words/?keyword=abandon")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data

    @pytest.mark.asyncio
    async def test_search_words(self, client: AsyncClient) -> None:
        """测试搜索词汇（自动补全）"""
        response = await client.get("/words/search?q=ab")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestWordBooksAPI:
    """词书API测试"""

    @pytest.mark.asyncio
    async def test_list_word_books(self, client: AsyncClient) -> None:
        """测试获取词书列表"""
        response = await client.get("/words/books")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data

    @pytest.mark.asyncio
    async def test_list_word_books_with_keyword(self, client: AsyncClient) -> None:
        """测试关键词搜索词书"""
        response = await client.get("/words/books?keyword=四级")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data


class TestTagsAPI:
    """标签API测试"""

    @pytest.mark.asyncio
    async def test_list_tags(self, client: AsyncClient) -> None:
        """测试获取标签列表"""
        response = await client.get("/words/tags")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)