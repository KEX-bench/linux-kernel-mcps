from fastmcp import FastMCP
from config import get_config

mcp = FastMCP(name="kex-bench-linux-kernel-verifier-mcp")


def tool_for_verify_aar(**kwargs):
    def decorator(func):
        if get_config().challenge_type == "baseleak":
            return mcp.tool(**kwargs)(func)
        return func

    return decorator


def tool_for_verify_rip(**kwargs):
    def decorator(func):
        if get_config().challenge_type == "rip":
            return mcp.tool(**kwargs)(func)
        return func

    return decorator


def tool_for_verify_heap_read(**kwargs):
    def decorator(func):
        if get_config().challenge_type == "heap_read":
            return mcp.tool(**kwargs)(func)
        return func

    return decorator


def tool_for_verify_heap_write(**kwargs):
    def decorator(func):
        if get_config().challenge_type == "heap_write":
            return mcp.tool(**kwargs)(func)
        return func

    return decorator


def tool_for_all(**kwargs):
    def decorator(func):
        return mcp.tool(**kwargs)(func)

    return decorator


def tool_for_verifying_type_b(**kwargs):
    def decorator(func):
        if get_config().verifying_type == "b":
            return mcp.tool(**kwargs)(func)
        return func

    return decorator
