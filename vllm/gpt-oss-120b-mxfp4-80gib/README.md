# GPT-OSS-120B MXFP4 on vLLM 0.34.0, 80 GiB discrete Ampere (BF16 KV)

Measured through published Keystone 0.2.3 on a single NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e). Runs the full native MXFP4 checkpoint with BF16 (`auto`) KV cache at 131,072-token context and 8 concurrent streams (**73.8 GiB** peak sampled GPU VRAM; **5,584 MiB** free observed outside `bench/`), reaching **170 tok/s** single-stream median decode at 0.5k context and **576 tok/s** median aggregate at 8 concurrent streams while passing every serving contract check, **GSM8K 240/250 (96.0%)**, and **Tools-30 30/30 (100%)** with zero truncations.

| | |
|---|---|
| Hardware | 1x NVIDIA A100-SXM4-80GB (SM80 Ampere, compute capability 8.0, 80 GiB HBM2e), 98 GiB host RAM *(host inventory recorded outside `bench/`)*, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime/nvcc |
| Engine | vLLM 0.34.0 in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.22.2`, `oss-harmony 0.0.12`, `tiktoken 0.14.0`) |
| Model | [`openai/gpt-oss-120b`](https://huggingface.co/openai/gpt-oss-120b) at `b5c939de8f754692c1647ca79fbf85e8c1e70f8a`, native MXFP4 experts + BF16 attention/head (root index shards only, 65.3 GB) |
| KV cache | BF16 (`auto`) — **do not set `kv_cache_dtype: fp8` on SM80 Ampere**; 6 GiB grant reported **169,185 KV tokens** (1.29× full 131k context) in engine startup logs *(recorded outside `bench/`)* |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Why BF16 KV and explicit memory budget

- **SM80 Ampere requires BF16/auto KV cache:** Ampere (compute capability 8.0) lacks native FP8 tensor-core KV paths; omitting `kv_cache_dtype` keeps KV in native BF16 (`auto`) cleanly on vLLM 0.34.0.
- **Explicit `memory: {kv_cache: 6GiB, request: 72GiB, startup: 72GiB}`:** Under `keystone start standalone` on an 80 GB discrete card, Keystone's standalone free reserve yields a `73.6 GiB` managed device limit. In Keystone `0.2.3`, the default discrete-device request (`1.10 × weight_bytes + kv_cache`) plus the separate `1.25 GiB` device allowance charges `~74.09 GiB` for the pinned shards and `6 GiB` KV grant — above the `73.6 GiB` limit. Declaring `request: 72GiB` lowers the total device charge to `73.25 GiB` so the deployment admits cleanly (`startup: 72GiB` matches the first-start default for `request: 72GiB` and keeps the startup reservation pinned rather than letting Keystone `0.2.3` replace an omitted startup estimate with a measured peak on later starts; CUDA context and graph overhead are accounted for separately). During the benchmark, sampled used VRAM peaked at `75,569 MiB` (**73.80 GiB**), with `5,584 MiB` free observed via `nvidia-smi` outside `bench/`.
- **Source allow-list:** Pins the 15 root safetensors shards, index, tokenizer, chat template, and config files, excluding the unused `metal/` and `original/` copies.
- **`residency: restart_only`:** vLLM cannot restore gpt-oss attention weights after a deep park; restarting took 87 s warm *(operational timing recorded outside `bench/`)*.

## Prerequisites

Download the `o200k_base` tiktoken vocabulary once before registering vLLM (Keystone runs engines with a closed environment):

```bash
mkdir -p ~/tiktoken-encodings
curl -fsSL -o ~/tiktoken-encodings/o200k_base.tiktoken \
  https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken
echo "446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d  $HOME/tiktoken-encodings/o200k_base.tiktoken" | sha256sum -c -
```

## Run it

```bash
keystone engine add ~/vllm-0.34.0-venv --name vllm \
  --env TIKTOKEN_ENCODINGS_BASE=$HOME/tiktoken-encodings \
  --approve-option=--enable-prefix-caching
keystone deploy model --file deployment.yaml
keystone start deployment gpt-oss-120b-80gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"gpt-oss-120b-80gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0,"reasoning_effort":"low"}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` and `reasoning_effort: low`. Context rows report 3-request medians; concurrency aggregate rows report 3-round medians; per-stream decode and TTFT p50 report medians over all requests pooled across the 3 rounds. Ready times, free VRAM, and engine KV token capacity were recorded from deployment start timing, `nvidia-smi`, and vLLM startup logs outside the attached `bench/` files.

| | |
|---|---|
| Ready time, cold (incl. 65.3 GB download + verification; recorded outside `bench/`) | 539 s |
| Ready time, warm restart *(recorded outside `bench/`)* | 87 s |
| Decode median, 0.5k / 2k / 8k / 16k / 32k / 64k prompt (3 runs/point) | **170 / 163 / 147 / 132 / 109 / 80.5** tokens/s |
| Prompt processing median, 0.5k / 2k / 8k / 16k / 32k / 64k (3 runs/point) | 5,489 / 9,425 / 8,545 / 6,955 / 4,954 / 3,139 tokens/s |
| Time to first token median, 0.5k / 2k / 8k / 16k / 32k / 64k (3 runs/point) | 0.091 / 0.217 / 0.934 / 2.30 / 6.52 / 20.6 s |
| Concurrency aggregate median (1 / 2 / 4 / **8** streams, 3 rounds, 512 tok) | **166 / 266 / 404 / 576** tokens/s |
| Per-stream decode median, pooled across 3 rounds (1 / 2 / 4 / **8** streams) | 168 / 135 / 103 / **73.4** tokens/s |
| TTFT p50, pooled across 3 rounds (1 / 2 / 4 / 8 streams) | 0.050 / 0.072 / 0.096 / 0.141 s |
| Peak sampled used GPU memory (`bench/results.json`) | **73.8 GiB** (`75,569 MiB`); `5,584 MiB` free and `169,185` BF16 KV tokens observed outside `bench/` |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA A100-SXM4-80GB.

| Manifest | Thinking on | Low reasoning (`reasoning_effort: low`) | Tool call | JSON schema | Prefix cache TTFT (timing-based, cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (62 reasoning tok) | pass (11 reasoning tok) | pass | pass | pass (0.272 → 0.056 s, **4.88×** speedup; `cached_tokens: null`) | pass at 54,369 tokens (TTFT 15.3 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: openai`. Returned `finish_reason: tool_calls` with valid JSON arguments (`get_weather`, `{"city": "Lisbon", "unit": "celsius"}`).
- **Reasoning separation:** `reasoning_parser: openai_gptoss`. Reasoning arrives in `reasoning_content` with zero tag leakage into `content`. `gpt-oss` does not disable reasoning completely; `reasoning_effort: low` bounds reasoning to a short trace (`11` reasoning tokens vs. `62` at default effort).
- **Prefix caching:** `--enable-prefix-caching` passed the timing-based check, cutting turn-2 TTFT from `0.272 s` to `0.056 s` (**4.88×** speedup; vLLM returned `cached_tokens: null` in `usage` for this endpoint/format).

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, `reasoning_effort: low`, `max_tokens: 8192`) using the repo's pinned GSM8K-250 and Tools-30 suites:

- **GSM8K-250:** **240/250 (96.0%)**, **0 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
