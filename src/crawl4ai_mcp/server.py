"""Crawl4AI MCP Server - 本地网页爬取服务"""

import asyncio
import json
import os
import sys
from contextlib import asynccontextmanager
from typing import AsyncIterator

from mcp.server.fastmcp import Context, FastMCP
from mcp.server.session import ServerSession

# Crawl4AI imports
from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CacheMode,
    CrawlerRunConfig,
    CrawlResult,
    LLMConfig,
    LLMExtractionStrategy,
)
from crawl4ai.deep_crawling import BFSDeepCrawlStrategy, DFSDeepCrawlStrategy


class Crawl4AIService:
    """Crawl4AI 服务封装"""

    def __init__(self):
        self.crawler: AsyncWebCrawler | None = None

    async def __aenter__(self):
        browser_config = BrowserConfig(
            headless=True,
            verbose=False,
        )
        self.crawler = AsyncWebCrawler(config=browser_config)
        await self.crawler.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.crawler:
            await self.crawler.__aexit__(exc_type, exc_val, exc_tb)

    async def crawl_url(
        self,
        url: str,
        word_count_threshold: int = 10,
        bypass_cache: bool = False,
        magic: bool = False,
    ) -> dict:
        """爬取单个 URL"""
        if not self.crawler:
            raise RuntimeError("Crawler not initialized")

        run_config = CrawlerRunConfig(
            word_count_threshold=word_count_threshold,
            cache_mode=CacheMode.BYPASS if bypass_cache else CacheMode.ENABLED,
            magic=magic,
        )

        result: CrawlResult = await self.crawler.arun(url=url, config=run_config)

        return {
            "url": result.url,
            "markdown": result.markdown.raw_markdown if result.markdown else "",
            "fit_markdown": result.markdown.fit_markdown if result.markdown else "",
            "title": result.metadata.get("title", ""),
            "description": result.metadata.get("description", ""),
            "success": result.success,
            "error": result.error_message if not result.success else None,
        }

    async def crawl_multiple(
        self,
        urls: list[str],
        max_concurrent: int = 3,
        word_count_threshold: int = 10,
    ) -> list[dict]:
        """批量爬取多个 URL"""
        if not self.crawler:
            raise RuntimeError("Crawler not initialized")

        run_config = CrawlerRunConfig(
            word_count_threshold=word_count_threshold,
            cache_mode=CacheMode.ENABLED,
        )

        results = await self.crawler.arun_many(
            urls=urls,
            config=run_config,
            max_concurrent=max_concurrent,
        )

        return [
            {
                "url": r.url,
                "markdown": r.markdown.raw_markdown if r.markdown else "",
                "fit_markdown": r.markdown.fit_markdown if r.markdown else "",
                "title": r.metadata.get("title", ""),
                "success": r.success,
                "error": r.error_message if not r.success else None,
            }
            for r in results
        ]

    async def extract_structured(
        self,
        url: str,
        instruction: str,
        schema: dict | None = None,
        provider: str = "openai/gpt-4o-mini",
        api_token: str | None = None,
    ) -> dict:
        """使用 LLM 提取结构化数据"""
        if not self.crawler:
            raise RuntimeError("Crawler not initialized")

        # 获取 API Token
        token = api_token or os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY")
        if not token:
            raise ValueError("API token not provided. Set OPENAI_API_KEY or LLM_API_KEY env var.")

        llm_config = LLMConfig(
            provider=provider,
            api_token=token,
        )

        extraction_strategy = LLMExtractionStrategy(
            llm_config=llm_config,
            instruction=instruction,
            schema=schema,
        )

        run_config = CrawlerRunConfig(
            extraction_strategy=extraction_strategy,
            cache_mode=CacheMode.BYPASS,
        )

        result: CrawlResult = await self.crawler.arun(url=url, config=run_config)

        return {
            "url": result.url,
            "extracted_content": result.extracted_content,
            "success": result.success,
            "error": result.error_message if not result.success else None,
        }

    async def get_screenshot(
        self,
        url: str,
        full_page: bool = False,
        viewport_width: int = 1920,
        viewport_height: int = 1080,
    ) -> dict:
        """获取网页截图"""
        if not self.crawler:
            raise RuntimeError("Crawler not initialized")

        run_config = CrawlerRunConfig(
            screenshot=True,
            screenshot_wait_for=2.0,
            cache_mode=CacheMode.BYPASS,
        )

        result: CrawlResult = await self.crawler.arun(url=url, config=run_config)

        screenshot_data = None
        if result.screenshot:
            import base64

            screenshot_data = base64.b64encode(result.screenshot).decode("utf-8")

        return {
            "url": result.url,
            "screenshot_base64": screenshot_data,
            "title": result.metadata.get("title", ""),
            "success": result.success,
            "error": result.error_message if not result.success else None,
        }

    async def deep_crawl(
        self,
        url: str,
        max_depth: int = 2,
        max_pages: int = 10,
        strategy: str = "bfs",
    ) -> dict:
        """深度爬取网站"""
        if not self.crawler:
            raise RuntimeError("Crawler not initialized")

        # 选择爬取策略
        if strategy == "dfs":
            crawl_strategy = DFSDeepCrawlStrategy(max_depth=max_depth)
        else:
            crawl_strategy = BFSDeepCrawlStrategy(max_depth=max_depth)

        run_config = CrawlerRunConfig(
            deep_crawl_strategy=crawl_strategy,
            stream=True,
            cache_mode=CacheMode.ENABLED,
        )

        results = []
        count = 0
        async for result in await self.crawler.arun(url=url, config=run_config):
            if count >= max_pages:
                break
            results.append(
                {
                    "url": result.url,
                    "markdown": result.markdown.raw_markdown if result.markdown else "",
                    "title": result.metadata.get("title", ""),
                    "depth": result.metadata.get("depth", 0),
                    "success": result.success,
                }
            )
            count += 1

        return {
            "start_url": url,
            "pages_crawled": len(results),
            "results": results,
        }


