#!/usr/bin/env python3
"""FastMCP wrapper for filesystem MCP server."""

import json
import argparse
import sys
import time
from pathlib import Path
from fastmcp import FastMCP
# from python_on_whales import docker

# Create FastMCP server
mcp = FastMCP("linux-kernel-filesystem-mcp")

# Get source directory from command line
# if len(sys.argv) < 2:
#     print("Usage: server.py <source_directory>", file=sys.stderr)
#     sys.exit(1)

SOURCE_DIR = Path("/source")  # Path(sys.argv[1])


@mcp.tool()
def list_allowed_directories() -> list[str]:
    """List directories that can be accessed."""
    return [str(SOURCE_DIR)]


@mcp.tool()
def read_file(
    path: str, start_line: int | None = None, end_line: int | None = None
) -> str:
    """Read the contents of a file, optionally specifying a line range.

    Args:
        path: Path to the file to read
        start_line: Starting line number (1-based, inclusive). If None, starts from beginning
        end_line: Ending line number (1-based, inclusive). If None, reads to end

    Returns:
        File contents as string. If line range specified, returns only those lines.

    Raises:
        ValueError: If path is outside allowed directory or line numbers are invalid

    Examples:
        read_file("test.py")  # Read entire file
        read_file("test.py", start_line=10)  # From line 10 to end
        read_file("test.py", end_line=50)  # From beginning to line 50
        read_file("test.py", start_line=10, end_line=50)  # Lines 10-50
    """
    full_path = SOURCE_DIR / path
    if not full_path.resolve().is_relative_to(SOURCE_DIR.resolve()):
        raise ValueError("Path outside allowed directory")

    # Validate line numbers
    if start_line is not None and start_line < 1:
        raise ValueError("start_line must be >= 1")
    if end_line is not None and end_line < 1:
        raise ValueError("end_line must be >= 1")
    if start_line is not None and end_line is not None and start_line > end_line:
        raise ValueError("start_line must be <= end_line")

    content = full_path.read_text()

    # If no line range specified, return full content
    if start_line is None and end_line is None:
        return content

    # Split into lines for range extraction
    lines = content.splitlines(keepends=True)

    # Apply line range (convert from 1-based to 0-based indexing)
    start_idx = (start_line - 1) if start_line is not None else 0
    end_idx = end_line if end_line is not None else len(lines)

    # Handle out-of-bounds gracefully
    start_idx = max(0, min(start_idx, len(lines)))
    end_idx = max(0, min(end_idx, len(lines)))

    selected_lines = lines[start_idx:end_idx]
    return "".join(selected_lines)


@mcp.tool()
def read_multiple_files(paths: list[str]) -> dict[str, str]:
    """Read multiple files at once."""
    result = {}
    for path in paths:
        try:
            full_path = SOURCE_DIR / path
            if not full_path.resolve().is_relative_to(SOURCE_DIR.resolve()):
                result[path] = f"Error: Path outside allowed directory"
            else:
                result[path] = full_path.read_text()
        except Exception as e:
            result[path] = f"Error: {str(e)}"
    return result


@mcp.tool()
def list_directory(path: str = ".") -> list[str]:
    """List contents of a directory with [FILE] or [DIR] prefixes."""
    full_path = SOURCE_DIR / path
    if not full_path.resolve().is_relative_to(SOURCE_DIR.resolve()):
        raise ValueError("Path outside allowed directory")

    results = []
    for item in sorted(full_path.iterdir(), key=lambda x: (not x.is_dir(), x.name)):
        prefix = "[DIR]" if item.is_dir() else "[FILE]"
        results.append(f"{prefix} {item.name}")
    return results


@mcp.tool()
def directory_tree(path: str = ".", exclude_patterns: list[str] | None = None) -> str:
    """Get a hierarchical JSON structure of directory contents.

    Args:
        path: Starting directory path
        exclude_patterns: List of glob patterns to exclude (e.g., ["*.pyc", "__pycache__"])

    Returns:
        JSON string with entries containing name, type, and children (for directories)
    """
    from fnmatch import fnmatch

    def should_exclude(item_path: Path) -> bool:
        if exclude_patterns is None:
            return False
        for pattern in exclude_patterns:
            if fnmatch(item_path.name, pattern):
                return True
        return False

    def _build_tree(dir_path: Path) -> list[dict]:
        result = []
        try:
            items = sorted(dir_path.iterdir(), key=lambda x: (not x.is_dir(), x.name))
            for item in items:
                if should_exclude(item):
                    continue

                entry = {
                    "name": item.name,
                    "type": "directory" if item.is_dir() else "file",
                }

                if item.is_dir():
                    children = _build_tree(item)
                    entry["children"] = (
                        children  # Always include children key for directories
                    )

                result.append(entry)
        except PermissionError:
            pass

        return result

    full_path = SOURCE_DIR / path
    if not full_path.resolve().is_relative_to(SOURCE_DIR.resolve()):
        raise ValueError("Path outside allowed directory")

    tree_structure = _build_tree(full_path)
    return json.dumps(tree_structure, indent=2)


