# Inkling 2 Mini UD-Q4_K_XL on llama.cpp, 24 GiB (8×16k C8, all-GPU)

Measured through published Keystone 0.2.3 on one NVIDIA GB10 (128 GB unified memory); **24 GiB discrete-card fit is projected** from the GB10 measurement. Decode speed reflects the GB10's unified memory bandwidth, while the projected 24 GiB fit comes from `llama-server`'s observed per-process GPU allocation of **21.14 GiB (`21,646 MiB`)** with all 24 MoE layers (including the 3× recurrent loop blocks 6–18) and **8 concurrent 16,384-token `q8_0` KV slots** kept **100% GPU-resident** (projected ~2.9 GiB free on a nominal 24 GiB GPU; `resources.gpu: 22GiB` = `22,528 MiB` clears Keystone 0.2.3's default 8% discrete standalone reserve of ~`22,598 MiB` managed).

Other Inkling 2 Mini llama.cpp tiers: [16 GiB 8×16k IQ3_S](../inkling-2-mini-iq3s-16gib/) · [12 GiB 1×32k Ora](../inkling-2-mini-ora-12gib/) · [12 GiB 8×16k Ora](../inkling-2-mini-ora-12gib-8x16k/) · [8 GiB 1×32k Ora](../inkling-2-mini-ora-8gib/) · [8 GiB 4×16k Ora](../inkling-2-mini-ora-8gib-4x16k/) · [small-card comparison](../../comparisons/inkling-2-mini-llamacpp-small-cards/).

| | |
|---|---|
| Test hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, NVIDIA driver 580.173.02, CUDA 13.0, kernel `6.17.0-1031-nvidia` |
| Engine | llama.cpp `llama-server` `1.1.0`, commit `1715275`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/Inkling-2-Mini-GGUF`](https://huggingface.co/unsloth/Inkling-2-Mini-GGUF) at `8078d149286eec7193795413b9e0643da6d11fa1`, `Inkling-2-Mini-UD-Q4_K_XL.gguf` (16.42 GiB: `inkling2_loop`, 24 MoE blocks + recurrent loop blocks 6–18 × 3, all GPU-resident) |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-aarch64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Run it

The manifest pins the GGUF at the commit above, so no manual download is needed: the host downloads and verifies it into its model store (`~/models/sources`) on the first start. `keystone start deployment --wait` waits at most 900 s for that download; if it takes longer, the command exits with `model_source_pending` while the download continues, and running it again resumes the wait.

```bash
keystone engine add /path/to/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment inkling-2-mini-24gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"inkling-2-mini-24gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

The shipped [`deployment.yaml`](deployment.yaml) validated offline on both Keystone `0.2.0-rc.2` and `0.2.3`. The qualification run used a hash-verified local copy of the pinned GGUF commit with no engine setting changes.

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with `--reasoning-effort none`.

| | |
|---|---|
| Ready time, cold *(operator observation outside `bench/`)* | 53.78 s (local digest + load) |
| Ready time, warm *(operator observation outside `bench/`)* | **20.89 s** |
| Decode, 0.5k / 2k / 8k / 15k prompt | **39.3 / 38.4 / 37.2 / 36.2** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 15k | 651 / 608 / 540 / 462 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 15k | 0.777 / 3.32 / 14.9 / 32.8 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **38.6 / 54.8 / 70.0 / 86.6** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 39.3 / 28.2 / 18.0 / **10.9** tokens/s |
| TTFT p50 (1 / 2 / 4 / **8** streams) | 0.275 / 0.516 / 0.834 / **0.501** s |
| `llama-server` GPU memory *(ready / post-bench `nvidia-smi` outside `bench/`)* | **21.10 / 21.14 GiB** (`21,610 / 21,646 MiB`, against `22GiB` GPU + `8GiB` RAM reserved) |
| Max sampled unified memory in use (`MemTotal - MemAvailable`) | 28.2 GiB |
| Concurrency | 8 concurrent 16k slots (`max_concurrent_requests: 8`, `kv_cache_dtype: q8_0`, 100% GPU-resident) |

Full `shardiolabs-bench 0.3.1` output (2 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on one NVIDIA GB10 (`llama-server` `1.1.0`, commit `1715275`).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | `llama-server` GPU memory | Raw |
|---|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | **pass** | **pass** (always on) | **pass** | **pass** | **99.0% / 99.0%** | 4.22 → 0.43 s (**9.73×**) | **pass** at 15,163 tokens (TTFT 34.1 s) | **21.14 GiB** (`21,646 MiB`) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto` with `--reasoning-effort none`. A short reasoning trace (`116` chars on the test prompt) arrives in `reasoning_content`; `content` holds only the answer (`391`) with zero tag leaks.
- **Thinking off:** consistent with the [16 GiB Inkling 2 Mini recipe](../inkling-2-mini-iq3s-16gib/#serving-contract), thinking remains active at short length (`always_on`) with clean `reasoning_content` separation.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default), serving 99.03% / 98.96% of prompt tokens from cache on turns 2 and 3.

## Sampling

The manifest sets no sampler flags, so llama.cpp defaults apply unless the request overrides them. The measurements on this page use `temperature: 0`.

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, `--reasoning-effort none`) using the repo's [scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250 (`max_tokens: 4096`):** **242/250 (96.8%)**, **0 truncated**, **0 HTTP errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30 (`max_tokens: 2048`):** **28/30 (93.3%)**, **0 HTTP errors** ([bench/tools.json](bench/tools.json); matches the 104 GiB FP8 baseline's 28/30).
