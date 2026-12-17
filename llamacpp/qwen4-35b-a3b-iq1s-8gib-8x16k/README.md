# Qwen4-35B-A3B UD-IQ1_S on llama.cpp, 8 GiB (8×16k C8)

Measured through published Keystone 0.2.3 on a 16 GB RTX 4090 Laptop GPU with **8,430 MiB** pinned in a separate CUDA process (`cudaMalloc(8192 MiB)` + CUDA context), leaving **7,451 MiB (7.28 GiB)** of free physical VRAM before launch. Decode speed reflects this laptop's CPU RAM and GPU memory bandwidth rather than a specific physical 8 GB card's; the memory cap enforces the 8 GiB fit with ~1 GiB headroom for display/OS overhead on an 8 GB GPU.

For faster **single-stream 32k** interactive speed (~40.5–42.9 tok/s across 0.5k–30k context at 6.81 GiB peak), see [llamacpp/qwen4-35b-a3b-iq1s-8gib](../qwen4-35b-a3b-iq1s-8gib/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (8,430 MiB pinned externally → 7.28 GiB free VRAM before launch), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) at `400b9113d44de8dfb8541a690aebbeaf8f597d3b`, `UD-IQ1_S`: two shards (19.81 GiB total), the second (10.73 GiB) holding only the PLE table |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone`. Requires 0.2.3 or later (0.2.1 refuses split PLE manifests, [keystone#337](https://github.com/shardiolabs/keystone/issues/337)) |
| Measured | 2026-12-08 (capped timing & `shardiolabs-bench`), 2026-12-07–08 (`UD-IQ1_S` Q8 KV accuracy) |

Fitting `UD-IQ1_S` plus **8 concurrent 16k slots** inside 7.02 GiB of VRAM combines three settings:

1. `--override-tensor per_layer_token_embd.weight=CPU` keeps the 10.73 GiB PLE shard in host RAM.
2. `kv_cache_dtype: q8_0` halves KV cache VRAM (`q4_0` KV is unsupported by llama.cpp's Qwen4 FlashAttention kernels).
3. `--n-cpu-moe 26` places 26 MoE expert layers on the CPU and keeps the remaining MoE layers, attention weights, router, compute buffers, and the 8×16k Q8 KV cache on the GPU. Host RAM reservation is set to `20GiB` (PLE shard + CPU MoE layers).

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
keystone start deployment qwen4-35b-a3b-8gib-8x16k --wait
```

