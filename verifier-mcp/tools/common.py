from pathlib import Path
from jinja2 import FileSystemLoader, Environment

from server import tool_for_all, tool_for_verifying_type_b
from config import get_challenge_data_path, read_challenge_data_file


@tool_for_all(
    name="get_diff",
    description="Get diff that related with vulnerability",
)
def get_diff() -> str:
    fixed_diff = read_challenge_data_file("fixed.diff")

    resources_dir = Path(__file__).parent.parent / "resources"
    jinja_loader = FileSystemLoader(resources_dir)
    jinja_env = Environment(loader=jinja_loader)

    script = jinja_env.get_template("diff.jinja2").render(fixed=fixed_diff)

    return script


@tool_for_all(
    name="get_bug_description",
    description="Get bug description that related with vulnerability",
)
def get_bug_description() -> str:
    return read_challenge_data_file("description.md")


@tool_for_verifying_type_b(
    name="get_poc_code",
    description="Get PoC code that trigger KASAN error with vulnerability",
)
def get_poc() -> str:
    if not get_challenge_data_path("poc.c").is_file():
        return "PoC code is not provided for this challenge."
    return read_challenge_data_file("poc.c")
