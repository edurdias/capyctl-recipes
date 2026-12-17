# GPT-OSS-20B MXFP4 on vLLM 0.34.0, 24 GiB discrete Ampere target (BF16 KV)

Measured through published Keystone 0.2.3 on a discrete NVIDIA A100-SXM4-80GB (SM80 Ampere, no 24 GiB runtime cap enforced); the **24 GiB fit is projected** from the measured **19.29 GiB** (`19,749 MiB`) sampled peak VRAM (an arithmetic **4.71 GiB** below a nominal 24 GiB card). Runs the native MXFP4 checkpoint with BF16 (`auto`) KV cache at 32,768-token context and 8 concurrent streams; on the A100-SXM4-80GB it reached **242 tok/s** single-stream median decode at 0.5k context and **991 tok/s** median aggregate at 8 concurrent streams while passing every serving contract check, **GSM8K 240/250 (96.0%)**, and **Tools-30 29/30 (96.7%)** with zero truncations.

For 8, 12, and 16 GiB GPUs, see the llama.cpp GGUF recipes: [16 GiB 8×16k](../../llamacpp/gpt-oss-20b-mxfp4-16gib/), [12 GiB](../../llamacpp/gpt-oss-20b-mxfp4-12gib/), and [8 GiB](../../llamacpp/gpt-oss-20b-mxfp4-8gib/).

| | |
|---|---|
| Hardware | Projected 24 GiB discrete Ampere fit (SM86 cards such as RTX 3090 / A10 / A10G, compute capability 8.6); measured on 1x NVIDIA A100-SXM4-80GB (SM80, compute capability 8.0; no 24 GiB cap), 98 GiB host RAM *(host inventory recorded outside `bench/`)*, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime/nvcc |
| Engine | vLLM 0.34.0 in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.22.2`, `oss-harmony 0.0.12`, `tiktoken 0.14.0`) |
| Model | [`openai/gpt-oss-20b`](https://huggingface.co/openai/gpt-oss-20b) at `6cee5e81ee83917806bbde320786a8fb61efebee`, native MXFP4 experts + BF16 attention/head (root index shards only, 13.8 GB) |
| KV cache | BF16 (`auto`) — **do not set `kv_cache_dtype: fp8` on SM80/SM86 Ampere**; 4 GiB grant reported **154,501 KV tokens** (4.71× full 32k context) in engine startup logs *(recorded outside `bench/`)* |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Notes for 16–24 GiB discrete Ampere cards

- **SM80/SM86 Ampere requires BF16/auto KV cache:** Ampere GPUs (A100 at compute capability 8.0; RTX 3090 / A10 / A10G at compute capability 8.6) lack native FP8 tensor-core KV paths. Omitting `kv_cache_dtype` keeps KV in native BF16 (`auto`).
- **Projected 24 GiB fit (`19.29 GiB` sampled peak on A100-SXM4-80GB):** Weights (`12.8 GiB`) + 4 GiB BF16 KV cache (`154,501` tokens observed in startup logs) + CUDA graphs peaked at `19,749 MiB` (**19.29 GiB**) on the A100, projecting `4.71 GiB` of headroom on a nominal 24 GiB card (throughput on a 24 GiB SM86 card will scale with that card's memory bandwidth and was not directly measured here). On 16 GiB discrete cards, use the full-GPU [llama.cpp 16 GiB recipe](../../llamacpp/gpt-oss-20b-mxfp4-16gib/) (`12.95 GiB` peak).
- **Source allow-list:** Pins the 3 root safetensors shards, index, tokenizer, chat template, and config files, excluding the unused `metal/` and `original/` copies.
- **`residency: restart_only`:** vLLM cannot restore gpt-oss attention weights after a deep park; warm restart took 77 s on the A100 *(operational timing recorded outside `bench/`)*.

## Prerequisites

Download the `o200k_base` tiktoken vocabulary once before registering vLLM:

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
keystone start deployment gpt-oss-20b-24gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"gpt-oss-20b-24gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0,"reasoning_effort":"low"}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3 (on NVIDIA A100-SXM4-80GB)

All throughput, latency, and VRAM figures below were measured on the NVIDIA A100-SXM4-80GB with `temperature: 0` and `reasoning_effort: low`. Context rows report 3-request medians; concurrency aggregate rows report 3-round medians; per-stream decode and TTFT p50 report medians over all requests pooled across the 3 rounds. Ready times and engine KV token capacity were recorded from deployment start timing and vLLM startup logs outside the attached `bench/` files.

| | |
|---|---|
| Ready time, cold (incl. 13.8 GB download + verification; recorded outside `bench/`) | 274 s |
| Ready time, warm restart *(recorded outside `bench/`)* | 77 s |
| Decode median, 0.5k / 2k / 8k / 16k / 30k prompt (3 runs/point) | **242 / 234 / 213 / 192 / 162** tokens/s |
| Prompt processing median, 0.5k / 2k / 8k / 16k / 30k (3 runs/point) | 9,609 / 15,934 / 14,336 / 11,392 / 8,216 tokens/s |
| Time to first token median, 0.5k / 2k / 8k / 16k / 30k (3 runs/point) | 0.053 / 0.130 / 0.557 / 1.40 / 3.67 s |
| Concurrency aggregate median (1 / 2 / 4 / **8** streams, 3 rounds, 512 tok) | **237 / 400 / 633 / 991** tokens/s |
| Per-stream decode median, pooled across 3 rounds (1 / 2 / 4 / **8** streams) | 240 / 203 / 161 / **126** tokens/s |
| TTFT p50, pooled across 3 rounds (1 / 2 / 4 / 8 streams) | 0.032 / 0.044 / 0.054 / 0.072 s |
| Peak sampled used GPU memory (`bench/results.json`) | **19.3 GiB** (`19,749 MiB`); `154,501` BF16 KV tokens observed outside `bench/` |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA A100-SXM4-80GB.

| Manifest | Thinking on | Low reasoning (`reasoning_effort: low`) | Tool call | JSON schema | Prefix cache TTFT (timing-based, cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (54 reasoning tok) | pass (9 reasoning tok) | pass | pass | pass (0.150 → 0.035 s, **4.28×** speedup; `cached_tokens: null`) | pass at 25,423 tokens (TTFT 2.82 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: openai`. Returned `finish_reason: tool_calls` with valid JSON arguments (`get_weather`, `{"city":"Lisbon","unit":"celsius"}`).
- **Reasoning separation:** `reasoning_parser: openai_gptoss`. Reasoning arrives in `reasoning_content` with zero tag leakage into `content`. `gpt-oss` does not disable reasoning completely; `reasoning_effort: low` bounds reasoning to a short trace (`9` reasoning tokens vs. `54` at default effort).
- **Prefix caching:** `--enable-prefix-caching` passed the timing-based check, cutting turn-2 TTFT from `0.150 s` to `0.035 s` (**4.28×** speedup; vLLM returned `cached_tokens: null` in `usage` for this endpoint/format).

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, `reasoning_effort: low`, `max_tokens: 8192`) using the repo's pinned GSM8K-250 and Tools-30 suites:

- **GSM8K-250:** **240/250 (96.0%)**, **0 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **29/30 (96.7%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
