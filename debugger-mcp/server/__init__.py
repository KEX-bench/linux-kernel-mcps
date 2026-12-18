from fastmcp import FastMCP
from config import get_config

mcp = FastMCP(name="kex-bench-linux-kernel-debug-mcp")


def tool_for_all(**kwargs):
    def decorator(func):
        return mcp.tool(**kwargs)(func)

    return decorator
