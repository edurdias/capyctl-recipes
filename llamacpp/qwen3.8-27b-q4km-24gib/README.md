# Qwen3.8-27B UD-Q4_K_M on llama.cpp, 24 GiB (8×16k C8, all-GPU)

Measured through published Keystone 0.2.3 on one NVIDIA GB10 (128 GB unified memory); **24 GiB discrete-card fit is projected** from the GB10 measurement. Decode speed reflects the GB10's unified memory bandwidth, while the projected 24 GiB fit comes from `llama-server`'s observed per-process GPU allocation of **20.67 GiB (`21,168 MiB`)** with all 64 layers (16 attention + 48 Gated DeltaNet) and **8 concurrent 16,384-token `q8_0` KV slots** kept **100% GPU-resident** (projected >3.3 GiB free on a nominal 24 GiB GPU; `resources.gpu: 22GiB` = `22,528 MiB` clears Keystone 0.2.3's default 8% discrete standalone reserve of ~`22,598 MiB` managed).

| | |
|---|---|
| Test hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, NVIDIA driver 580.173.02, CUDA 13.0, kernel `6.17.0-1031-nvidia` |
| Engine | llama.cpp `llama-server` `1.1.0`, commit `1715275`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/Qwen3.8-27B-GGUF`](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF) at `4af51b3542f775b0a8e4b310bfb3f17e01c306c9`, `Qwen3.8-27B-UD-Q4_K_M.gguf` (15.43 GiB, all GPU-resident) |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-aarch64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Run it

The manifest pins the GGUF at the commit above, so no manual download is needed: the host downloads and verifies it into its model store (`~/models/sources`) on the first start. `keystone start deployment --wait` waits at most 900 s for that download; if it takes longer, the command exits with `model_source_pending` while the download continues, and running it again resumes the wait.

```bash
keystone engine add /path/to/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment qwen38-27b-24gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen38-27b-24gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

The shipped [`deployment.yaml`](deployment.yaml) validated offline on both Keystone `0.2.0-rc.2` and `0.2.3`. The qualification run used a hash-verified local copy of the pinned GGUF commit with no engine setting changes.

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with thinking on (Qwen3.8 default).

| | |
|---|---|
| Ready time, cold *(operator observation outside `bench/`)* | 50.15 s (local digest + load) |
| Ready time, warm *(operator observation outside `bench/`)* | **19.83 s** |
| Decode, 0.5k / 2k / 8k / 15k prompt | **12.5 / 12.4 / 12.2 / 12.1** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 15k | 667 / 850 / 924 / 923 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 15k | 0.738 / 2.38 / 8.73 / 16.4 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **12.4 / 25.3 / 46.6 / 78.5** tokens/s (**6.3×** C1→C8 scaling) |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 12.5 / 12.8 / 12.0 / **10.0** tokens/s |
| TTFT p50 (1 / 2 / 4 / **8** streams) | 0.345 / 0.614 / 1.26 / **1.05** s |
| `llama-server` GPU memory *(ready / post-bench `nvidia-smi` outside `bench/`)* | **20.66 / 20.67 GiB** (`21,154 / 21,168 MiB`, against `22GiB` GPU + `8GiB` RAM reserved) |
| Max sampled unified memory in use (`MemTotal - MemAvailable`) | 30.9 GiB |
| Concurrency | 8 concurrent 16k slots (`max_concurrent_requests: 8`, `kv_cache_dtype: q8_0`, 100% GPU-resident) |

Full `shardiolabs-bench 0.3.1` output (2 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on one NVIDIA GB10 (`llama-server` `1.1.0`, commit `1715275`).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | `llama-server` GPU memory | Raw |
|---|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | **pass** | **pass** | **pass** | **pass** | **98.9% / 99.1%** | 2.66 → 0.39 s (**6.88×**) | **pass** at 13,933 tokens (TTFT 14.8 s) | **20.67 GiB** (`21,168 MiB`) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto`. Thinking is on by default and arrives in `reasoning_content`; `content` holds only the answer (`391`).
- **Thinking off:** send `chat_template_kwargs: {"enable_thinking": false}` per request; `reasoning_content` is empty and no thinking tags reach `content`.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default), serving 98.91% / 99.09% of prompt tokens from cache on turns 2 and 3.

## Sampling

The manifest sets no sampler flags, so llama.cpp defaults apply unless the request overrides them. The measurements on this page use `temperature: 0`.

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, thinking on) using the repo's [scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250 (`max_tokens: 4096`):** **242/250 (96.8%)**, 4 truncated, **0 HTTP errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30 (`max_tokens: 2048`):** **29/30 (96.7%)**, **0 HTTP errors** ([bench/tools.json](bench/tools.json); missed only `schedule_meeting`, where the model answered in plain text with zero leaked markup).
