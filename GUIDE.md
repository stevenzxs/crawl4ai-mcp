# Crawl4AI MCP Server 使用指南

## 项目结构

```
crawl4ai-mcp/
├── src/
│   └── crawl4ai_mcp/
│       ├── __init__.py      # 包初始化
│       └── server.py        # MCP Server 主代码
├── tests/
│   └── test_server.py       # 测试文件
├── pyproject.toml           # 项目配置
├── .python-version          # Python 版本
├── .env.example             # 环境变量示例
├── Makefile                 # 常用命令
└── README.md                # 项目说明
```

## 核心功能

### 1. crawl_url - 网页爬取

爬取单个 URL，返回 Markdown 格式内容。

**使用示例：**

```python
# 在 Claude Code 中使用
crawl_url(
    url="https://docs.crawl4ai.com",
    word_count_threshold=10,
    bypass_cache=False,
    magic=True  # 启用反爬虫处理
)
```

**返回结果：**

```json
{
  "url": "https://docs.crawl4ai.com",
  "markdown": "# Crawl4AI Documentation\n\n...",
  "fit_markdown": "...",
  "title": "Crawl4AI Documentation",
  "description": "Open-source LLM-friendly web crawler",
  "success": true,
  "error": null
}
```

### 2. crawl_multiple - 批量爬取

同时爬取多个 URL，支持并发控制。

**使用示例：**

```python
crawl_multiple(
    urls=[
        "https://example.com/page1",
        "https://example.com/page2",
        "https://example.com/page3"
    ],
    max_concurrent=3,
    word_count_threshold=10
)
```

### 3. extract_structured - 结构化提取

使用 LLM 从网页中提取结构化数据。

**使用示例：**

```python
# 需要设置 OPENAI_API_KEY 环境变量
extract_structured(
    url="https://example.com/products",
    instruction="提取所有产品名称、价格和描述",
    schema='{
        "type": "object",
        "properties": {
            "products": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "price": {"type": "string"},
                        "description": {"type": "string"}
                    }
                }
            }
        }
    }',
    provider="openai/gpt-4o-mini"
)
```

**支持的 LLM 提供商：**
- `openai/gpt-4o`
- `openai/gpt-4o-mini`
- `anthropic/claude-3-sonnet`
- `anthropic/claude-3-opus`
- `ollama/llama3.2` (本地运行)

### 4. get_screenshot - 网页截图

获取网页截图，支持全页面截图。

**使用示例：**

```python
get_screenshot(
    url="https://example.com",
    full_page=True,
    viewport_width=1920,
    viewport_height=1080
)
```

**返回结果：**

```json
{
  "url": "https://example.com",
  "screenshot_base64": "iVBORw0KGgoAAAANSUhEUgAA...",
  "title": "Example Domain",
  "success": true
}
```

### 5. deep_crawl - 深度爬取

深度爬取整个网站，支持多种策略。

**使用示例：**

```python
deep_crawl(
    url="https://docs.crawl4ai.com",
    max_depth=2,
    max_pages=20,
    strategy="bfs"  # 或 "dfs"
)
```

**策略说明：**
- `bfs` (Breadth-First Search): 广度优先，逐层爬取
- `dfs` (Depth-First Search): 深度优先，先深入一个分支

## 配置 Claude Desktop / Claude Code

### 方式一：stdio 模式（推荐）

1. 确保项目已安装：

```bash
cd /path/to/crawl4ai-mcp
uv sync
```

2. 添加到 Claude Code：

```bash
claude mcp add crawl4ai uv run --project /path/to/crawl4ai-mcp crawl4ai-mcp
```

### 方式二：HTTP 模式

1. 启动 HTTP 服务器：

```bash
make run-http
# 或
uv run crawl4ai-mcp --transport http --port 8000
```

2. 添加到 Claude Code：

```bash
claude mcp add --transport http crawl4ai http://localhost:8000/mcp
```

### 方式三：Claude Desktop 配置

编辑 `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) 或 `%APPDATA%/Claude/claude_desktop_config.json` (Windows)：

```json
{
  "mcpServers": {
    "crawl4ai": {
      "command": "uv",
      "args": [
        "run",
        "--project",
        "/path/to/crawl4ai-mcp",
        "crawl4ai-mcp"
      ],
      "env": {
        "OPENAI_API_KEY": "your-api-key"
      }
    }
  }
}
```

## 使用场景示例

### 场景 1：竞品分析

```
用户：请爬取 https://competitor.com 的产品页面，提取所有产品信息和价格