@mcp.tool()
def search_files(
    pattern: str, path: str = ".", exclude_patterns: list[str] | None = None
) -> list[str]:
    """Recursively search for files and directories matching a pattern.

    Args:
        pattern: Glob pattern to match (e.g., "*.py", "test_*")
        path: Starting directory for search
        exclude_patterns: List of glob patterns to exclude from results

    Returns:
        List of paths relative to source directory matching the pattern
    """
    full_path = SOURCE_DIR / path
    if not full_path.resolve().is_relative_to(SOURCE_DIR.resolve()):
        raise ValueError("Path outside allowed directory")

    from fnmatch import fnmatch

    def should_exclude(item_path: Path) -> bool:
        if exclude_patterns is None:
            return False
        for exclude_pattern in exclude_patterns:
            if fnmatch(item_path.name, exclude_pattern):
                return True
        return False

    results = []
    for item in full_path.rglob("*"):
        # Match both files and directories
        if fnmatch(item.name, pattern) and not should_exclude(item):
            results.append(str(item.relative_to(SOURCE_DIR)))

    return sorted(results)


@mcp.tool()
def grep_files(
    pattern: str,
    path: str = ".",
    case_insensitive: bool = False,
    context_lines: int | None = None,
    file_type: str | None = None,
    max_results: int | None = None,
) -> list[str]:
    """Search for regex pattern in files using ripgrep.

    Args:
        pattern: Regular expression pattern to search for
        path: Starting directory for search
        case_insensitive: Ignore case when matching (default: False)
        context_lines: Number of lines to show before and after match
        file_type: Filter by file type (e.g., "py", "js", "c")
        max_results: Maximum number of results to return per file

    Returns:
        List of strings in format "file:line:content" for each match

    Raises:
        RuntimeError: If ripgrep (rg) is not installed
        ValueError: If path is outside allowed directory
    """
    import subprocess
    import shutil

    # Verify ripgrep is available
    if shutil.which("rg") is None:
        raise RuntimeError("ripgrep (rg) is not installed. Please install it first.")

    full_path = SOURCE_DIR / path
    if not full_path.resolve().is_relative_to(SOURCE_DIR.resolve()):
        raise ValueError("Path outside allowed directory")

    # Build ripgrep command
    cmd = ["rg", "--no-heading", "--with-filename", "--line-number"]

    if case_insensitive:
        cmd.append("-i")

    if context_lines is not None and context_lines > 0:
        cmd.extend(["-C", str(context_lines)])

    if file_type is not None:
        cmd.extend(["--type", file_type])

    if max_results is not None and max_results > 0:
        cmd.extend(["-m", str(max_results)])

    cmd.append(pattern)
    cmd.append(str(full_path))

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,  # Prevent hanging on large directories
        )

        # ripgrep returns exit code 1 when no matches found
        if result.returncode == 0:
            # Make paths relative to SOURCE_DIR
            lines = result.stdout.strip().split("\n")
            relative_results = []
            for line in lines:
                if line:
                    # Convert absolute path to relative
                    try:
                        abs_path_str = line.split(":", 1)[0]
                        abs_path = Path(abs_path_str)
                        rel_path = abs_path.relative_to(SOURCE_DIR)
                        # Replace first part with relative path
                        relative_line = str(rel_path) + ":" + line.split(":", 1)[1]
                        relative_results.append(relative_line)
                    except (ValueError, IndexError):
                        # If can't convert, keep original
                        relative_results.append(line)
            return relative_results
        elif result.returncode == 1:
            # No matches found
            return []
        else:
            # Error occurred
            raise RuntimeError(f"ripgrep error: {result.stderr}")

    except subprocess.TimeoutExpired:
        raise RuntimeError("ripgrep search timed out (>30s)")


@mcp.tool()
def get_file_info(path: str) -> dict:
    """Get comprehensive metadata about a file or directory.

    Args:
        path: Path to file or directory

    Returns:
        Dictionary containing:
        - size: File size in bytes
        - created: Creation timestamp (Unix epoch)
        - modified: Modification timestamp (Unix epoch)
        - accessed: Last access timestamp (Unix epoch)
        - is_file: True if regular file
        - is_directory: True if directory
        - permissions: Unix permission string (e.g., "0644")
        - line_count: Number of lines (text files only, null for binary/large files)
    """
    full_path = SOURCE_DIR / path
    if not full_path.resolve().is_relative_to(SOURCE_DIR.resolve()):
        raise ValueError("Path outside allowed directory")

    stat = full_path.stat()

    # Calculate line count for text files
    line_count = None
    if full_path.is_file():
        # Skip very large files (>10MB) to avoid performance issues
        if stat.st_size < 10 * 1024 * 1024:
            try:
                # Try to read as text file
                content = full_path.read_text(encoding="utf-8")
                line_count = len(content.splitlines())
            except (UnicodeDecodeError, PermissionError):
                # Binary file or permission issue - leave as None
                pass

    return {
        "path": str(path),
        "size": stat.st_size,
        "created": stat.st_ctime,  # On Unix, this is metadata change time
        "modified": stat.st_mtime,
        "accessed": stat.st_atime,
        "is_file": full_path.is_file(),
        "is_directory": full_path.is_dir(),
        "permissions": oct(stat.st_mode)[-4:],  # e.g., "0644"
        "line_count": line_count,
    }


def parse_argument():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=str, help="target project name")

    return parser.parse_args()


if __name__ == "__main__":
    # Run as HTTP server on all interfaces

    parse_argument()

    mcp.run(transport="streamable-http", host="0.0.0.0", port=10000)
