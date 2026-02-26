.PHONY: install dev test lint fmt check clean run run-http setup

# 安装依赖
install:
	uv sync

# 开发模式安装
dev:
	uv sync --extra dev

# 安装浏览器依赖
setup:
	crawl4ai-setup

# 运行测试
test:
	uv run pytest

# 格式化代码
fmt:
	uv run ruff format src tests
	uv run ruff check --fix src tests

# 代码检查
lint:
	uv run ruff check src tests

# 类型检查
typecheck:
	uv run mypy src

# 运行所有检查
check: fmt lint typecheck test
	@echo "✅ All checks passed!"

# 运行 MCP Server (stdio 模式)
run:
	uv run crawl4ai-mcp

# 运行 MCP Server (HTTP 模式)
run-http:
	uv run crawl4ai-mcp --transport http --port 8000

# 清理
clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# 添加到 Claude Code
add-claude:
	@echo "添加到 Claude Code:"
	@echo "claude mcp add crawl4ai uv run --project $$(pwd) crawl4ai-mcp"
