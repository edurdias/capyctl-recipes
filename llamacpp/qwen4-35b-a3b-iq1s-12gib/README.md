# Qwen4-35B-A3B UD-IQ1_S on llama.cpp, 12 GiB

Measured through published Keystone 0.2.3 on a 16 GB RTX 4090 Laptop GPU with **4,334 MiB** pinned in a separate CUDA process (`cudaMalloc(4096 MiB)` + CUDA context), leaving **11,549 MiB (11.28 GiB)** of free physical VRAM before launch. Decode speed reflects the RTX 4090 Laptop's memory bandwidth rather than a physical 12 GB card's; the memory cap enforces the 12 GiB fit.

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (4,334 MiB pinned externally → 11.28 GiB free VRAM before launch), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) at `400b9113d44de8dfb8541a690aebbeaf8f597d3b`, `UD-IQ1_S`: two shards (19.81 GiB total), the second (10.73 GiB) holding only the PLE table |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone`. Requires 0.2.3 or later (0.2.1 refuses split PLE manifests, [keystone#337](https://github.com/shardiolabs/keystone/issues/337)) |
| Measured | 2026-12-08 (capped timing & `shardiolabs-bench`), 2026-12-07 (accuracy) |

llama.cpp keeps the PLE shard in host RAM and puts the rest on the GPU. The manifest states
that with `--override-tensor per_layer_token_embd.weight=CPU`, so Keystone bounds the weights
by the GPU and RAM reservations together instead of by the GPU alone.

## Run it

The manifest pins both shards at the commit above, so no manual download is needed: the host
downloads and verifies them into its model store (`~/models/sources`) on the first start.
The cold ready time below excludes that one-time download. `keystone start deployment --wait`
waits at most 900 s for it; if the download takes longer, the command exits with
`model_source_pending` while the download continues, and running it again resumes the wait.

```bash
keystone engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
```

```text
Registered llamacpp (llamacpp 1.1.1-dev)

  Executable     /home/me/llama.cpp/build/bin/llama-server
  Deep park      disabled
```

```bash
keystone deploy model --file deployment.yaml
keystone start deployment qwen4-35b-a3b-12gib --wait
```

```text
Waiting for the checkpoint digest of qwen4-35b-a3b-12gib to be measured (at most 900s)
Started qwen4-35b-a3b-12gib: ready

  Ready       1/1
  Operation   initialize succeeded
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-12gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

Returned `content: "391"` with separated `reasoning_content` (`115.5 tok/s`). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned through the Keystone endpoint with `finish_reason: tool_calls` (`114.4 tok/s`).

## Measured through Keystone 0.2.3 (under 11.28 GiB free-VRAM cap)

| | |
|---|---|
| Ready time, cold | 25.1 s (includes measuring the checkpoint digest across both shards) |
| Ready time, warm | 3.7 s |
| Decode, 0.5k / 2k / 8k / 16k prompt | 115 / 113 / 113 / 111 tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k | 2,028 / 3,070 / 3,646 / 3,670 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k | 0.252 / 0.663 / 2.20 / 4.39 s |
| One stream, 512 tokens (3 rounds) | 111 tokens/s aggregate (114 tokens/s per stream; TTFT p50 0.148 s, p95 0.149 s) |
| Peak GPU memory (`llama-server`) | 9.70 GiB (`9,934 MiB`), with 1,612 MiB still free under the 11.28 GiB ceiling, against the 11 GiB GPU and 16 GiB RAM reserved |
| Concurrency | 1 request at a time (`max_concurrent_requests: 1`) |

Full `shardiolabs-bench 0.3.1` output (3 runs per context point, 128 output tokens; 3 rounds at 1 stream, 512 output tokens, `temperature: 0`, thinking on): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length under the 12 GiB cap](bench/charts/context-decode_tps.png)

![Time to first token by prompt length under the 12 GiB cap](bench/charts/context-ttft_s.png)

## Concurrent serving (up to C8 under 12 GiB)

With `kv_cache_dtype: q8_0` (`q4_0` KV is unsupported by llama.cpp's Qwen4 FlashAttention kernels), `UD-IQ1_S` sustains **8 concurrent streams** under the same hard 11.28 GiB free-VRAM cap using [deployment-8x16k.yaml](deployment-8x16k.yaml) (`16,384` tokens per slot), or **4 concurrent streams × 32k** (`11.04 GiB` peak, [4x32k-q8_0.json](bench/concurrency/4x32k-q8_0.json)):

| Config | Streams | Aggregate (tok/s) | Per stream (tok/s) | TTFT median (s) | Peak `llama-server` GiB |
|---|---:|---:|---:|---:|---:|
| [deployment-8x16k.yaml](deployment-8x16k.yaml) (8×16k, Q8 KV) | 1 / 2 / 4 / **8** | 109.2 / 179.4 / 248.8 / **350.2** | 112.5 / 94.1 / 66.1 / **44.9** | 0.146 / 0.269 / 0.528 / **0.444** | **11.20** |
| 4×32k, Q8 KV ([JSON](bench/concurrency/4x32k-q8_0.json)) | 1 / 2 / **4** | 109.9 / 172.2 / **243.2** | 113.3 / 90.2 / **66.1** | 0.150 / 0.273 / **0.704** | **11.04** |

## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU without the free-VRAM cap (the checks cover behavior, not memory fit).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 0.85 → 0.15 s | pass at 27,849 tokens (TTFT 8.6 s) | [JSON](bench/contract/deployment.json) |
| [deployment-8x16k.yaml](deployment-8x16k.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 0.96 → 0.26 s | pass at 12,909 tokens (TTFT 4.0 s) | [JSON](bench/contract/deployment-8x16k.json) |
| [deployment-mtp2.yaml](deployment-mtp2.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 0.90 → 0.17 s | pass at 27,849 tokens (TTFT 9.2 s) | [JSON](bench/contract/deployment-mtp2.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto`. Thinking is on by default and arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking off:** send `chat_template_kwargs: {"enable_thinking": false}` per request. `reasoning_content` is then empty and no thinking tags reach `content`. No `reasoning_effort` levels were tested.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.
- With thinking off, `UD-IQ1_S` answered `19 * 21` with `401` (correct: 399); with thinking on it answered `17 * 23` correctly. Keep thinking on for arithmetic at this quant.
- **MTP variant:** `deployment-mtp2.yaml` adds the embedded MTP drafter (`--spec-type draft-mtp --spec-draft-n-max 2`) to the 1×32k layout. Speed, memory and accuracy for it are in the [Atomic Engine vs. llama.cpp comparison](../../comparisons/qwen4-35b-a3b-atomic-vs-llamacpp/).

## Sampling

The manifest sets no sampler flags, so llama.cpp defaults apply unless the request overrides
them. Recommended per-request sampling for this model: `temperature: 1.0`, `top_p: 0.95`,
`top_k: 20`. The measurements on this page use `temperature: 0`.

## Accuracy

Run through published Keystone 0.2.3 on the same RTX 4090 Laptop (`temperature: 0`, 2,048-token cap) using the repo's [chat comparison scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **F16 KV (1 stream):** GSM8K **244/250 (97.6%)** (1 truncated), tool-call checks **29/30** ([bench/accuracy.json](bench/accuracy.json)).
- **Q8_0 KV (8 concurrent streams):** GSM8K **243/250 (97.2%)** (2 truncated), tool-call checks **29/30** ([bench/accuracy-q8_0.json](bench/accuracy-q8_0.json)).
- Both missed only `schedule_meeting` (0 HTTP errors across all runs).
