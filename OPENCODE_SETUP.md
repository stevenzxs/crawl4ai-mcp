# Crawl4AI MCP Server - OpenCode 配置指南

本文档详细说明如何在 OpenCode 中配置和使用 Crawl4AI MCP Server。

## 📋 配置详情

### 配置文件位置

```
C:\Users\ZL\.config\opencode\opencode.json
```

### 添加的配置项

在 `opencode.json` 的 `mcp` 部分添加以下配置：

```json
{
  "$schema": "https://opencode.ai/config.json",
  "plugin": [],
  "mcp": {
    "crawl4ai-mcp": {
      "command": [
        "uv",
        "run",
        "--project",
        "D:\\company\\opencode\\crawl4ai\\crawl4ai-mcp",
        "crawl4ai-mcp"
      ],
      "enabled": true,
      "type": "local"
    }
  }
}
```

### 配置说明

| 字段 | 说明 |
|------|------|
| `command` | 启动 MCP server 的命令 |
| `uv run` | 使用 uv 运行项目 |
| `--project` | 指定项目路径 |
| `crawl4ai-mcp` | 入口命令 |
| `enabled` | 是否启用该 MCP server |
| `type` | 类型为本地运行 (`local`) |

## 🚀 使用方法

### 方式一：直接在对话中使用

在 OpenCode 中直接描述你的需求，系统会自动调用相应的工具：

```
# 爬取单个网页
> 请爬取 https://example.com 的内容并总结

# 批量爬取
> 爬取以下网页：https://site1.com, https://site2.com, https://site3.com

# 结构化提取
> 从 https://example.com/products 提取所有产品名称和价格

# 网页截图
> 截取 https://example.com 的网页截图

# 深度爬取
> 深度爬取 https://docs.example.com 的所有文档页面
```

### 方式二：使用完整参数

如果需要更精确的控制，可以指定完整参数：

```
# 爬取网页（高级选项）
爬取 https://example.com，字数阈值设为50，启用反爬虫模式

# 批量爬取（指定并发数）
批量爬取 https://site1.com, https://site2.com, https://site3.com，并发数设为5

# 结构化提取（指定LLM）
使用 openai/gpt-4o 从 https://example.com 提取数据，指令："提取所有文章标题和作者"

# 截图（完整页面）
截取 https://example.com 的完整页面截图，视口大小 1920x1080

# 深度爬取（指定深度）
深度爬取 https://example.com，最大深度3层，最多20个页面
```

### 工具列表

| 工具名称 | 功能描述 | 主要参数 |
|---------|---------|---------|
| `crawl_url` | 爬取单个 URL | `url`, `word_count_threshold`, `bypass_cache`, `magic` |
| `crawl_multiple` | 批量爬取多个 URL | `urls`, `max_concurrent`, `word_count_threshold` |
| `extract_structured` | 使用 LLM 提取结构化数据 | `url`, `instruction`, `schema`, `provider`, `api_token` |
| `get_screenshot` | 获取网页截图 | `url`, `full_page`, `viewport_width`, `viewport_height` |
| `deep_crawl` | 深度爬取网站 | `url`, `max_depth`, `max_pages`, `strategy` |

### 参数详解

#### crawl_url

```json
{
  "url": "https://example.com",           // 要爬取的 URL
  "word_count_threshold": 10,             // 字数阈值，低于此值的内容会被过滤
  "bypass_cache": false,                  // 是否绕过缓存
  "magic": false                          // 是否启用魔法模式（反爬虫）
}
```

#### crawl_multiple

```json
{
  "urls": ["https://site1.com", "https://site2.com"],  // URL 列表
  "max_concurrent": 3,                                   // 最大并发数
  "word_count_threshold": 10                             // 字数阈值
}
```

#### extract_structured

```json
{
  "url": "https://example.com/products",
  "instruction": "提取所有产品名称和价格",
  "schema": "{\"type\": \"object\", ...}",  // JSON schema（可选）
  "provider": "openai/gpt-4o-mini",          // LLM 提供商
  "api_token": "sk-..."                      // API Token（可选）
}
```

#### get_screenshot

```json
{
  "url": "https://example.com",
  "full_page": false,            // 是否截取完整页面
  "viewport_width": 1920,        // 视口宽度
  "viewport_height": 1080        // 视口高度
}
```

#### deep_crawl

```json
{
  "url": "https://example.com",
  "max_depth": 2,                // 最大深度
  "max_pages": 10,               // 最大页面数
  "strategy": "bfs"              // 爬取策略：bfs 或 dfs
}
```

## ⚠️ 注意事项

### 1. 首次使用前的准备工作

#### 安装依赖

```bash
# 进入项目目录
cd D:\company\opencode\crawl4ai\crawl4ai-mcp

# 同步依赖
uv sync

# 安装 Playwright 浏览器
crawl4ai-setup
# 或
python -m playwright install chromium
```

#### 验证安装

```bash
# 运行测试
uv run pytest

# 启动服务器测试
uv run crawl4ai-mcp
```

### 2. 环境变量配置

#### 创建 .env 文件

