#!/bin/bash
# Crawl4AI MCP Server 启动脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Crawl4AI MCP Server 启动脚本${NC}"
echo ""

# 检查 uv 是否安装
if ! command -v uv &> /dev/null; then
    echo -e "${RED}❌ 未找到 uv，请先安装 uv:${NC}"
    echo "   curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# 检查 Python 版本
echo -e "${BLUE}📋 检查 Python 版本...${NC}"
python_version=$(uv run python --version 2>&1 | awk '{print $2}')
echo "   Python 版本: $python_version"

# 安装依赖
echo ""
echo -e "${BLUE}📦 安装依赖...${NC}"
uv sync

# 检查 Playwright 浏览器
echo ""
echo -e "${BLUE}🌐 检查 Playwright 浏览器...${NC}"
if ! uv run python -c "from playwright.sync_api import sync_playwright; p = sync_playwright().start(); p.chromium.launch(); p.stop()" 2>/dev/null; then
    echo -e "${YELLOW}⚠️  浏览器未安装，正在安装...${NC}"
    uv run crawl4ai-setup || uv run python -m playwright install chromium
else
    echo -e "${GREEN}✅ 浏览器已安装${NC}"
fi

# 检查 .env 文件
echo ""
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  未找到 .env 文件，复制示例文件...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}   请编辑 .env 文件，添加你的 API keys${NC}"
fi

# 选择运行模式
echo ""
echo -e "${BLUE}🎯 选择运行模式:${NC}"
echo "   1) stdio 模式 (用于 Claude Code)"
echo "   2) HTTP 模式 (用于开发调试)"
echo ""
read -p "请选择 [1-2]: " choice

case $choice in
    1)
        echo ""
        echo -e "${GREEN}🚀 启动 MCP Server (stdio 模式)...${NC}"
        echo -e "${YELLOW}   提示: 按 Ctrl+C 停止服务器${NC}"
        echo ""
        uv run crawl4ai-mcp
        ;;
    2)
        echo ""
        read -p "请输入端口号 [默认 8000]: " port
        port=${port:-8000}
        echo ""
        echo -e "${GREEN}🚀 启动 MCP Server (HTTP 模式，端口 $port)...${NC}"
        echo -e "${YELLOW}   提示: 按 Ctrl+C 停止服务器${NC}"
        echo -e "${BLUE}   访问: http://localhost:$port/mcp${NC}"
        echo ""
        uv run crawl4ai-mcp --transport http --port $port
        ;;
    *)
        echo -e "${RED}❌ 无效选择${NC}"
        exit 1
        ;;
esac