# 创建 lifespan 上下文管理器
@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[Crawl4AIService]:
    """管理 Crawl4AI 服务的生命周期"""
    service = Crawl4AIService()
    await service.__aenter__()
    try:
        yield service
    finally:
        await service.__aexit__(None, None, None)


# 创建 MCP Server
mcp = FastMCP(
    "crawl4ai",
    lifespan=app_lifespan,
    json_response=True,
)


# 定义工具
@mcp.tool()
async def crawl_url(
    url: str,
    word_count_threshold: int = 10,
    bypass_cache: bool = False,
    magic: bool = False,
    ctx: Context[ServerSession, Crawl4AIService] = None,
) -> dict:
    """
    爬取单个 URL，返回 Markdown 内容。

    Args:
        url: 要爬取的 URL
        word_count_threshold: 字数阈值，低于此值的内容会被过滤（默认：10）
        bypass_cache: 是否绕过缓存（默认：false）
        magic: 是否启用魔法模式，自动处理反爬虫（默认：false）
    """
    service = ctx.request_context.lifespan_context
    await ctx.info(f"正在爬取: {url}")

    try:
        result = await service.crawl_url(
            url=url,
            word_count_threshold=word_count_threshold,
            bypass_cache=bypass_cache,
            magic=magic,
        )
        await ctx.info(f"爬取完成: {url}")
        return result
    except Exception as e:
        await ctx.error(f"爬取失败: {str(e)}")
        return {"success": False, "error": str(e), "url": url}


@mcp.tool()
async def crawl_multiple(
    urls: list[str],
    max_concurrent: int = 3,
    word_count_threshold: int = 10,
    ctx: Context[ServerSession, Crawl4AIService] = None,
) -> list[dict]:
    """
    批量爬取多个 URL。

    Args:
        urls: URL 列表
        max_concurrent: 最大并发数（默认：3）
        word_count_threshold: 字数阈值（默认：10）
    """
    service = ctx.request_context.lifespan_context
    await ctx.info(f"开始批量爬取 {len(urls)} 个 URL")

    try:
        results = await service.crawl_multiple(
            urls=urls,
            max_concurrent=max_concurrent,
            word_count_threshold=word_count_threshold,
        )
        await ctx.info(f"批量爬取完成，成功 {sum(1 for r in results if r['success'])} 个")
        return results
    except Exception as e:
        await ctx.error(f"批量爬取失败: {str(e)}")
        return [{"success": False, "error": str(e), "url": url} for url in urls]


@mcp.tool()
async def extract_structured(
    url: str,
    instruction: str,
    schema: str | None = None,
    provider: str = "openai/gpt-4o-mini",
    api_token: str | None = None,
    ctx: Context[ServerSession, Crawl4AIService] = None,
) -> dict:
    """
    使用 LLM 提取结构化数据。

    Args:
        url: 要爬取的 URL
        instruction: 提取指令，描述需要提取什么数据
        schema: 输出 schema（JSON 字符串），可选
        provider: LLM 提供商（默认："openai/gpt-4o-mini"）
        api_token: API Token，可选，默认从环境变量读取
    """
    service = ctx.request_context.lifespan_context
    await ctx.info(f"开始结构化提取: {url}")

    try:
        # 解析 schema
        parsed_schema = json.loads(schema) if schema else None

        result = await service.extract_structured(
            url=url,
            instruction=instruction,
            schema=parsed_schema,
            provider=provider,
            api_token=api_token,
        )
        await ctx.info(f"结构化提取完成: {url}")
        return result
    except Exception as e:
        await ctx.error(f"结构化提取失败: {str(e)}")
        return {"success": False, "error": str(e), "url": url}


