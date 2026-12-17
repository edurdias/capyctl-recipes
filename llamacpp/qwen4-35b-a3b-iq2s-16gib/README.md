# Qwen4-35B-A3B UD-IQ2_S on llama.cpp, 16 GiB

Measured through published Keystone 0.2.3 on a 16 GB RTX 4090 Laptop GPU.

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (Keystone's limit for the card: 14.7 GiB), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) at `400b9113d44de8dfb8541a690aebbeaf8f597d3b`, `UD-IQ2_S`: two shards (23.79 GiB total), the second (10.73 GiB) holding only the PLE table |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone`. Requires 0.2.3 or later (0.2.1 refuses split PLE manifests, [keystone#337](https://github.com/shardiolabs/keystone/issues/337)) |
| Measured | 2026-12-08 (timing & `shardiolabs-bench`), 2026-12-07 (accuracy & 4-stream Q8 KV comparison) |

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
keystone start deployment qwen4-35b-a3b-16gib --wait
```

```text
Waiting for the checkpoint digest of qwen4-35b-a3b-16gib to be measured (at most 900s)
Started qwen4-35b-a3b-16gib: ready

  Ready       1/1
  Operation   initialize succeeded
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-16gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

Returned `content: "391"` with separated `reasoning_content` (`96.3 tok/s`). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned through the Keystone endpoint with `finish_reason: tool_calls` (`106.3 tok/s`).

## Measured through Keystone 0.2.3

| | |
|---|---|
| Ready time, cold | 29.7 s (includes measuring the checkpoint digest across both shards) |
| Ready time, warm | 4.2 s |
| Decode, 0.5k / 2k / 8k / 16k prompt | 107 / 104 / 103 / 103 tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k | 2,186 / 3,472 / 4,221 / 4,181 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k | 0.226 / 0.582 / 1.90 / 3.84 s |
| One stream, 512 tokens (3 rounds) | 104 tokens/s aggregate (107 tokens/s per stream; TTFT p50 0.145 s, p95 0.153 s) |
| Peak memory | 13.8 GiB of GPU memory (whole-card `nvidia-smi`), against the 14.5 GiB GPU and 12.0 GiB RAM reserved |
| Concurrency | 1 request at a time (`max_concurrent_requests: 1`) |

Full `shardiolabs-bench 0.3.1` output (3 runs per context point, 128 output tokens; 3 rounds at 1 stream, 512 output tokens, `temperature: 0`, thinking on): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length on the 16 GB laptop](bench/charts/context-decode_tps.png)

![Time to first token by prompt length](bench/charts/context-ttft_s.png)

## Concurrent serving (C4 and C8 with Q8 KV)

With `kv_cache_dtype: q8_0` (`q4_0` KV is unsupported by llama.cpp's Qwen4 FlashAttention kernels), 16 GiB sustains both **C4 × 32k** and **C8**:

| Manifest | Weights / Slots | C1 / C2 / C4 / **C8** aggregate (tok/s) | Per stream @ max | Peak `llama-server` GiB | GSM8K (Q8 KV, C8) |
|---|---|---:|---:|---:|---:|
| [deployment-4x32k.yaml](deployment-4x32k.yaml) | `UD-IQ2_S` 4×32k | 100.1 / 166.3 / **237.1** / — | 62.8 (@ C4) | 15.13 (whole-card) | — |
| [deployment-8x16k.yaml](deployment-8x16k.yaml) | `UD-IQ2_S` 8×16k | 89.7 / 133.3 / 200.4 / **297.1** | 37.8 (@ C8) | 15.17 | 239/250 (95.6%) |
| [deployment-iq1s-8x32k.yaml](deployment-iq1s-8x32k.yaml) | `UD-IQ1_S` 8×32k | 110.1 / 175.7 / 244.3 / **344.8** | **44.8** (@ C8) | **13.18** | **243/250 (97.2%)** |

For 8 concurrent streams on a 16 GiB card, [deployment-iq1s-8x32k.yaml](deployment-iq1s-8x32k.yaml) (`UD-IQ1_S` + `q8_0` KV) is the strongest option: **+16% faster at C8** (`344.8` vs `297.1 tok/s`), **2× the context per slot** (`32k` vs `16k`), **2.0 GiB less VRAM** (`13.18` vs `15.17 GiB`, cleanly under the 14.5 GiB reservation), and higher pinned GSM8K accuracy (**243/250** vs **239/250**). Full sweep in [comparisons/qwen4-35b-a3b-llamacpp/](../../comparisons/qwen4-35b-a3b-llamacpp/).

## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU.

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 0.73 → 0.22 s | pass at 27,849 tokens (TTFT 7.0 s) | [JSON](bench/contract/deployment.json) |
| [deployment-4x32k.yaml](deployment-4x32k.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 0.66 → 0.16 s | pass at 27,849 tokens (TTFT 7.1 s) | [JSON](bench/contract/deployment-4x32k.json) |
| [deployment-8x16k.yaml](deployment-8x16k.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 0.73 → 0.25 s | pass at 12,909 tokens (TTFT 3.3 s) | [JSON](bench/contract/deployment-8x16k.json) |
| [deployment-iq1s-8x32k.yaml](deployment-iq1s-8x32k.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 0.87 → 0.15 s | pass at 27,849 tokens (TTFT 8.6 s) | [JSON](bench/contract/deployment-iq1s-8x32k.json) |
| [deployment-iq1s-8x32k-mtp2.yaml](deployment-iq1s-8x32k-mtp2.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 0.94 → 0.22 s | pass at 27,849 tokens (TTFT 9.5 s) | [JSON](bench/contract/deployment-iq1s-8x32k-mtp2.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto`. Thinking is on by default and arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking off:** send `chat_template_kwargs: {"enable_thinking": false}` per request. `reasoning_content` is then empty and no thinking tags reach `content`. No `reasoning_effort` levels were tested.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.
- With thinking off, `UD-IQ1_S` answered `19 * 21` with `401` (correct: 399); with thinking on it answered `17 * 23` correctly. Keep thinking on for arithmetic at this quant.
- **MTP variant:** `deployment-iq1s-8x32k-mtp2.yaml` adds the embedded MTP drafter (`--spec-type draft-mtp --spec-draft-n-max 2`) to the `UD-IQ1_S` 8×32k layout. It reserves `15052MiB` (14.70 GiB), the most this 16 GB card admits; during the checks `llama-server` held about 14.77 GiB (15,169 MiB in use on the whole GPU), so it runs with no headroom. Speed and accuracy for it are in the [Atomic Engine vs. llama.cpp comparison](../../comparisons/qwen4-35b-a3b-atomic-vs-llamacpp/).

## Sampling

The manifest sets no sampler flags, so llama.cpp defaults apply unless the request overrides
them. Recommended per-request sampling for this model: `temperature: 1.0`, `top_p: 0.95`,
`top_k: 20`. The measurements on this page use `temperature: 0`.

## Accuracy

Run through published Keystone 0.2.3 on the same RTX 4090 Laptop (`temperature: 0`, 2,048-token cap) using the repo's [chat comparison scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **`UD-IQ2_S` F16 KV (1 stream):** GSM8K **242/250 (96.8%)** (1 truncated), tool calls **29/30** ([bench/accuracy.json](bench/accuracy.json)).
- **`UD-IQ2_S` Q8_0 KV (8 streams, 8×16k):** GSM8K **239/250 (95.6%)** (1 truncated), tool calls **29/30** ([bench/accuracy-q8_0.json](bench/accuracy-q8_0.json)).
- All runs missed only `schedule_meeting` (0 HTTP errors).
