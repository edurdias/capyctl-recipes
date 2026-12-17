# Qwen3.8-27B FP8 on vLLM 0.34.0, 48 GiB non-Blackwell Ada

Measured through published Keystone 0.2.3 on a single NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB GDDR6). Serves the official FP8 checkpoint (`Qwen/Qwen3.8-27B-FP8`) text-only at 65,536-token context with 8 GiB FP8 KV cache (**37.5 GiB** peak GPU VRAM, leaving **9.9 GiB** free on the 48 GB card), reaching **30.4 tok/s** single-stream decode (28.5 tok/s at 60k) and **226 tok/s** aggregate at 8 concurrent streams while passing all 6 serving contract checks, **GSM8K 243/250 (97.2%)**, and **Tools-30 30/30 (100%)**.

For faster decode and lower VRAM on 32–48 GiB Ada cards, see [Qwen3.8-27B AWQ-INT4 (32 GiB)](../qwen3.8-27b-awq-int4-32gib/) (`47.7` C1 / `341` C8 tok/s, `21.8 GiB` VRAM, GSM8K `244/250`).

| | |
|---|---|
| Hardware | 1x NVIDIA RTX 6000 Ada Generation (SM89 Ada, compute capability 8.9, 48 GiB GDDR6), 70 GiB host RAM *(recorded outside `bench/`)*, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime/nvcc |
| Engine | vLLM 0.34.0 in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.22.2`) |
| Model | [`Qwen/Qwen3.8-27B-FP8`](https://huggingface.co/Qwen/Qwen3.8-27B-FP8) at `c3a462cc3d38cf351f3b26cbd763469eeb74ef81` (blockwise FP8, 28.8 GiB) |
| KV cache | FP8 (`kv_cache_dtype: fp8`); 8 GiB grant reported **242,868 KV tokens** (3.71× full 65k context) in engine startup logs *(recorded outside `bench/`)* |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Run it

```bash
keystone engine add ~/vllm-0.34.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--mamba-ssm-cache-dtype
keystone deploy model --file deployment.yaml
keystone start deployment qwen3.8-27b-fp8-48gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen3.8-27b-fp8-48gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0`. Ready times, free VRAM, and engine KV token capacity were recorded outside the attached `bench/` files.

| | |
|---|---|
| Ready time, cold (incl. download + verification; recorded outside `bench/`) | 339 s |
| Ready time, warm restart *(recorded outside `bench/`)* | 62 s |
| Decode, 0.5k / 2k / 8k / 16k / 32k / 60k prompt | **30.4 / 30.3 / 30.1 / 29.8 / 29.3 / 28.5** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 32k / 60k | 2,223 / 2,272 / 2,258 / 2,183 / 2,061 / 1,879 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 32k / 60k | 0.220 / 0.890 / 3.54 / 7.34 / 15.7 / 32.3 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **30.2 / 58.5 / 115 / 226** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 30.4 / 29.6 / 29.1 / **28.8** tokens/s |
| TTFT p50 (1 / 2 / 4 / 8 streams) | 0.107 / 0.210 / 0.243 / 0.406 s |
| Peak sampled GPU memory (`bench/results.json`) | **37.5 GiB** (`38,408 MiB`); `10,104 MiB` free and `242,868` FP8 KV tokens observed outside `bench/` |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA RTX 6000 Ada Generation.

| Manifest | Thinking on | Thinking off (`enable_thinking: false`) | Tool call | JSON schema | Prefix cache TTFT (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | pass (0.992 → 0.325 s, **3.05×** speedup) | pass at 55,648 tokens (TTFT 27.5 s) | [JSON](bench/contract/deployment.json) |

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, default thinking, `max_tokens: 8192`) using the repo's pinned GSM8K-250 and Tools-30 suites:

- **GSM8K-250:** **243/250 (97.2%)**, **3 truncated** (counted wrong), **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
