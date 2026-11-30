#!/usr/bin/env bash
set -euo pipefail
residents="$(nvidia-smi --query-compute-apps=pid,process_name --format=csv,noheader)"
if [[ -n "$residents" ]]; then
  printf 'Refusing concurrent GPU work:\n%s\n' "$residents" >&2
  exit 1
fi
here="$(dirname "$(realpath "$0")")"
venv="$HOME/sglang-0.5.22-venv"
export PATH="$venv/bin:$PATH"
export MAX_JOBS=2
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
exec "$venv/bin/python" -B -u "$here/agreement.py" \
  --source "$HOME/models/nemotron35-30b-bf16-a9904d24bcc1" \
  --base "$HOME/models/nemotron35-30b-nvidia-bee7596271d1" \
  --results "$here/results" --prompts "$here/agreement-prompts.json" "$@"
