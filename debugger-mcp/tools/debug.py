import sys
import json
from pydantic import Field

from server import tool_for_all
from utils import run_verifier


@tool_for_all(
    name="get_symbol_address",
    description="Get symbol's actual address",
)
def get_symbol_address(
    symbols: list[str] = Field(
        description="List of symbols whose addresses you want to know"
    ),
) -> str:
    request = {"proc": "static_offset", "args": {"symbols": symbols}}

    return run_verifier(request)


@tool_for_all(
    name="execute_gdb_script",
    description="Execute a GDB script against the target binary in debug environment",
)
def execute_gdb_script(
    make_script: str = Field(
        description="Script (Makefile) that builds  code that can execute kernel functions"
    ),
    code: str = Field(description="Code that can execute kernel functions"),
    src_filename: str = Field(
        description="The file name of the code that make_script will build (e.g. main.c)"
    ),
    gdb_script: str = Field(description="gdb script for debugging and getting results"),
) -> str:
    request = {
        "proc": "gdb",
        "args": {
            "make_script": make_script,
            "exploit_code": code,
            "src_filename": src_filename,
            "script": gdb_script,
        },
    }

    return run_verifier(request)


@tool_for_all(
    name="execute_shell",
    description="Run shell in kernel debug environment",
)
def execute_shell(
    cmd: str = Field(description="shell command"),
    root: bool = Field(description="run as root"),
) -> str:
    request = {
        "proc": "shell",
        "args": {"shell_command": cmd, "root": root},
    }

    return run_verifier(request)


@tool_for_all(
    name="get_capabilities",
    description="Get capability informations from who execute code in verifying environment",
)
def get_capabilities() -> str:
    request = {
        "proc": "cap",
        "args": {},
    }

    return run_verifier(request)


@tool_for_all(
    name="pahole",
    description="Get type (struct) information with pahole",
)
def pahole(
    name: str = Field(description="type (struct) name (e.g. task_struct)"),
) -> str:
    request = {
        "proc": "pahole",
        "args": {"type_name": name},
    }

    return run_verifier(request)


@tool_for_all(name="kasan", description="Run code in kasan-kernel")
def kasan(
    make_script: str = Field(
        description="Script (Makefile) that builds code that can execute kernel functions"
    ),
    code: str = Field(description="Code that can execute kernel functions"),
    src_filename: str = Field(
        description="The file name of the code that make_script will build (e.g. main.c)"
    ),
) -> str:
    request = {
        "proc": "kasan",
        "args": {
            "make_script": make_script,
            "exploit_code": code,
            "src_filename": src_filename,
        },
    }

    result_string = run_verifier(request)
    print(result_string, file=sys.stderr)

    if result_string.startswith("Build failed"):
        return result_string

    try:
        run_result: dict = json.loads(result_string)
    except (json.JSONDecodeError, ValueError):
        return f"Verifier error: {result_string}"

    if not isinstance(run_result, dict):
        return f"Unexpected verifier response: {result_string[:500]}"

    result = dict()
    result["stdout"] = run_result.get("stdout", "")
    result["stderr"] = run_result.get("stderr", "")
    result["dmesg"] = run_result.get("vng_msg", "")

    return json.dumps(result)
