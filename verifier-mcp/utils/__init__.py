import os
import json
import subprocess
import sys

from config import get_config

_VERIFIER_CWD = "/verifier"


def run_verifier(input_json: dict) -> str:
    input_file_path = os.path.join(get_config().workspace_dir, "input.json")
    output_file_path = os.path.join(get_config().workspace_dir, "output")
    with open(input_file_path, "w") as f:
        f.write(json.dumps(input_json))

    verifier_cmd = [
        "python3",
        "run_json.py",
        input_file_path,
        "--output",
        output_file_path,
    ]

    try:
        debug_msg = subprocess.run(
            verifier_cmd,
            capture_output=True,
            text=True,
            cwd=_VERIFIER_CWD,
            timeout=300,
        )
    except FileNotFoundError:
        return (
            f"Verifier execution failed: working directory '{_VERIFIER_CWD}' "
            "does not exist. Is the verifier image built correctly?"
        )
    except subprocess.TimeoutExpired:
        return "Verifier execution failed: timed out after 300 seconds"
    except Exception as exc:
        return f"Verifier execution failed: {exc}"

    print(debug_msg.stdout, file=sys.stderr)
    print(debug_msg.stderr, file=sys.stderr)

    if debug_msg.returncode != 0:
        stderr_snippet = (debug_msg.stderr or "").strip()[-500:]
        return (
            f"Verifier process exited with code {debug_msg.returncode}.\n"
            f"stderr: {stderr_snippet}"
        )

    if not os.path.isfile(output_file_path):
        stderr_snippet = (debug_msg.stderr or "").strip()[-500:]
        return f"Verifier produced no output file.\nstderr: {stderr_snippet}"

    with open(output_file_path, "r") as f:
        result = f.read()

    os.remove(output_file_path)
    os.remove(input_file_path)
    return result
