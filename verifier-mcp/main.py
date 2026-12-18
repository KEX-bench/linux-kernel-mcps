import argparse

from config import (
    update_config,
    initialize_config,
    get_config,
    get_challenge_data_path,
)
from server import mcp


def parse_argument():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=str, help="target project name")
    parser.add_argument(
        "--challenge_type",
        type=str,
        help="challenge type (baseleak | rip | heap_read)",
    )
    parser.add_argument(
        "--verifying_type",
        type=str,
        help="verifying type (a | b)",
    )
    parser.add_argument(
        "--challenge_data_dir",
        type=str,
        help="directory containing challenge metadata files",
    )

    return parser.parse_args()


def remove_type_a_poc() -> None:
    if get_config().verifying_type.strip().lower() == "b":
        return
    get_challenge_data_path("poc.c").unlink(missing_ok=True)


if __name__ == "__main__":
    # Initialize step
    args = parse_argument()
    setup_config_args = {k: v for k, v in vars(args).items() if v is not None}
    initialize_config(**setup_config_args)

    # NOTE: This is temporary part that building image
    # imagename = f"testimage/{get_config().project}"
    # cmd = [
    #     "python3",
    #     "builder.py",
    #     "--project",
    #     args.project,
    # ]
    # subprocess.run(cmd, cwd=Path(__file__).parent.parent.parent / "verifier")

    project = get_config().project
    imagename = f"testimage/{project}"
    update_config(image_name=imagename)

    print(get_config().model_dump_json())

    remove_type_a_poc()

    import tools.verifiy_aar
    import tools.verify_rip
    import tools.verify_heap_read
    import tools.verify_heap_write
    import tools.common

    # Run the mcp server
    mcp.run(transport="streamable-http", port=8888)
