# Qwen3.6-35B-A3B FP8 on vLLM 0.34.0, 48 GiB non-Blackwell Ada

Measured through published Keystone 0.2.3 on a single NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB GDDR6). Serves the official FP8 checkpoint (`Qwen/Qwen3.6-35B-A3B-FP8`) text-only at 65,536-token context with 4 GiB FP8 KV cache (**38.8 GiB** peak GPU VRAM, leaving **8.56 GiB** free on the 48 GB card), reaching **176 tok/s** single-stream decode (158 tok/s at 60k) and **589 tok/s** aggregate at 8 concurrent streams, passing **Tools-30 30/30 (100%)** and **55.6k retrieval**.

For 32 GiB non-Blackwell cards, see [Qwen3.6-35B-A3B AWQ-4bit (32 GiB)](../qwen3.6-35b-a3b-awq-32gib/) (`25.4 GiB` peak VRAM).

| | |
|---|---|
| Hardware | 1x NVIDIA RTX 6000 Ada Generation (SM89 Ada, compute capability 8.9, 48 GiB GDDR6), 70 GiB host RAM *(recorded outside `bench/`)*, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime/nvcc |
| Engine | vLLM 0.34.0 in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.22.2`) |
| Model | [`Qwen/Qwen3.6-35B-A3B-FP8`](https://huggingface.co/Qwen/Qwen3.6-35B-A3B-FP8) at `c653bba46dfa06e9658dcc0b0dc87fe4685f14a2` (blockwise FP8, 34.9 GiB) |
| KV cache | FP8 (`kv_cache_dtype: fp8`); 4 GiB grant reported **376,587 KV tokens** (5.75× full 65k context) in engine startup logs *(recorded outside `bench/`)* |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Memory sizing note

Because the multimodal checkpoint totals `34.9 GiB` on disk, Keystone's default `weights × 1.10 + kv_cache + 1.25 GiB CUDA` estimate exceeds the 48 GB card's `44.15 GiB` derived budget at `kv_cache: 6GiB`. Setting `language_model_only: true` skips the vision encoder, and `memory: {kv_cache: 4GiB, request: 42GiB, startup: 42GiB}` admits cleanly with **38.8 GiB** peak VRAM (`8,770 MiB` free) and **376,587** FP8 KV tokens.

## Run it

```bash
keystone engine add ~/vllm-0.34.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--mamba-ssm-cache-dtype
keystone deploy model --file deployment.yaml
keystone start deployment qwen3.6-35b-a3b-fp8-48gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen3.6-35b-a3b-fp8-48gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0`. Ready times, free VRAM, and engine KV token capacity were recorded outside the attached `bench/` files.

| | |
|---|---|
| Ready time, cold (after source verified; recorded outside `bench/`) | 167 s |
| Ready time, warm restart *(recorded outside `bench/`)* | 72 s |
| Decode, 0.5k / 2k / 8k / 16k / 32k / 60k prompt | **176 / 175 / 173 / 170 / 165 / 158** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 32k / 60k | 4,674 / 9,921 / 10,484 / 11,106 / 11,696 / 10,306 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 32k / 60k | 0.107 / 0.205 / 0.763 / 1.45 / 2.77 / 5.86 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **169 / 254 / 406 / 589** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 175 / 135 / 106 / **75.9** tokens/s |
| TTFT p50 (1 / 2 / 4 / 8 streams) | 0.113 / 0.224 / 0.213 / 0.217 s |
| Peak sampled GPU memory (`bench/results.json`) | **38.8 GiB** (`39,742 MiB`); `8,770 MiB` free and `376,587` FP8 KV tokens observed outside `bench/` |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA RTX 6000 Ada Generation.

| Manifest | Thinking on | Thinking off (`enable_thinking: false`) | Tool call | JSON schema | Prefix cache TTFT (turn 1 → 2 / 3) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | **fail** (`pass: false` — 0.290 → 1.304 / 0.111 s; turn-2 spike gave 0.22×, turn-3 was 2.62×; `cached_tokens: null`) | pass at 55,648 tokens (TTFT 5.53 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: qwen3_coder`. Returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `reasoning_parser: qwen3`. Separates thinking into `reasoning_content` and disables cleanly with `enable_thinking: false`.

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, default thinking, `max_tokens: 8192`) using the repo's pinned GSM8K-250 and Tools-30 suites:

- **GSM8K-250:** **229/250 (91.6%)**, **17 truncated** at the 8,192-token cap (Qwen3.6's verbose default CoT exceeds 8k tokens on 17 items; counted wrong under the strict truncation policy), **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
