# Qwen3.6-35B-A3B Shardio Labs NVFP4 on GB10

**Use the DeltaNet-only checkpoint with DFlash2 block 8 on vLLM 0.34.0.** Re-verified through Keystone 0.2.3 on vLLM 0.34.0 with `tool_call_parser: qwen3_coder`, `reasoning_parser: qwen3`, and DFlash2 prefix caching enabled (**99.56%** cached prompt hit rate on multi-turn prefixes). It beats the published GB10 recipes tested in the [comparison](../../comparisons/qwen3.6-35b-a3b-builds-gb10/), not every tuning alternative.

| Item | Pinned setup |
|---|---|
| Hardware | One NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, NVIDIA driver 580.173.02, CUDA 13.0, kernel `6.17.0-1031-nvidia` |
| Engine / controller | vLLM 0.34.0 (torch 2.14.0+cu130, transformers 5.22.2) / Keystone 0.2.3 |
| Weights | [`shardiolabs/Qwen3.6-35B-A3B-NVFP4`](https://huggingface.co/shardiolabs/Qwen3.6-35B-A3B-NVFP4) at `cb64dfd952ed32865b3a7420d02d730522f498d8` |
| Drafter | [`incoai/Qwen3.6-35B-A3B-DFlash2`](https://huggingface.co/incoai/Qwen3.6-35B-A3B-DFlash2) at `51ef7b6923ad6c14cb1bb41c37a9041446496ab6`, block 8 (seven speculative tokens plus bonus) |
| Context / cache | 262,144 tokens, 24 GiB FP8 KV, 8 running requests; prefix caching on; LMCache off |
| Residency | Restart-only; parking/waking not qualified |
| Measured | 2026-12-11 (vLLM 0.34.0 refresh through Keystone 0.2.3) |

NVIDIA's experts and head stay NVFP4; DeltaNet `in_proj_qkv`, `in_proj_z` and `out_proj` become searched W4A16 NVFP4. Full attention stays NVIDIA's FP8. MTP, routers, small projections, norms and vision are retained. This changes projection weights, not DeltaNet recurrent arithmetic. See the [model card](convert/MODEL_CARD.md) for conversion, logical bytes/token, license, plain-vLLM command and limitations.

## Start it

Install [Keystone](https://github.com/shardiolabs/keystone) 0.2.3 and vLLM 0.34.0 in an environment suitable for GB10. Register that environment and start the controller:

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
keystone start deployment qwen3.6-35b-a3b-keystone-vllm --wait
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen3.6-35b-a3b-keystone-vllm","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"temperature":0,"max_tokens":512}' <<< "Authorization: Bearer $KEY"
```

The deployment pins both the target weights and the DFlash2 drafter (`model.source` + `model.draft`) and explicitly lists runtime files, excluding conversion provenance. The shipped YAML validated offline on both Keystone `0.2.0-rc.2` and `0.2.3`; the qualification run materialized `model.draft` from Hugging Face through Keystone and used a hash-verified local copy of the pinned target commit (`cb64dfd952ed32865b3a7420d02d730522f498d8`), changing no engine settings.

## Measured through Keystone 0.2.3 (vLLM 0.34.0)

| Measurement | vLLM 0.34.0 (Keystone 0.2.3) | Prior vLLM 0.32.0 (Keystone 0.1.12) |
|---|---:|---:|
| Aggregate tokens/s, 1 / 2 / 4 / **8** streams | **136 / 199 / 250 / 341** | 129.7 / 192.1 / 252.0 / 328.4 |
| Per-stream decode, 1 / 2 / 4 / 8 streams (tok/s) | 139 / 102 / 69.2 / 47.8 | — |
| Short TTFT p50, 1 / 2 / 4 / 8 streams (s) | 0.084 / 0.136 / 0.197 / 0.270 | 0.087 / 0.141 / 0.202 / 0.269 |
| Context decode, 0.5k / 2k / 8k / 16k / 32k (tok/s) | **145 / 123 / 138 / 128 / 125** | 133.1 (8k) / 137.6 (32k) |
| Context prompt processing, 0.5k / 2k / 8k / 16k / 32k (tok/s) | 2,942 / 5,771 / 7,138 / 6,863 / 6,006 | — |
| Context TTFT, 0.5k / 2k / 8k / 16k / 32k (s) | 0.173 / 0.350 / 1.13 / 2.35 / 5.38 | 1.171 (8k) / 5.523 (32k) |
| Mean accepted length across sweep (incl. bonus) | **3.95** (24,988 accepted / 8,470 drafts) | 3.51–4.23 |
| Ready time, warm restart *(recorded outside `bench/`)* | **65.50 s** | — |
| Engine GPU memory (`VLLM::EngineCore`, ready / post-bench; recorded outside `bench/`) | 48,416 / 49,414 MiB (47.3–48.3 GiB) | — |
| Peak sampled unified memory in use (`MemTotal - MemAvailable`, `bench/results.json`) | 62.0 GiB | 54.02 GiB delta |
| GSM8K-250 / Tools-30 | **230/250** (92.0%, 15 trunc at 8k cap; 230/235 = 97.9% finished) / **30/30** | 234/250 (10 trunc at 32k cap) / 30/30 |

Full `shardiolabs-bench 0.3.1` output (2 runs per context point, 128 output tokens; 3 rounds at 1, 2, 4, and 8 streams, 512 output tokens, `temperature: 0`, thinking on): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length](bench/charts/context-decode_tps.png)

![Aggregate throughput across 1 to 8 concurrent streams](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 on vLLM 0.34.0 with [verify_chat_contract.py](../../tools/chat-contract/) and vLLM's `/metrics` prefix-cache counters:

| Check | Result | Detail | Raw |
|---|---|---|---|
| Thinking on | **pass** | `content: "391"`, `reasoning_len: 556`, zero tag leaks | [contract.json](bench/contract/contract.json) |
| Thinking off (`enable_thinking: false`) | **pass** | `content: "399"`, `reasoning_len: 0`, zero tag leaks | [contract.json](bench/contract/contract.json) |
| Tool call (`qwen3_coder`) | **pass** | `get_weather({"city":"Lisbon","unit":"celsius"})`, `finish_reason: tool_calls` (with `max_tokens: 2048` when thinking is on; default `512` cap truncated the reasoning trace) | [contract-extra.json](bench/contract/contract-extra.json) |
| JSON schema (`response_format`) | **pass** | Exact strict schema match (`name`, `score`, `tags`) | [contract.json](bench/contract/contract.json) |
| DFlash2 prefix caching | **pass** | **99.56%** cached hit rate (`5,696 / 5,721` tokens on turn 2 via vLLM `/metrics`, latency `0.868 → 0.139 s`); **3.99×** streaming TTFT speedup (`0.486 → 0.122 → 0.086 s`) | [contract-extra.json](bench/contract/contract-extra.json) |
| Long-context retrieval (32k) | **pass** | Exact needle `ORBIT-9481-COBALT` at 31,798 tokens (TTFT `5.334 s`) | [contract.json](bench/contract/contract.json) |

## Accuracy

Run through Keystone 0.2.3 on vLLM 0.34.0 (`temperature: 0`, 8 concurrent streams, thinking on) using the repo's [scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250 (`max_tokens: 8192`):** **230/250 (92.0%)**, 15 truncated at the 8,192-token cap (230/235 = **97.9%** on completed responses), 0 HTTP errors ([bench/gsm8k.json](bench/gsm8k.json)). Prior full-cap (32,768) qualification on the same checkpoint scored 234/250 (10 truncated) and 159/164 HumanEval.
- **Tools-30 (`max_tokens: 4096`):** **30/30 (100%)**, 30/30 valid JSON, 30/30 right function, 30/30 required args present, 0 HTTP errors ([bench/tools.json](bench/tools.json)).

Long-context retrieval (60/60 observations, 180/180 codes up to 220k) and strict copy (100/100) from the original checkpoint qualification are retained in [full evidence and all competing rows](../../comparisons/qwen3.6-35b-a3b-builds-gb10/README.md).

## Limits and operator notes

Only GB10 was measured. Vision/multimodal quality and other hardware are unqualified. Cold initialization with empty kernel caches took 911 s (including checkpoint digest measurement, Triton/FlashInfer compilation, and CUDA graph capture); warm restart after `keystone stop deployment` took **65.50 s** and cleanly released all GPU memory (`nvidia-smi` empty). No parking/waking qualification is claimed.

Apache-2.0 derivative of Qwen's model and NVIDIA's build. Retain upstream notices; this independent conversion implies no upstream endorsement.