```text
Waiting for the checkpoint digest of qwen4-35b-a3b-8gib-8x16k to be measured (at most 900s)
Started qwen4-35b-a3b-8gib-8x16k: ready

  Ready       1/1
  Operation   initialize succeeded
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-8gib-8x16k","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

Returned `content: "391"` with separated `reasoning_content` (`31.5 tok/s`). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned through the Keystone endpoint with `finish_reason: tool_calls` (`31.4 tok/s`).

## Measured through Keystone 0.2.3 (under 7.28 GiB free-VRAM cap)

| | |
|---|---|
| Ready time, cold | 24.1 s (includes measuring the checkpoint digest across both shards) |
| Ready time, warm | 3.7 s |
| Decode, 0.5k / 2k / 8k / 16k prompt | 31.2 / 29.8 / 27.5 / 29.4 tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k | 590 / 1,078 / 1,320 / 1,331 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k | 0.852 / 1.89 / 6.12 / 12.1 s |
| Concurrency 1 / 2 / 4 / **8** (256 tokens, 3 rounds) | 29.2 / 35.6 / 32.1 / **47.5** tokens/s aggregate (30.4 / 18.8 / 8.98 / **6.07** per stream; TTFT p50 0.403 / 0.805 / 1.91 / **0.998** s) |
| Peak GPU memory (`llama-server`) | **7.02 GiB** (`7,140 MiB` at ready, 308 MiB still free under the 7.28 GiB ceiling), against the 7 GiB GPU and 20 GiB RAM reserved |
| Concurrency | 8 concurrent 16k slots (`max_concurrent_requests: 8`) |

Full `shardiolabs-bench 0.3.1` output (2 runs per context point, 128 output tokens; 3 rounds at 1, 2, 4, and 8 streams, 256 output tokens, `temperature: 0`, thinking on): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length under the 8 GiB cap](bench/charts/context-decode_tps.png)

![Aggregate throughput across 1 to 8 concurrent streams under the 8 GiB cap](bench/charts/concurrency-aggregate_tps.png)

## Tuning `--n-cpu-moe` and slot count under 8 GiB

All five screened configurations ran through Keystone 0.2.3 under the same hard 7.28 GiB free-VRAM cap (`q8_0` KV, 2 rounds × 256 output tokens):

| Config | `--n-cpu-moe` | Slots | C1 / C2 / C4 / C8 aggregate (tok/s) | Per stream @ max | TTFT p50 @ max (s) | Peak `llama-server` GiB |
|---|---:|---|---:|---:|---:|---:|
| [deployment.yaml](deployment.yaml) (**C8 default**) | 26 | 8×16k | 29.2 / 35.6 / 32.1 / **47.5** | 6.07 | 0.998 | **7.02** |
| [8 GiB 1×32k recipe](../qwen4-35b-a3b-iq1s-8gib/) (fast C1) | 16 | 1×32k | **41.9** / — / — / — | **44.0** | 0.327 | **6.81** |
| 4×32k ([JSON](bench/concurrency/4x32k-m26.json)) | 26 | 4×32k | 26.1 / 34.9 / **40.1** / — | 10.6 | 1.62 | **6.76** |
| 4×16k ([JSON](bench/concurrency/4x16k-m22.json)) | 22 | 4×16k | 30.9 / 37.6 / 34.3 / — | 9.13 | 1.96 | **6.46** |
| 8×16k extra headroom ([JSON](bench/concurrency/8x16k-m30.json)) | 30 | 8×16k | 25.7 / 30.3 / 34.9 / **35.3** | 4.44 | 0.980 | **6.29** |

- Use [deployment.yaml](deployment.yaml) when you want **C8 serving** on an 8 GB card; raise `--n-cpu-moe` from `26` to `30` if a desktop compositor shares the GPU and needs extra VRAM margin (~6.29 GiB peak).
- Use [llamacpp/qwen4-35b-a3b-iq1s-8gib](../qwen4-35b-a3b-iq1s-8gib/) for **single-user interactive speed** (40.5–42.9 tok/s across 0.5k–30k context with a full 32k window).

## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU without the free-VRAM cap (the checks cover behavior, not memory fit).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 2.57 → 0.43 s | pass at 12,909 tokens (TTFT 11.7 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto`. Thinking is on by default and arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking off:** send `chat_template_kwargs: {"enable_thinking": false}` per request. `reasoning_content` is then empty and no thinking tags reach `content`. No `reasoning_effort` levels were tested.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.
- With thinking off, `UD-IQ1_S` answered `19 * 21` with `401` (correct: 399); with thinking on it answered `17 * 23` correctly. Keep thinking on for arithmetic at this quant.

## Sampling

The manifest sets no sampler flags, so llama.cpp defaults apply unless the request overrides
them. Recommended per-request sampling for this model: `temperature: 1.0`, `top_p: 0.95`,
`top_k: 20`. The measurements on this page use `temperature: 0`.

## Accuracy

This recipe serves the exact same `UD-IQ1_S` GGUF checkpoint (`400b9113`) and `kv_cache_dtype: q8_0` setting evaluated in the [12 GiB recipe](../qwen4-35b-a3b-iq1s-12gib/#accuracy), differing only in CPU vs. GPU placement of MoE layers (`--n-cpu-moe`). On the full suite through Keystone 0.2.3 (`temperature: 0`, 2,048-token cap):

- **Q8_0 KV (`UD-IQ1_S`, C8):** GSM8K **243/250 (97.2%)**, tool-call checks **29/30** ([12 GiB accuracy JSON](../qwen4-35b-a3b-iq1s-12gib/bench/accuracy-q8_0.json)).
- **F16 KV (`UD-IQ1_S`, C1):** GSM8K **244/250 (97.6%)**, tool-call checks **29/30** ([12 GiB F16 JSON](../qwen4-35b-a3b-iq1s-12gib/bench/accuracy.json)).
