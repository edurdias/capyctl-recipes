# Qwen4-35B-A3B NVFP4 + DFlash2 on SGLang

Measured through published Keystone 0.2.3 on a single NVIDIA GB10 (DGX Spark class).

| | |
|---|---|
| Hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, NVIDIA driver 580.173.02, CUDA 13.0 (`13.0.r13.0`), kernel `6.17.0-1031-nvidia` |
| Engine | SGLang `0.0.0.dev1+gb69214f35` (PR #55182, includes Qwen4 DFlash aux-hidden-state capture from PR #55681), torch `2.14.1+cu130`, FlashInfer `0.7.4`, transformers `5.19.0` |
| Model | [`RadixArk/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4) at `b5e5f103d0413640b83981af5b9cb932fd0e6d53` (experts NVFP4 + FP8 PLE table) |
| Drafter | [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) at `162f0a55c9d0649a91eaf7d4514df15f6c5c95c8` (754 MiB BF16) |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-aarch64.tar.gz`), standalone with `managed_limit=100GiB`, `free_reserve=10GiB`, `parked_limit=45GiB` |
| Measured | 2026-12-08 |

## Run it

Download the pinned DFlash2 drafter (Keystone does not download drafters):

```bash
hf download RadixArk/Qwen4-35B-A3B-Dflash2 \
  --revision 162f0a55c9d0649a91eaf7d4514df15f6c5c95c8 \
  --local-dir /home/me/drafters/Qwen4-35B-A3B-Dflash2
```

Start Keystone standalone with at least a `100GiB` managed limit (Keystone computes a `100.0 GiB` startup reservation for `memory: {request: 80GiB, kv_cache: 16GiB}`):

```bash
keystone start standalone \
  --set host.resource_policy.memory.system.managed_limit=100GiB \
  --set host.resource_policy.memory.system.free_reserve=10GiB \
  --set host.resource_policy.memory.system.parked_limit=45GiB
```

Register the SGLang venv with remote code enabled and the drafter directory approved, then deploy and start (update `--speculative-draft-model-path` in [deployment.yaml](deployment.yaml) to your local drafter path):

```bash
keystone engine add /home/me/sglang-qwen4-pr55182-venv \
  --allow-remote-code \
  --approve-option=--speculative-draft-model-path \
  --approve-path /home/me/drafters \
  --env MAX_JOBS=2
keystone deploy model --file deployment.yaml
keystone start deployment qwen4-35b-a3b-nvfp4 --wait
```

> [!NOTE]
> The benchmark run pointed `model:` at a local SHA256-verified snapshot of `RadixArk/Qwen4-35B-A3B-NVFP4@b5e5f103d0413640b83981af5b9cb932fd0e6d53` under `~/models` (identical bytes; Keystone counted `47,668,242,132` weight + drafter bytes). With empty FlashInfer caches and `MAX_JOBS=2`, the first launch timed out at `1800s` (`kernel_build_timeout`) right after finishing `fused_moe_120.so` and reaching 60% of CUDA graph capture; re-running `start deployment` reused `fused_moe_120.so`, compiled `cub_topk.cu`, and reached `ready` in `713 s`.

Smoke test through the Keystone endpoint:

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -sS http://127.0.0.1:8443/v1/chat/completions \
  -H @- -H "Content-Type: application/json" \
  -d '{"model":"qwen4-35b-a3b-nvfp4","temperature":0,"max_tokens":256,"messages":[{"role":"user","content":"What is 17 * 23? Answer with the number."}]}' <<< "Authorization: Bearer $KEY"
```

Returned `content: "391"` with separated `reasoning_content` (`149.1 tok/s`, `78.9 ms` TTFT). A tool-call smoke test (`get_weather`, `{"city": "Lisbon"}`) returned `finish_reason: tool_calls` (`84.5 tok/s`, `133.7 ms` TTFT).

## Measured through Keystone 0.2.3

| | |
|---|---|
| Ready (cached `fused_moe_120.so`, compiled `cub_topk.cu`) | 713 s (first cold launch hit the 1,800 s kernel build bound after linking `fused_moe_120.so`) |
| Keystone reservation / measured startup peak | 100.0 GiB declared startup / 79.59 GiB measured (`startup.measured.peak_bytes`) |
| Machine memory in use (`MemTotal - MemAvailable`) | 82.7–84.1 GiB peak across all context lengths and concurrencies |
| KV pool allocated by SGLang | 671,040 tokens (12.8 GB target BF16 KV + 3.2 GB draft BF16 KV + 6.5 GB GDN Mamba state + FP8 QSA indexer cache) |
| Context | 131,072 tokens declared; swept 0.5k to 64k |
| DFlash2 accept length (SGLang decode batches) | median 2.76 (mean 2.97, range 1.98–5.97) on `shardiolabs-bench`; median 5.62 (mean 5.01, range 2.26–6.43) on GSM8K |

### Context sweep

`shardiolabs-bench 0.3.1`, 2 runs per context length, `max_tokens: 128`, `temperature: 0`, thinking on, 1 stream:

| Context | Decode (tok/s) | Prompt processing (tok/s) | TTFT (s) | TPOT (ms) | Peak memory (GiB) |
|---|---:|---:|---:|---:|---:|
| 0.5k | 63.8 | 2,844 | 0.180 | 15.8 | 82.8 |
| 2k | 61.6 | 4,382 | 0.464 | 16.2 | 82.7 |
| 8k | 59.0 | 4,045 | 2.07 | 17.1 | 84.1 |
| 16k | 56.7 | 4,819 | 3.34 | 17.7 | 84.0 |
| 32k | 59.5 | 4,807 | 6.72 | 16.8 | 83.8 |
| 64k | 62.0 | 4,166 | 15.7 | 16.3 | 84.0 |

### Concurrency

`shardiolabs-bench 0.3.1`, 3 rounds per level (plus 1 warmup), `max_tokens: 512`, `temperature: 0`, thinking on, short prompts from the 8-prompt pool (repeated prompts can hit the prefix cache):

| Streams | Aggregate (tok/s) | Per stream (tok/s) | TTFT p50 / p95 (s) | TPOT (ms) | Peak memory (GiB) |
|---:|---:|---:|---:|---:|---:|
| 1 | 74.9 | 76.1 | 0.128 / 0.130 | 13.1 | 83.8 |
| 2 | 92.1 | 52.3 | 0.155 / 0.239 | 19.2 | 83.8 |
| 4 | 135 | 39.1 | 0.437 / 0.732 | 25.6 | 83.8 |
| 8 | 205 | 28.0 | 0.183 / 0.201 | 35.7 | 83.8 |

Full `shardiolabs-bench` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Accuracy

Run through Keystone 0.2.3 with `temperature: 0`, 8 concurrent requests, and a 2,048-token cap using the repo's [chat comparison scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K:** **244/250 (97.6%)**, 0 answers truncated at 2,048 tokens, 0 HTTP errors (DFlash2 accept length 5.4–6.4, 367–478 tok/s engine decode throughput across 8 streams).
- **Tool-call format checks:** **29/30**, 0 HTTP errors. Missed only `schedule_meeting` (the same single case missed by the laptop `UD-IQ1_S` and `UD-IQ2_S` runs).

[Per-case scores and dataset hashes](bench/accuracy.json).
