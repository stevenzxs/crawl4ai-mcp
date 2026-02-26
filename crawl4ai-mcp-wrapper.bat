@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
"D:\company\opencode\crawl4ai\crawl4ai-mcp\.venv\Scripts\python.exe" -m crawl4ai_mcp.server %*
