# Qwen3.8-27B AWQ-INT4 on vLLM 0.34.0, 32 GiB+ non-Blackwell Ada

Measured through published Keystone 0.2.3 on a discrete NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB GDDR6; served as `qwen3.8-27b-int4-24gib` during the capture). Serves the 4-bit AWQ (`compressed-tensors` `pack-quantized`) checkpoint text-only with FP8 KV cache and BF16 DeltaNet state cache (**21.8 GiB** / `22,294 MiB` sampled peak GPU VRAM). Because Keystone `0.2.3`'s default discrete-device charge for this checkpoint + 2 GiB KV + 1.25 GiB allowance is **24.78 GiB** (above a 24 GiB card's `22.08 GiB` default standalone limit), this recipe targets **32 GiB+** discrete cards (fitting a 24 GiB card only if standalone reserve is lowered below default). On the RTX 6000 Ada 48 GB it reached **47.7 tok/s** single-stream median decode (45.3 tok/s at 30k) and **341 tok/s** median aggregate at 8 concurrent streams while passing all 6 serving contract checks, **GSM8K 244/250 (97.6%)**, and **Tools-30 30/30 (100%)**.

Compared against [Qwen3.8-27B FP8 (48 GiB)](../qwen3.8-27b-fp8-48gib/) on the same GPU, AWQ-INT4 is **1.57× faster** at C1 (`47.7` vs. `30.4 tok/s`), **1.51× faster** at C8 (`341` vs. `226 tok/s`), uses **15.7 GiB less VRAM**, and scores 1 point higher on GSM8K-250 (`244/250` vs. `243/250`).

| | |
|---|---|
| Hardware | Targets 32 GiB+ discrete SM89+ GPUs (default charge `24.78 GiB`); measured on 1x NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB GDDR6, compute capability 8.9), 70 GiB host RAM *(recorded outside `bench/`)*, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime/nvcc |
| Engine | vLLM 0.34.0 in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.22.2`) |
| Model | [`cyankiwi/Qwen3.8-27B-AWQ-INT4`](https://huggingface.co/cyankiwi/Qwen3.8-27B-AWQ-INT4) at `e3a700906e6a73ba4290b1873dc2ba8198527ab5` (`compressed-tensors` W4A16, 19.6 GiB) |
| KV cache | FP8 (`kv_cache_dtype: fp8`); 2 GiB grant reported **55,563 KV tokens** (1.70× full 32k context) in engine startup logs *(recorded outside `bench/`)* |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Run it

```bash
keystone engine add ~/vllm-0.34.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--mamba-ssm-cache-dtype
keystone deploy model --file deployment.yaml
keystone start deployment qwen3.8-27b-int4-32gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen3.8-27b-int4-32gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3 (on NVIDIA RTX 6000 Ada 48 GB)

All throughput, latency, and VRAM figures below were measured on the NVIDIA RTX 6000 Ada 48 GB with `temperature: 0`. Ready times and engine KV token capacity were recorded outside the attached `bench/` files.

| | |
|---|---|
| Ready time, cold (incl. download + verification; recorded outside `bench/`) | 399 s |
| Ready time, warm restart *(recorded outside `bench/`)* | 69 s |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | **47.7 / 47.6 / 46.9 / 46.3 / 45.3** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 2,783 / 2,804 / 2,713 / 2,584 / 2,401 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.175 / 0.728 / 2.96 / 6.22 / 12.6 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **47.3 / 89.6 / 175 / 341** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 47.6 / 45.5 / 44.5 / **43.8** tokens/s |
| TTFT p50 (1 / 2 / 4 / 8 streams) | 0.099 / 0.200 / 0.220 / 0.353 s |
| Peak sampled GPU memory (`bench/results.json`) | **21.8 GiB** (`22,294 MiB`); `55,563` FP8 KV tokens observed outside `bench/` |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA RTX 6000 Ada Generation.

| Manifest | Thinking on | Thinking off (`enable_thinking: false`) | Tool call | JSON schema | Prefix cache TTFT (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | pass (0.844 → 0.268 s, **3.15×** speedup) | pass at 27,838 tokens (TTFT 10.8 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: qwen3_coder`. Returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `reasoning_parser: qwen3`. Separates thinking into `reasoning_content` cleanly and disables it via `enable_thinking: false`.

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, default thinking, `max_tokens: 8192`) using the repo's pinned GSM8K-250 and Tools-30 suites:

- **GSM8K-250:** **244/250 (97.6%)**, **1 truncated** (counted wrong), **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
