# Qwen3.6-35B-A3B AWQ-4bit on vLLM 0.34.0, 32–48 GiB non-Blackwell Ada

Measured through published Keystone 0.2.3 on a discrete NVIDIA RTX 6000 Ada Generation (SM89). Serves the 4-bit AWQ (`group_size: 32`) checkpoint text-only with 2 GiB FP8 KV cache and BF16 DeltaNet state cache (**25.4 GiB** peak GPU VRAM — fits 32–48 GiB non-Blackwell GPUs, exceeds 24 GiB cards), reaching **150 tok/s** single-stream decode (143 tok/s at 30k) and **427 tok/s** aggregate at 4 concurrent streams while passing **Tools-30 30/30 (100%)** and **27.8k retrieval**.

For 48 GiB Ada cards, prefer [Qwen3.6-35B-A3B FP8 (48 GiB)](../qwen3.6-35b-a3b-fp8-48gib/) (`176` C1 / `589` C8 tok/s, 65k context).

| | |
|---|---|
| Hardware | Targets 32–48 GiB SM89+ Ada (exceeds 24 GiB); measured on 1x NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB GDDR6, compute capability 8.9), 70 GiB host RAM *(recorded outside `bench/`)*, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime/nvcc |
| Engine | vLLM 0.34.0 in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.22.2`) |
| Model | [`cyankiwi/Qwen3.6-35B-A3B-AWQ-4bit`](https://huggingface.co/cyankiwi/Qwen3.6-35B-A3B-AWQ-4bit) at `f1e8415c4f29508fe281da4e256df26573213bfd` (AWQ 4-bit `g32`, 23.3 GiB) |
| KV cache | FP8 (`kv_cache_dtype: fp8`); 2 GiB grant reported **170,039 KV tokens** (5.19× full 32k context) in engine startup logs *(recorded outside `bench/`)* |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Why 32 GiB (not 24 GiB)

Although the safetensors total `23.25 GiB` and `language_model_only: true` skips the vision encoder, loaded AWQ weights + 2 GiB FP8 KV cache + DeltaNet recurrent states + CUDA graphs peak at `26,014 MiB` (**25.4 GiB**). That exceeds 24 GiB cards and places this recipe in the **32–48 GiB** non-Blackwell tier.

## Run it

```bash
keystone engine add ~/vllm-0.34.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--mamba-ssm-cache-dtype
keystone deploy model --file deployment.yaml
keystone start deployment qwen3.6-35b-a3b-awq-32gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen3.6-35b-a3b-awq-32gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3 (on NVIDIA RTX 6000 Ada 48 GB)

All throughput, latency, and VRAM figures below were measured on the NVIDIA RTX 6000 Ada 48 GB with `temperature: 0`. Ready times and engine KV token capacity were recorded outside the attached `bench/` files.

| | |
|---|---|
| Ready time, cold (incl. download + verification; recorded outside `bench/`) | 315 s |
| Ready time, warm restart *(recorded outside `bench/`)* | 85 s |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | **150 / 150 / 149 / 145 / 143** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 5,134 / 10,350 / 13,143 / 13,313 / 12,184 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.101 / 0.196 / 0.620 / 1.20 / 2.48 s |
| Concurrency aggregate (1 / 2 / **4** streams, 512 tok) | **146 / 244 / 427** tokens/s |
| Per-stream decode (1 / 2 / **4** streams) | 150 / 127 / **111** tokens/s |
| TTFT p50 (1 / 2 / 4 streams) | 0.088 / 0.174 / 0.177 s |
| Peak sampled GPU memory (`bench/results.json`) | **25.4 GiB** (`26,014 MiB`); `170,039` FP8 KV tokens observed outside `bench/` |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA RTX 6000 Ada Generation.

| Manifest | Thinking on | Thinking off (`enable_thinking: false`) | Tool call | JSON schema | Prefix cache TTFT (turn 1 → 2 / 3) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | **fail** (`pass: false` — 0.283 → 0.108 / 0.108 s, **2.62×** speedup, below verifier's 3.0× threshold; `cached_tokens: null`) | pass at 27,838 tokens (TTFT 2.41 s) | [JSON](bench/contract/deployment.json) |

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, default thinking, `max_tokens: 8192`) using the repo's pinned GSM8K-250 and Tools-30 suites:

- **GSM8K-250:** **227/250 (90.8%)**, **20 truncated** at the 8,192-token cap (counted wrong under the strict truncation policy), **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