```bash
cd D:\company\opencode\crawl4ai\crawl4ai-mcp
cp .env.example .env
```

#### 编辑 .env 文件

```bash
# OpenAI API Key（用于结构化提取）
OPENAI_API_KEY=sk-your-openai-api-key-here

# Anthropic API Key（备选）
ANTHROPIC_API_KEY=sk-ant-your-anthropic-api-key-here

# 或使用通用配置
LLM_PROVIDER=openai/gpt-4o-mini
LLM_API_KEY=sk-your-api-key-here
```

#### 支持的 LLM 提供商

- `openai/gpt-4o`
- `openai/gpt-4o-mini`
- `anthropic/claude-3-sonnet`
- `anthropic/claude-3-opus`
- `ollama/llama3.2`（本地运行，无需 API Key）

### 3. 重启 OpenCode

添加或修改 MCP 配置后，**需要重启 OpenCode** 才能生效：

```bash
# 完全退出 OpenCode
# 然后重新启动
```

### 4. 故障排除

#### 问题 1：MCP Server 无法启动

**症状**：
```
Error: Failed to start MCP server
```

**解决步骤**：
1. 检查 uv 是否安装：`uv --version`
2. 检查项目路径是否正确
3. 检查依赖是否安装：`cd D:\company\opencode\crawl4ai\crawl4ai-mcp && uv sync`
4. 检查 Python 版本：需要 >= 3.10

#### 问题 2：Playwright 浏览器未安装

**症状**：
```
Error: Browser not found
```

**解决**：
```bash
crawl4ai-setup
# 或
python -m playwright install chromium
```

#### 问题 3：LLM 提取失败

**症状**：
```
Error: API token not provided
```

**解决**：
1. 设置环境变量：`set OPENAI_API_KEY=your-key`
2. 或在 .env 文件中配置
3. 或在 extract_structured 调用时传入 `api_token` 参数

#### 问题 4：爬取被网站阻止

**症状**：
```
Error: 403 Forbidden
```

**解决**：
- 启用魔法模式：`magic: true`
- 减少并发数
- 增加请求间隔
- 使用代理（如需要）

#### 问题 5：内存不足

**症状**：
```
Error: MemoryError
```

**解决**：
- 减少 `max_concurrent`
- 降低 `max_pages`
- 增加 `word_count_threshold`
- 分批处理 URL 列表

### 5. 性能优化建议

#### 缓存使用

```json
// 使用缓存（默认，推荐）
{
  "bypass_cache": false
}

// 绕过缓存（获取最新内容）
{
  "bypass_cache": true
}
```

#### 并发控制

```json
// 低并发（适合慢速网站）
{
  "max_concurrent": 2
}

// 高并发（适合快速网站）
{
  "max_concurrent": 10
}
```

#### 内容过滤

```json
// 只保留长内容
{
  "word_count_threshold": 50
}

// 保留所有内容
{
  "word_count_threshold": 0
}
```

### 6. 安全注意事项

1. **API Key 安全**
   - 不要将 API keys 提交到版本控制
   - 使用 `.env` 文件存储敏感信息
   - 定期轮换 API keys

2. **数据隐私**
   - 遵守目标网站的 robots.txt
   - 遵守相关法规和隐私政策
   - 不要爬取敏感个人信息

3. **速率限制**
   - 注意目标网站的速率限制
   - 避免过于频繁的请求
   - 使用缓存减少重复请求

4. **缓存清理**
   ```bash
   # 定期清理缓存
   rm -rf ~/.crawl4ai/cache
   ```

### 7. 开发调试

#### 查看日志

在 OpenCode 中，MCP server 的日志会显示在对话中：
- `await ctx.info("消息")` - 普通信息
- `await ctx.debug("消息")` - 调试信息
- `await ctx.error("消息")` - 错误信息

#### 手动测试

```bash
# 进入项目目录
cd D:\company\opencode\crawl4ai\crawl4ai-mcp

# HTTP 模式（用于调试）
uv run crawl4ai-mcp --transport http --port 8000

# 使用 MCP Inspector 测试
npx -y @modelcontextprotocol/inspector
```

### 8. 更新和维护

#### 更新 MCP Server

```bash
cd D:\company\opencode\crawl4ai\crawl4ai-mcp
git pull  # 如果有更新
uv sync   # 更新依赖
```

#### 检查配置

```bash
# 查看 OpenCode 配置
cat ~/.config/opencode/opencode.json | jq '.mcp["crawl4ai-mcp"]'

# 验证 MCP server 是否启用
```

## 📚 相关链接

- [Crawl4AI 官方文档](https://docs.crawl4ai.com/)
- [MCP 协议文档](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [OpenCode 文档](https://opencode.ai)

## 🆘 获取帮助

如遇到问题：

1. 查看 [GUIDE.md](GUIDE.md) 详细使用指南
2. 查看 [README.md](README.md) 项目说明
3. 检查 [CHANGELOG.md](CHANGELOG.md) 更新日志
4. 提交 Issue 到项目仓库

---

**最后更新**：2024-02-26  
**版本**：v0.1.0
