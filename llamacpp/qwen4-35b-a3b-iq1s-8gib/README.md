# Qwen4-35B-A3B UD-IQ1_S on llama.cpp, 8 GiB (fast 1×32k)

Measured through published Keystone 0.2.3 on a 16 GB RTX 4090 Laptop GPU with **8,430 MiB** pinned in a separate CUDA process (`cudaMalloc(8192 MiB)` + CUDA context), leaving **7,451 MiB (7.28 GiB)** of free physical VRAM before launch. Decode speed reflects this laptop's CPU RAM and GPU memory bandwidth rather than a specific physical 8 GB card's; the memory cap enforces the 8 GiB fit with ~1.2 GiB headroom for display/OS overhead on an 8 GB GPU.

For **8 concurrent streams** under the same 8 GiB cap, see the companion [8×16k C8 recipe](../qwen4-35b-a3b-iq1s-8gib-8x16k/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (8,430 MiB pinned externally → 7.28 GiB free VRAM before launch), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) at `400b9113d44de8dfb8541a690aebbeaf8f597d3b`, `UD-IQ1_S`: two shards (19.81 GiB total), the second (10.73 GiB) holding only the PLE table |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone`. Requires 0.2.3 or later (0.2.1 refuses split PLE manifests, [keystone#337](https://github.com/shardiolabs/keystone/issues/337)) |
| Measured | 2026-12-08 (capped timing & `shardiolabs-bench`), 2026-12-07–08 (`UD-IQ1_S` Q8 KV accuracy) |

Fitting `UD-IQ1_S` with a full **32,768-token window** inside **6.81 GiB** of VRAM while maximizing single-stream speed combines three settings:

1. `--override-tensor per_layer_token_embd.weight=CPU` keeps the 10.73 GiB PLE shard in host RAM.
2. `kv_cache_dtype: q8_0` halves KV cache VRAM (`q4_0` KV is unsupported by llama.cpp's Qwen4 FlashAttention kernels).
3. `--n-cpu-moe 16` places only 16 MoE expert layers on the CPU (10 fewer than the 8-slot C8 recipe), keeping the remaining MoE layers, attention weights, router, compute buffers, and the 32k Q8 KV cache on the GPU. Host RAM reservation is `20GiB` (PLE shard + CPU MoE layers).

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
keystone start deployment qwen4-35b-a3b-8gib --wait
```

```text
Waiting for the checkpoint digest of qwen4-35b-a3b-8gib to be measured (at most 900s)
Started qwen4-35b-a3b-8gib: ready

  Ready       1/1
  Operation   initialize succeeded
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-8gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

Returned `content: "391"` with separated `reasoning_content` (`41.8 tok/s`). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned through the Keystone endpoint with `finish_reason: tool_calls` (`43.6 tok/s`).

## Measured through Keystone 0.2.3 (under 7.28 GiB free-VRAM cap)

| | |
|---|---|
| Ready time, cold | 29.2 s (includes measuring the checkpoint digest across both shards) |
| Ready time, warm | 3.7 s |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | 42.5 / 41.3 / 40.5 / 42.6 / 42.9 tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 977 / 1,375 / 1,588 / 1,679 / 1,697 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.520 / 1.47 / 5.02 / 9.53 / 17.8 s |
| One stream, 512 tokens (3 rounds) | 37.0 tokens/s aggregate (38.0 tokens/s per stream; TTFT p50 0.333 s, p95 0.516 s) |
| One stream, 256 tokens (2-round burst screen) | 41.9 tokens/s aggregate (44.0 tokens/s per stream; TTFT p50 0.327 s) |
| Peak GPU memory (`llama-server`) | **6.81 GiB** (`6,924 MiB` at ready, 524 MiB still free under the 7.28 GiB ceiling), against the 7 GiB GPU and 20 GiB RAM reserved |
| Concurrency | 1 request at a time (`max_concurrent_requests: 1`, 32,768-token context) |

Full `shardiolabs-bench 0.3.1` output (3 runs per context point, 128 output tokens; 3 rounds at 1 stream, 512 output tokens, `temperature: 0`, thinking on): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length under the 8 GiB cap](bench/charts/context-decode_tps.png)

![Time to first token by prompt length under the 8 GiB cap](bench/charts/context-ttft_s.png)

## Concurrent alternative under 8 GiB

If you need multiple concurrent users on an 8 GB card, use [llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k](../qwen4-35b-a3b-iq1s-8gib-8x16k/) (`8×16k`, `--n-cpu-moe 26`, **29.2–31.2 tok/s C1 → 47.5 tok/s C8**, **7.02 GiB** peak VRAM).

## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU without the free-VRAM cap (the checks cover behavior, not memory fit).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 1.86 → 0.35 s | pass at 27,849 tokens (TTFT 16.6 s) | [JSON](bench/contract/deployment.json) |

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

This recipe serves the exact same `UD-IQ1_S` GGUF checkpoint (`400b9113`) and `kv_cache_dtype: q8_0` setting evaluated in the [12 GiB recipe](../qwen4-35b-a3b-iq1s-12gib/#accuracy), differing only in CPU vs. GPU placement of MoE layers (`--n-cpu-moe 16`). On the full suite through Keystone 0.2.3 (`temperature: 0`, 2,048-token cap):

- **Q8_0 KV (`UD-IQ1_S`, C8):** GSM8K **243/250 (97.2%)**, tool-call checks **29/30** ([12 GiB accuracy JSON](../qwen4-35b-a3b-iq1s-12gib/bench/accuracy-q8_0.json)).
- **F16 KV (`UD-IQ1_S`, C1):** GSM8K **244/250 (97.6%)**, tool-call checks **29/30** ([12 GiB F16 JSON](../qwen4-35b-a3b-iq1s-12gib/bench/accuracy.json)).