Claude: 我将帮您爬取并提取竞品的产品信息。

[调用 deep_crawl 获取产品页面列表]
[调用 extract_structured 提取产品信息]

提取到的产品信息：
1. 产品 A - $99 - 功能：...
2. 产品 B - $149 - 功能：...
...
```

### 场景 2：文档爬取

```
用户：请爬取 https://docs.example.com 的整个文档站点

Claude: 我将深度爬取整个文档站点。

[调用 deep_crawl，max_depth=3, max_pages=100]

已爬取 50 个文档页面，总字数约 100,000 字。
主要章节包括：...
```

### 场景 3：网页存档

```
用户：请截屏保存 https://important-page.com 的当前状态

Claude: 我将获取该页面的截图。

[调用 get_screenshot，full_page=true]

已获取完整页面截图，分辨率 1920x1080。
```

### 场景 4：批量数据处理

```
用户：我有以下 10 个 URL，请提取每个页面的标题和主要内容

Claude: 我将批量爬取这些 URL。

[调用 crawl_multiple]

处理结果：
1. URL 1 - 标题：... - 成功 ✓
2. URL 2 - 标题：... - 成功 ✓
...
```

## 环境变量配置

创建 `.env` 文件：

```bash
# 复制示例文件
cp .env.example .env

# 编辑 .env 文件，填入你的 API keys
```

```bash
# OpenAI (用于结构化提取)
OPENAI_API_KEY=sk-...

# Anthropic (备选)
ANTHROPIC_API_KEY=sk-ant-...

# 本地 Ollama (免费)
OLLAMA_HOST=http://localhost:11434
```

## 性能优化

### 1. 缓存使用

Crawl4AI 会自动缓存爬取结果，可以通过以下方式控制：

```python
# 使用缓存（默认）
crawl_url(url="...", bypass_cache=False)

# 绕过缓存
crawl_url(url="...", bypass_cache=True)
```

### 2. 并发控制

批量爬取时调整并发数：

```python
# 低并发，适合慢速网站
crawl_multiple(urls=[...], max_concurrent=2)

# 高并发，适合快速网站
crawl_multiple(urls=[...], max_concurrent=10)
```

### 3. 内容过滤

调整字数阈值过滤短内容：

```python
# 只保留长内容
crawl_url(url="...", word_count_threshold=50)

# 保留所有内容
crawl_url(url="...", word_count_threshold=0)
```

### 4. 魔法模式

启用魔法模式处理复杂网站：

```python
crawl_url(url="...", magic=True)
```

## 故障排除

### 问题 1：Playwright 未安装

**症状：**
```
Error: Browser not found
```

**解决：**
```bash
crawl4ai-setup
# 或
python -m playwright install chromium
```

### 问题 2：LLM 提取失败

**症状：**
```
Error: API token not provided
```

**解决：**
```bash
export OPENAI_API_KEY="your-api-key"
# 或编辑 .env 文件
```

### 问题 3：内存不足

**症状：**
```
Error: MemoryError
```

**解决：**
- 减少 `max_concurrent`
- 降低 `max_pages`
- 增加 `word_count_threshold`
- 分批处理 URL 列表

### 问题 4：被网站阻止

**症状：**
```
Error: 403 Forbidden
```

**解决：**
```python
# 启用魔法模式
crawl_url(url="...", magic=True)

# 或使用深度爬取，降低频率
deep_crawl(url="...", max_pages=5)
```

## 开发调试

### 使用 MCP Inspector

```bash
# 启动 HTTP 模式
make run-http

# 在另一个终端
npx -y @modelcontextprotocol/inspector
```

然后打开浏览器访问 `http://localhost:5173`，连接到 `http://localhost:8000/mcp`。

### 查看日志

```python
# 在工具调用中查看进度
await ctx.info("正在爬取...")
await ctx.debug("详细信息")
await ctx.error("错误信息")
```

## 安全注意事项

1. **API Key 安全**：不要提交 API keys 到版本控制，使用 `.env` 文件
2. **速率限制**：注意目标网站的速率限制，避免被封禁
3. **数据隐私**：爬取的数据要遵守相关法规和隐私政策
4. **缓存清理**：定期清理缓存目录 `~/.crawl4ai/cache`

## 进一步阅读

- [Crawl4AI 文档](https://docs.crawl4ai.com/)
- [MCP 协议文档](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
