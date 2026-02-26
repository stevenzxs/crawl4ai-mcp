import sys
import io

# 在导入任何其他模块之前设置编码
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# 现在导入并运行 server
from crawl4ai_mcp.server import main

if __name__ == "__main__":
    main()
