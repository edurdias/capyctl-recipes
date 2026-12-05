#!/usr/bin/env bash
# Foreground loopback server. --no-drafts changes only that engine argument.
set -euo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=setup.sh
source "$HERE/setup.sh"
PORT=8000
NO_DRAFTS=0
GRAMMAR=0
while (($#)); do
    case "$1" in
        --root) [[ $# -ge 2 ]] || { echo '--root needs a directory' >&2; exit 2; }; ROOT=$2; shift 2 ;;
        --port) [[ $# -ge 2 ]] || { echo '--port needs a number' >&2; exit 2; }; PORT=$2; shift 2 ;;
        --no-drafts) NO_DRAFTS=1; shift ;;
        --grammar) GRAMMAR=1; shift ;;
        --help|-h) echo 'Usage: ./serve.sh [--root DIR] [--port PORT] [--no-drafts] [--grammar]'; exit 0 ;;
        *) printf 'Unknown argument: %s\n' "$1" >&2; exit 2 ;;
    esac
done
if [[ ! "$PORT" =~ ^[0-9]{1,5}$ ]] || ((10#$PORT < 1 || 10#$PORT > 65535)); then
    echo '--port must be in 1..65535' >&2
    exit 2
fi
ROOT=$(cd -- "$ROOT" && pwd)
mapfile -t PINS < <(python3 - "$MANIFEST" <<'PY'
import json
from pathlib import Path
import sys
m = json.loads(Path(sys.argv[1]).read_text())
print(m['release']['binary_sha256'])
print(m['models']['drafter']['revision'])
PY
)
verify_file "$ROOT/release/bin/tensorfold-native" "${PINS[0]}"
model_layout check
if ((GRAMMAR)); then
    verify_file "$ROOT/grammar/lib/libtfgrammar.so" "$(cat -- "$ROOT/grammar/lib/libtfgrammar.so.sha256")"
    export LD_LIBRARY_PATH="$ROOT/grammar/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
export TF_FLASHNEXT_CHUNK_SOLO=16384
ARGS=(serve "$ROOT/models/serve" --host 127.0.0.1 --port "$PORT"
    --context 65536 --prompt-cache-gib 0
    --drafter "$ROOT/models/drafter-${PINS[1]}")
if ((NO_DRAFTS)); then ARGS+=(--no-drafts); fi
cd -- "$ROOT"
exec "$ROOT/release/bin/tensorfold-native" "${ARGS[@]}"
