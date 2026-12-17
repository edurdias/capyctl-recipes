# Gemma 4 26B-A4B QAT Q4_0 on llama.cpp, 24 GiB (8×32k C8, all-GPU)

Measured through published Keystone 0.2.3 on one NVIDIA GB10 (128 GB unified memory); **24 GiB discrete-card fit is projected** from the GB10 measurement. Decode speed reflects the GB10's unified memory bandwidth, while the projected 24 GiB fit comes from `llama-server`'s observed per-process GPU allocation of **18.69 GiB (`19,134 MiB`)** with all 30 MoE layers and **8 concurrent 32,768-token `q8_0` KV slots** kept **100% GPU-resident** (zero CPU MoE offload; projected >5.3 GiB free on a nominal 24 GiB GPU; `resources.gpu: 22GiB` = `22,528 MiB` clears Keystone 0.2.3's default 8% discrete standalone reserve of ~`22,598 MiB` managed).

Other Gemma 4 26B-A4B llama.cpp tiers using the same pinned QAT checkpoint: [16 GiB 1×32k](../gemma-4-26b-a4b-qat-16gib/) · [16 GiB 8×16k](../gemma-4-26b-a4b-qat-16gib-8x16k/) · [12 GiB 1×32k](../gemma-4-26b-a4b-qat-12gib/) · [12 GiB 8×16k](../gemma-4-26b-a4b-qat-12gib-8x16k/) · [8 GiB 1×32k](../gemma-4-26b-a4b-qat-8gib/) · [8 GiB 8×16k](../gemma-4-26b-a4b-qat-8gib-8x16k/) · [small-card comparison](../../comparisons/gemma-4-26b-a4b-llamacpp-small-cards/).

| | |
|---|---|
| Test hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, NVIDIA driver 580.173.02, CUDA 13.0, kernel `6.17.0-1031-nvidia` |
| Engine | llama.cpp `llama-server` `1.1.0`, commit `1715275`, `-DGGML_CUDA=ON` |
| Model | [`google/gemma-4-26B-A4B-it-qat-q4_0-gguf`](https://huggingface.co/google/gemma-4-26B-A4B-it-qat-q4_0-gguf) at `d1c082be9cf3c8a514acf63b8761f4b41935842e`, `gemma-4-26B_q4_0-it.gguf` (13.45 GiB: official Google QAT Q4_0, 30 MoE blocks + non-MoE, all GPU-resident) |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-aarch64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Run it

The manifest pins the GGUF at the commit above, so no manual download is needed: the host downloads and verifies it into its model store (`~/models/sources`) on the first start. `keystone start deployment --wait` waits at most 900 s for that download; if it takes longer, the command exits with `model_source_pending` while the download continues, and running it again resumes the wait.

```bash
keystone engine add /path/to/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment gemma4-26b-24gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"gemma4-26b-24gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

The shipped [`deployment.yaml`](deployment.yaml) validated offline on both Keystone `0.2.0-rc.2` and `0.2.3`. The qualification run used a hash-verified local copy of the pinned GGUF commit with no engine setting changes.

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with `--reasoning off` (matching Gemma 4's source template default in vLLM/SGLang).

| | |
|---|---|
| Ready time, cold *(operator observation outside `bench/`)* | 43.58 s (local digest + load) |
| Ready time, warm *(operator observation outside `bench/`)* | **15.80 s** |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | **74.0 / 71.1 / 64.9 / 57.3 / 48.1** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 2,003 / 2,647 / 3,230 / 3,147 / 2,921 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.261 / 0.768 / 2.50 / 5.13 / 10.3 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **74.2 / 70.0 / 106 / 186** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 75.6 / 35.3 / 26.7 / **23.4** tokens/s |
| TTFT p50 (1 / 2 / 4 / **8** streams) | 0.132 / 0.150 / 0.126 / **0.172** s |
| `llama-server` GPU memory *(ready / post-bench `nvidia-smi` outside `bench/`)* | **18.63 / 18.69 GiB** (`19,082 / 19,134 MiB`, against `22GiB` GPU + `8GiB` RAM reserved) |
| Max sampled unified memory in use (`MemTotal - MemAvailable`) | 28.9 GiB max (`28.7 GiB` highest point median) |
| Concurrency | 8 concurrent 32k slots (`max_concurrent_requests: 8`, `kv_cache_dtype: q8_0`, 100% GPU-resident) |

Full `shardiolabs-bench 0.3.1` output (2 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on one NVIDIA GB10 (`llama-server` `1.1.0`, commit `1715275`).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | `llama-server` GPU memory | Raw |
|---|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | **pass** | **pass** | **pass** | **pass** | **98.8% / 98.7%** | 0.90 → 0.21 s (**4.25×**) | **pass** at 26,606 tokens (TTFT 9.6 s) | **18.69 GiB** (`19,134 MiB`) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto` with `--reasoning off`, so thinking is off by default and `reasoning_content` is empty.
- **Thinking on:** send `chat_template_kwargs: {"enable_thinking": true}` per request; reasoning arrives in `reasoning_content` (`542` chars on test prompt) and `content` holds only the answer (`391`).
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default), serving 98.81% / 98.65% of prompt tokens from cache on turns 2 and 3.

## Sampling

The manifest sets no sampler flags, so llama.cpp defaults apply unless the request overrides them. The measurements on this page use `temperature: 0`.

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, `--reasoning off`, `max_tokens: 2048`) using the repo's [scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250:** **242/250 (96.8%)**, **0 truncated**, **0 HTTP errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, 30/30 valid JSON, 30/30 right function, 30/30 required args present, **0 HTTP errors** ([bench/tools.json](bench/tools.json)).

> [!IMPORTANT]
> `--reasoning off` is kept in `extra_args` so the default behavior matches Gemma 4's source template in vLLM/SGLang (`enable_thinking: false`). Callers can opt into separated thinking per request via `chat_template_kwargs: {"enable_thinking": true}`.
