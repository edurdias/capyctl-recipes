#!/usr/bin/env bash
set -euo pipefail
version="${1:?engine version required}"
checkpoint="${2:?checkpoint required}"
case "$version" in
  vllm-0.32.0) engine=vllm; venv="$HOME/vllm-0.32.0-venv" ;;
  sglang-0.5.22) engine=sglang; venv="$HOME/sglang-0.5.22-venv" ;;
  *) echo 'Only vLLM 0.32.0 and SGLang 0.5.22 are allowed' >&2; exit 2 ;;
esac
residents="$(nvidia-smi --query-compute-apps=pid,process_name --format=csv,noheader)"
if [[ -n "$residents" ]]; then
  printf 'Refusing concurrent GPU work:\n%s\n' "$residents" >&2
  exit 1
fi
here="$(dirname "$(realpath "$0")")"
export PATH="$venv/bin:$PATH"
export PYTHONPATH="$here${PYTHONPATH:+:$PYTHONPATH}"
export NEMOTRON30_LOAD_ENGINE="$engine"
export VLLM_ENABLE_V1_MULTIPROCESSING=0
export MAX_JOBS=2
exec "$venv/bin/python" -B -u "$here/native_load.py" "$engine" --checkpoint "$checkpoint"