@mcp.tool()
async def get_screenshot(
    url: str,
    full_page: bool = False,
    viewport_width: int = 1920,
    viewport_height: int = 1080,
    ctx: Context[ServerSession, Crawl4AIService] = None,
) -> dict:
    """
    获取网页截图。

    Args:
        url: 要截图的 URL
        full_page: 是否截取完整页面（默认：false）
        viewport_width: 视口宽度（默认：1920）
        viewport_height: 视口高度（默认：1080）
    """
    service = ctx.request_context.lifespan_context
    await ctx.info(f"正在截图: {url}")

    try:
        result = await service.get_screenshot(
            url=url,
            full_page=full_page,
            viewport_width=viewport_width,
            viewport_height=viewport_height,
        )
        await ctx.info(f"截图完成: {url}")
        return result
    except Exception as e:
        await ctx.error(f"截图失败: {str(e)}")
        return {"success": False, "error": str(e), "url": url}


@mcp.tool()
async def deep_crawl(
    url: str,
    max_depth: int = 2,
    max_pages: int = 10,
    strategy: str = "bfs",
    ctx: Context[ServerSession, Crawl4AIService] = None,
) -> dict:
    """
    深度爬取网站。

    Args:
        url: 起始 URL
        max_depth: 最大深度（默认：2）
        max_pages: 最大页面数（默认：10）
        strategy: 爬取策略，可选 "bfs", "dfs"（默认："bfs"）
    """
    service = ctx.request_context.lifespan_context
    await ctx.info(f"开始深度爬取: {url}, 深度={max_depth}, 最大页面数={max_pages}")

    try:
        result = await service.deep_crawl(
            url=url,
            max_depth=max_depth,
            max_pages=max_pages,
            strategy=strategy,
        )
        await ctx.info(f"深度爬取完成，共 {result['pages_crawled']} 个页面")
        return result
    except Exception as e:
        await ctx.error(f"深度爬取失败: {str(e)}")
        return {"success": False, "error": str(e), "url": url, "results": []}


# 添加资源示例
@mcp.resource("crawl4ai://docs")
def get_docs() -> str:
    """获取 Crawl4AI MCP Server 文档"""
    return """
# Crawl4AI MCP Server

## 可用工具

1. **crawl_url** - 爬取单个 URL
2. **crawl_multiple** - 批量爬取多个 URL
3. **extract_structured** - 使用 LLM 提取结构化数据
4. **get_screenshot** - 获取网页截图
5. **deep_crawl** - 深度爬取网站

## 示例用法

### 爬取单个页面
```
crawl_url("https://example.com")
```

### 提取结构化数据
```
extract_structured(
    url="https://example.com/products",
    instruction="提取所有产品名称和价格",
    provider="openai/gpt-4o-mini",
    api_token="your-api-key"
)
```

### 深度爬取
```
deep_crawl(
    url="https://example.com",
    max_depth=2,
    max_pages=20,
    strategy="bfs"
)
```
"""


@mcp.resource("crawl4ai://config")
def get_config() -> str:
    """获取当前配置信息"""
    return json.dumps(
        {
            "version": "0.1.0",
            "cache_enabled": True,
            "default_word_count_threshold": 10,
            "default_max_concurrent": 3,
            "supported_strategies": ["bfs", "dfs"],
            "llm_providers": [
                "openai/gpt-4o",
                "openai/gpt-4o-mini",
                "anthropic/claude-3-sonnet",
                "anthropic/claude-3-opus",
            ],
        },
        indent=2,
    )


def main():
    """主入口点"""
    # 设置 stdout 和 stderr 为 UTF-8 编码（修复 Windows GBK 编码问题）
    if sys.platform == "win32":
        import io

        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

    import argparse

    parser = argparse.ArgumentParser(description="Crawl4AI MCP Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "http", "sse"],
        default="stdio",
        help="传输方式（默认：stdio）",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="HTTP 模式下的端口（默认：8000）",
    )

    args = parser.parse_args()

    if args.transport == "http":
        mcp.run(transport="streamable-http", port=args.port)
    elif args.transport == "sse":
        mcp.run(transport="sse", port=args.port)
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
