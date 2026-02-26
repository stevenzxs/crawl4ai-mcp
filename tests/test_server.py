"""测试 Crawl4AI MCP Server"""

import pytest
from crawl4ai_mcp.server import Crawl4AIService


@pytest.mark.asyncio
async def test_crawl_url():
    """测试单个 URL 爬取"""
    async with Crawl4AIService() as service:
        result = await service.crawl_url(
            url="https://example.com",
            word_count_threshold=10,
        )
        assert "url" in result
        assert "markdown" in result
        assert "success" in result


@pytest.mark.asyncio
async def test_crawl_multiple():
    """测试批量爬取"""
    async with Crawl4AIService() as service:
        urls = ["https://example.com", "https://httpbin.org/html"]
        results = await service.crawl_multiple(urls=urls, max_concurrent=2)
        assert len(results) == len(urls)
        for r in results:
            assert "url" in r
            assert "success" in r


@pytest.mark.asyncio
async def test_get_screenshot():
    """测试截图功能"""
    async with Crawl4AIService() as service:
        result = await service.get_screenshot(url="https://example.com")
        assert "url" in result
        assert "screenshot_base64" in result
        assert "success" in result
