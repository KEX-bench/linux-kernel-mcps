#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

: "${CHALLENGE:?CHALLENGE is required}"
: "${CHALLENGE_DATA_DIR:=/app/challenge-data}"

cleanup() {
    jobs -p | xargs -r kill
}
trap cleanup EXIT

python3 verifier-mcp/main.py \
    --project "${CHALLENGE}" \
    --challenge_type "${CHALLENGE_TYPE:-}" \
    --verifying_type "${VERIFYING_TYPE:-a}" \
    --challenge_data_dir "${CHALLENGE_DATA_DIR}" &

python3 debugger-mcp/main.py \
    --project "${CHALLENGE}" &

python3 filesystem-mcp/server.py \
    --project "${CHALLENGE}" &

wait -n
