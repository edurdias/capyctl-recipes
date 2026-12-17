# Qwen3.8-27B Shardio Labs NVFP4 on vLLM 0.34.0 with DFlash2 drafts, one GB10

Re-verified through Keystone 0.2.3 on vLLM 0.34.0 with pinned `model.draft` (no hardcoded local drafter path), `tool_call_parser: qwen3_coder`, `reasoning_parser: qwen3`, and DFlash2 prefix caching enabled (**93.9%** cached prompt hit rate on multi-turn prefixes).

| | |
|---|---|
| Hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, kernel `6.17.0-1031-nvidia`, NVIDIA driver 580.173.02, CUDA 13.0 |
| Engine | vLLM 0.34.0 in a venv (torch 2.14.0+cu130, transformers 5.22.2), Python 3.12 |
| Model | [`shardiolabs/Qwen3.8-27B-NVFP4`](https://huggingface.co/shardiolabs/Qwen3.8-27B-NVFP4) at `0ce7e69f126b6b6f6fd2058373d9f81ec360adee` (second revision: searched block scales), every large Linear in NVFP4, MTP head BF16, 17.5 GiB; made from [`Qwen/Qwen3.8-27B`](https://huggingface.co/Qwen/Qwen3.8-27B) by [`convert/`](convert/) |
| Drafter | [`z-lab/Qwen3.8-27B-DFlash2`](https://huggingface.co/z-lab/Qwen3.8-27B-DFlash2) at `50307d4c4cde6860d4eee73e2547cd786fe8e8a4`, 3.58 GiB (`model.draft`, block 8 / 7 speculative tokens) |
| Keystone | 0.2.3 release; `keystone start standalone`; `lmcache: off` |
| Measured | 2026-12-11 (vLLM 0.34.0 refresh through Keystone 0.2.3) |

This recipe decodes **39.0 tokens/s** per stream at C1 (**38.5** aggregate) and **178 tokens/s** aggregate at C8 (**25.2** tokens/s/stream) with a 32,768-token context, `16GiB` FP8 KV cache, and DFlash2 prefix caching enabled. The [comparison](../../comparisons/qwen3.8-27b-nvfp4-builds-gb10/) measures this checkpoint against NVIDIA's build, four other published builds, and the BF16 source, holds the settings sweep that chose this file, and compares the two revisions.

### The checkpoint

NVIDIA's NVFP4 build keeps the attention and Gated DeltaNet projections (208 tensors, 7.2 GB) in FP8. This checkpoint quantizes them to NVFP4 too, reducing decode weight reads from 17.61 GB to 14.45 GB per token; embeddings, DeltaNet gates and convolutions, norms, vision tower, and MTP head stay BF16. Built with NVIDIA Model Optimizer 0.47.0 ([`convert/`](convert/)) and per-block scale search ([`convert/requant_scales.py`](convert/requant_scales.py); 9.48% to 8.59% weight error). See [`convert/MODEL_CARD.md`](convert/MODEL_CARD.md) for conversion details and audit results.

### The settings

- **DFlash2 with 7 speculative tokens via `model.draft`:** Keystone pins and resolves `z-lab/Qwen3.8-27B-DFlash2@50307d4c4cde6860d4eee73e2547cd786fe8e8a4` directly without requiring a manual drafter path in `deployment.yaml`.
- **`--enable-prefix-caching` on vLLM 0.34.0:** DFlash2 prefix caching works cleanly (**93.9%** turn-2 cached hit rate in vLLM `/metrics`, latency dropping `1.844 → 0.472 s`).
- **`--mamba-ssm-cache-dtype bfloat16`:** Gated DeltaNet state cache in bf16 instead of float32.
- **`tool_call_parser: qwen3_coder` and `reasoning_parser: qwen3`:** structured tool calls and separated `reasoning_content`.
- **`kv_cache_dtype: fp8`** with a `16GiB` cache (`max_concurrent_requests: 8`, `context_length: 32768`, `language_model_only: true`, `lmcache: "off"`, `residency: restart_only`).

## Run it

Register vLLM 0.34.0 and start Keystone 0.2.3 standalone:

```bash
CUDA_HOME=/usr/local/cuda-13.0 keystone engine add /path/to/vllm-0.34.0-venv \
  --name vllm --approve-option=--speculative-config
keystone start standalone \
  --set host.resource_policy.memory.system.managed_limit=104GiB \
  --set host.resource_policy.memory.system.free_reserve=10GiB
```

In another terminal, from this directory:

```bash
keystone deploy model --file deployment.yaml
keystone start deployment qwen38-27b-keystone-nvfp4-vllm --wait
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen38-27b-keystone-nvfp4-vllm","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"temperature":0,"max_tokens":512}' <<< "Authorization: Bearer $KEY"
```

The shipped [`deployment.yaml`](deployment.yaml) pins both `model.source` (explicit runtime files) and `model.draft` on Hugging Face and validated offline on both Keystone `0.2.0-rc.2` and `0.2.3`. The qualification run below used hash-verified local copies of the pinned commits with no engine setting changes.

## Measured through Keystone 0.2.3 (vLLM 0.34.0)

| Measurement | vLLM 0.34.0 (Keystone 0.2.3) | Prior vLLM 0.32.0 (Keystone 0.1.10) |
|---|---:|---:|
| Ready, cold (first start + compile; recorded outside `bench/`) | 419.36 s | 252 s (warm kernel cache) |
| Ready, warm restart *(recorded outside `bench/`)* | **50.25 s** | 186 s |
| Aggregate tokens/s, 1 / 2 / 4 / **8** streams | **38.5 / 65.0 / 115 / 178** | 33.5 / 61.7 / 101.0 / 177.4 |
| Per-stream decode, 1 / 2 / 4 / 8 streams (tok/s) | **39.0 / 35.2 / 30.7 / 25.2** | 33.9 / 31.9 / 29.9 / 26.0 |
| Short TTFT p50, 1 / 2 / 4 / 8 streams (s) | **0.199 / 0.267 / 0.370 / 0.477** | 0.21 / 0.29 / 0.42 / 0.53 |
| Context decode, 0.5k / 2k / 8k / 16k / 30k (tok/s) | **62.4 / 35.8 / 39.4 / 36.6 / 34.2** | 80.4 / 41.3 / 42.1 / 34.0 / 37.1 (32k) |
| Context prompt processing, 0.5k / 2k / 8k / 16k / 30k (tok/s) | **1,877 / 2,962 / 3,351 / 3,102 / 2,709** | 1,252 / 2,583 / 2,900 / 2,724 / 2,381 |
| Context TTFT, 0.5k / 2k / 8k / 16k / 30k (s) | **0.262 / 0.686 / 2.41 / 5.20 / 11.1** | 0.40 / 0.78 / 2.75 / 5.92 / 13.6 (32k) |
| Mean accepted length across sweep (incl. bonus) | **3.25** (22,467 accepted / 9,975 drafts) | — |
| Engine GPU memory (`VLLM::EngineCore`, ready / post-bench; recorded outside `bench/`) | 39,182 / 39,572 MiB (38.3–38.6 GiB) | — |
| Peak sampled unified memory in use (`MemTotal - MemAvailable`, `bench/results.json`) | **51.2 GiB** | 51.6 GiB |
| GSM8K-250 / Tools-30 | **243/250 (97.2%)** / **29/30** | 235/250 (2k cap) / 30/30 |

Full `shardiolabs-bench 0.3.1` output (2 runs per context point, 128 output tokens; 3 rounds at 1, 2, 4, and 8 streams, 512 output tokens, `temperature: 0`, thinking on): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length](bench/charts/context-decode_tps.png)

![Aggregate throughput across 1 to 8 concurrent streams](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 on vLLM 0.34.0 with [verify_chat_contract.py](../../tools/chat-contract/) and vLLM's `/metrics` prefix-cache counters:

| Check | Result | Detail | Raw |
|---|---|---|---|
| Thinking on | **pass** | `content: "391"`, `reasoning_len: 94`, zero tag leaks | [contract.json](bench/contract/contract.json) |
| Thinking off (`enable_thinking: false`) | **pass** | `content: "399"`, `reasoning_len: 0`, zero tag leaks | [contract.json](bench/contract/contract.json) |
| Tool call (`qwen3_coder`) | **pass** | `get_weather({"city":"Lisbon","unit":"celsius"})`, `finish_reason: tool_calls` | [contract.json](bench/contract/contract.json) |
| JSON schema (`response_format`) | **pass** | Exact strict schema match (`name`, `score`, `tags`) | [contract.json](bench/contract/contract.json) |
| DFlash2 prefix caching | **pass via `/metrics`** *(standard probe `pass: false`)* | `/metrics` confirmed **93.9%** cached hit rate (`5,376 / 5,725` tokens on turn 2, latency `1.844 → 0.472 s`); standard verifier recorded `pass: false` because vLLM returned `cached_tokens: null` and streaming TTFT speedup `0.812 → 0.291 s` (`2.79×`) fell below its `3.0×` fallback threshold | [contract.json](bench/contract/contract.json) · [contract-extra.json](bench/contract/contract-extra.json) |
| Long-context retrieval (28k) | **pass** | Exact needle `ORBIT-9481-COBALT` at 27,838 tokens (TTFT `9.943 s`) | [contract.json](bench/contract/contract.json) |

## Accuracy

Run through Keystone 0.2.3 on vLLM 0.34.0 (`temperature: 0`, 8 concurrent streams, thinking on) using the repo's [scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250 (`max_tokens: 4096`):** **243/250 (97.2%)**, 2 truncated, 0 HTTP errors ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30 (`max_tokens: 2048`):** **29/30 (96.7%)**, 0 HTTP errors ([bench/tools.json](bench/tools.json); missed only `schedule_meeting`, where the model replied in plain text rather than calling the tool, with zero raw tool markup leaked).

### Higher concurrency (reference sweep)

This file serves up to 8 concurrent streams (`16GiB` KV). In the original higher-concurrency sweep ([comparison](../../comparisons/qwen3.8-27b-nvfp4-builds-gb10/), run 6 on vLLM 0.32.0), raising `max_concurrent_requests: 32` and `memory: {kv_cache: 32GiB}` scaled aggregate throughput to **389.7 tokens/s** at 32 streams (`13.9` tok/s/stream, `63.3 GiB` startup peak).
