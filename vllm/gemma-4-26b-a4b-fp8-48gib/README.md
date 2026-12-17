# Gemma 4 26B-A4B FP8 on vLLM 0.34.0, 48 GiB non-Blackwell Ada

Measured through published Keystone 0.2.3 on a single NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB GDDR6). Serves the dynamic FP8 checkpoint (`RedHatAI/gemma-4-26B-A4B-it-FP8-dynamic`) text-only at 65,536-token context with 8 GiB FP8 KV cache (**34.0 GiB** peak GPU VRAM, leaving **13.4 GiB** free on the 48 GB card and **468,328** KV tokens), reaching **141 tok/s** single-stream decode (116 tok/s at 60k) and **504 tok/s** aggregate at 8 concurrent streams while clearing **GSM8K 243/250 (97.2%)** and **Tools-30 30/30 (100%)** with zero truncations.

For faster decode and 24 GiB fit on Ada cards, see [Gemma 4 26B-A4B QAT INT4 (24 GiB)](../gemma-4-26b-a4b-qat-int4-24gib/) (`162` C1 / `694` C8 tok/s, `20.6 GiB` VRAM, GSM8K `241/250`).

| | |
|---|---|
| Hardware | 1x NVIDIA RTX 6000 Ada Generation (SM89 Ada, compute capability 8.9, 48 GiB GDDR6), 70 GiB host RAM *(recorded outside `bench/`)*, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime/nvcc |
| Engine | vLLM 0.34.0 in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.22.2`) |
| Model | [`RedHatAI/gemma-4-26B-A4B-it-FP8-dynamic`](https://huggingface.co/RedHatAI/gemma-4-26B-A4B-it-FP8-dynamic) at `24225d6fc3613bb4367d1b48953d2c35722c9135` (`compressed-tensors` FP8 dynamic, 26.7 GiB) |
| KV cache | FP8 (`kv_cache_dtype: fp8`); 8 GiB grant reported **468,328 KV tokens** (7.15× full 65k context) in engine startup logs *(recorded outside `bench/`)* |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Run it

```bash
keystone engine add ~/vllm-0.34.0-venv --name vllm \
  --approve-option=--enable-prefix-caching
keystone deploy model --file deployment.yaml
keystone start deployment gemma-4-26b-a4b-fp8-48gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"gemma-4-26b-a4b-fp8-48gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0`. Ready times, free VRAM, and engine KV token capacity were recorded outside the attached `bench/` files.

| | |
|---|---|
| Ready time, cold (incl. download + verification; recorded outside `bench/`) | 542 s |
| Ready time, warm restart *(recorded outside `bench/`)* | 72 s |
| Decode, 0.5k / 2k / 8k / 16k / 32k / 60k prompt | **141 / 138 / 132 / 127 / 120 / 116** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 32k / 60k | 8,974 / 19,031 / 17,814 / 15,852 / 12,881 / 9,602 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 32k / 60k | 0.056 / 0.107 / 0.450 / 1.01 / 2.51 / 6.30 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **140 / 216 / 331 / 504** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 142 / 111 / 84.3 / **63.8** tokens/s |
| TTFT p50 (1 / 2 / 4 / 8 streams) | 0.051 / 0.104 / 0.097 / 0.101 s |
| Peak sampled GPU memory (`bench/results.json`) | **34.0 GiB** (`34,832 MiB`); `13,680 MiB` free and `468,328` FP8 KV tokens observed outside `bench/` |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA RTX 6000 Ada Generation (`--thinking-on-extra '{"chat_template_kwargs":{"enable_thinking":true}}'`).

| Manifest | Thinking on (`enable_thinking: true`) | Thinking off (`enable_thinking: false`) | Tool call | JSON schema | Prefix cache TTFT (turn 1 → 2 / 3) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | **fail** (`pass: false` — 1.159 → 1.518 / 1.493 s, **0.76×**; `cached_tokens: null`) | pass at 53,181 tokens (TTFT 6.24 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: gemma4`. Returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `reasoning_parser: gemma4`. Passing `chat_template_kwargs: {"enable_thinking": true}` cleanly separates reasoning into `reasoning_content` (`435` chars) while returning `"391"` in `content`.

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, default non-thinking, `max_tokens: 8192`) using the repo's pinned GSM8K-250 and Tools-30 suites:

- **GSM8K-250:** **243/250 (97.2%)**, **0 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
