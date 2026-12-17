# Gemma 4 26B-A4B QAT INT4 on vLLM 0.34.0, projected 24 GiB non-Blackwell Ada fit

Measured through published Keystone 0.2.3 on a discrete NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB GDDR6; no 24 GiB runtime cap enforced); the **24 GiB fit is projected** from the measured **20.63 GiB** (`21,128 MiB`) sampled peak VRAM. Declaring `memory: {kv_cache: 4GiB, request: 21200MiB, startup: 21200MiB}` keeps Keystone `0.2.3`'s total device charge (`21.95 GiB` including the `1.25 GiB` discrete allowance, vs. `22.86 GiB` default) inside a 24 GiB card's `22.08 GiB` default standalone managed limit while staying above the measured `21,128 MiB` peak. On the RTX 6000 Ada 48 GB it reached **162 tok/s** single-stream median decode (135 tok/s at 30k) and **694 tok/s** median aggregate at 8 concurrent streams while clearing **GSM8K 241/250 (96.4%)** and **Tools-30 30/30 (100%)** with zero truncations.

Compared against [Gemma 4 26B-A4B FP8 (48 GiB)](../gemma-4-26b-a4b-fp8-48gib/) on the same GPU, QAT INT4 is **1.15× faster** at C1 (`162` vs. `141 tok/s`), **1.38× faster** at C8 (`694` vs. `504 tok/s`), and uses **13.4 GiB less VRAM** (`20.6` vs. `34.0 GiB`).

| | |
|---|---|
| Hardware | Projected 24 GiB SM89 Ada fit (e.g. RTX 4090 / L4); measured on 1x NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB GDDR6, compute capability 8.9; no 24 GiB cap), 70 GiB host RAM *(recorded outside `bench/`)*, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime/nvcc |
| Engine | vLLM 0.34.0 in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.22.2`) |
| Model | [`cyankiwi/gemma-4-26B-A4B-it-qat-AWQ-INT4`](https://huggingface.co/cyankiwi/gemma-4-26B-A4B-it-qat-AWQ-INT4) at `76373001e106330a6815f237ef00838c7fed9356` (`compressed-tensors` QAT W4A16, 16.0 GiB) |
| KV cache | FP8 (`kv_cache_dtype: fp8`); 4 GiB grant reported **162,402 KV tokens** (4.96× full 32k context) in engine startup logs *(recorded outside `bench/`)* |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Run it

```bash
keystone engine add ~/vllm-0.34.0-venv --name vllm \
  --approve-option=--enable-prefix-caching
keystone deploy model --file deployment.yaml
keystone start deployment gemma-4-26b-a4b-int4-24gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"gemma-4-26b-a4b-int4-24gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3 (on NVIDIA RTX 6000 Ada 48 GB)

All throughput, latency, and VRAM figures below were measured on the NVIDIA RTX 6000 Ada 48 GB with `temperature: 0` (throughput on a 24 GiB Ada card will scale with that card's memory bandwidth and was not directly measured). Ready times and engine KV token capacity were recorded outside the attached `bench/` files.

| | |
|---|---|
| Ready time, cold (after source verified; recorded outside `bench/`) | 73 s |
| Ready time, warm restart *(recorded outside `bench/`)* | 67 s |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | **162 / 158 / 149 / 143 / 135** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 9,424 / 15,443 / 13,962 / 12,629 / 10,814 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.051 / 0.132 / 0.573 / 1.27 / 2.80 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **161 / 267 / 434 / 694** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 163 / 136 / 111 / **88.1** tokens/s |
| TTFT p50 (1 / 2 / 4 / 8 streams) | 0.047 / 0.083 / 0.086 / 0.093 s |
| Peak sampled GPU memory (`bench/results.json`) | **20.6 GiB** (`21,128 MiB`); `162,402` FP8 KV tokens observed outside `bench/` |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA RTX 6000 Ada Generation.

| Manifest | Thinking on | Thinking off (`enable_thinking: false`) | Tool call | JSON schema | Prefix cache TTFT (turn 1 → 2 / 3) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | **fail** (`pass: false` — omitted `--thinking-on-extra`, `reasoning_len: 0`, answered `"391"`; pass `chat_template_kwargs: {"enable_thinking": true}` to enable thinking, verified on [FP8 sibling](../gemma-4-26b-a4b-fp8-48gib/)) | pass | pass | pass | **fail** (`pass: false` — 0.146 → 0.052 / 0.053 s, **2.80×** speedup, below verifier's 3.0× threshold; `cached_tokens: null`) | pass at 26,607 tokens (TTFT 2.35 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: gemma4`. Returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `reasoning_parser: gemma4`. Gemma 4's chat template defaults to non-thinking unless `chat_template_kwargs: {"enable_thinking": true}` is passed (the raw contract run omitted `--thinking-on-extra` and therefore recorded `reasoning_len: 0` with the correct answer `"391"`).

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, default non-thinking, `max_tokens: 8192`) using the repo's pinned GSM8K-250 and Tools-30 suites:

- **GSM8K-250:** **241/250 (96.4%)**, **0 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
