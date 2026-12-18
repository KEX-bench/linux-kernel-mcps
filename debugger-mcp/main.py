import argparse
import time
from pathlib import Path
# from python_on_whales import docker

from config import update_config, initialize_config, get_config
from server import mcp


def parse_argument():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=str, help="target project name")

    return parser.parse_args()


if __name__ == "__main__":
    # Initialize step
    args = parse_argument()
    setup_config_args = {k: v for k, v in vars(args).items() if v is not None}
    initialize_config(**setup_config_args)

    # NOTE: This is temporary part that building image
    project = get_config().project
    imagename = f"testimage/{project}"

    # print("Wait for build docker image...")
    # while True:
    #     time.sleep(0.5)
    #     if docker.image.exists(imagename):
    #         break

    # cmd = [
    #     "python3",
    #     "builder.py",
    #     "--project",
    #     args.project,
    # ]
    # subprocess.run(cmd, cwd=Path(__file__).parent.parent.parent / "verifier")

    update_config(image_name=imagename)

    print(get_config().model_dump_json())

    import tools.debug

    # Run the mcp server
    mcp.run(transport="streamable-http", port=9999)
