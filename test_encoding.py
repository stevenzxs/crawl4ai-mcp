import asyncio
import json
import sys
import io

# 设置编码
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

print("Test 1: 直接打印 Unicode 字符")
print("✓ 测试成功")
print()

print("Test 2: JSON dumps Unicode")
test_data = {"message": "✓ 测试成功", "success": True}
print(json.dumps(test_data, ensure_ascii=False))
print()

print("Test 3: 模拟 crawl4ai 输出")
try:
    from crawl4ai_mcp.server import Crawl4AIService

    print("导入成功")
except Exception as e:
    print(f"导入失败: {e}")
