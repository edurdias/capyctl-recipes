# Qwen3.5-9B UD-Q4_K_XL on llama.cpp, 12 GiB (8×16k C8, full GPU)

Measured through published Keystone 0.2.3 on a 16 GB RTX 4090 Laptop GPU with **4,334 MiB** pinned in a separate CUDA process (`cudaMalloc(4096 MiB)` + CUDA context), leaving **11,547 MiB (11.28 GiB)** of free physical VRAM before launch. Serves all layers and **8 concurrent 16,384-token `q8_0` KV + DeltaNet slots** entirely on the GPU at **8.41 GiB** peak VRAM (**2.86 GiB** still free under the 11.28 GiB ceiling), reaching **379 tok/s** aggregate at C8 (**49.1 tok/s/stream**).

For **8 GiB** cards (`4×16k` full GPU at 6.90 GiB), see [8 GiB 4×16k](../qwen3.5-9b-q4kxl-8gib/) and the [Qwen3.5-9B small-card comparison](../../comparisons/qwen3.5-9b-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (4,334 MiB pinned externally → 11.28 GiB free VRAM), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/Qwen3.5-9B-GGUF`](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF) at `3885219b6810b007914f3a7950a8d1b469d598a5`, `Qwen3.5-9B-UD-Q4_K_XL.gguf` (5.56 GiB) |
| Keystone | `0.2.3` (`keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-08 |

## Run it

The manifest pins the GGUF at the commit above, so no manual download is needed: the host
downloads and verifies it into its model store (`~/models/sources`) on the first start.
`keystone start deployment --wait` waits at most 900 s for that download; if it takes longer, the
command exits with `model_source_pending` while the download continues, and running it again
resumes the wait.

```bash
keystone engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment qwen35-9b-12gib --wait
```

## Measured through Keystone 0.2.3 (under 11.28 GiB free-VRAM cap)

All benchmarks use `temperature: 0` with default thinking enabled.

| | |
|---|---|
| Ready time, cold / warm | 4.31 s / 3.69 s |
| Decode, 0.5k / 2k / 8k / 15k prompt | **81.1 / 81.9 / 79.2 / 77.3** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 15k | 3,056 / 4,559 / 5,004 / 4,944 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 15k | 0.170 / 0.445 / 1.61 / 3.05 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **80.9 / 141 / 240 / 379** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 81.7 / 71.1 / 61.1 / **49.1** tokens/s |
| TTFT p50 (1 / 2 / 4 / 8 streams) | 0.072 / 0.127 / 0.200 / 0.376 s |
| Peak GPU memory (`llama-server`) | **8.41 GiB** (`8,612 MiB`, 2,932 MiB free under the 11.28 GiB cap), against 11 GiB GPU and 8 GiB RAM reserved |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

> [!NOTE]
> For **8×32k** context (12 GiB or 16 GiB cards), use the companion [deployment-8x32k.yaml](deployment-8x32k.yaml): measured under the same 11.28 GiB cap at **81.4 / 81.3 / 78.8 / 76.4 / 72.5 tok/s** across `0.5k–30k`, **378 tok/s** aggregate at C8, and **11.05 GiB** (`11,316 MiB`, 228 MiB free; [bench/8x32k-results.json](bench/8x32k-results.json)). `8×16k` stays the default for ~2.9 GiB headroom on 12 GB cards.

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU without the free-VRAM cap (the checks cover behavior, not memory fit).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment-8x32k.yaml](deployment-8x32k.yaml) | pass | pass | pass | pass | 98.9% / 98.7% | 0.55 → 0.15 s | pass at 27,838 tokens (TTFT 5.9 s) | [JSON](bench/contract/deployment-8x32k.json) |
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 98.9% / 98.7% | 0.53 → 0.14 s | pass at 12,898 tokens (TTFT 2.6 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto`. Thinking is on by default and arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking off:** send `chat_template_kwargs: {"enable_thinking": false}` per request; `reasoning_content` is then empty. `reasoning_effort: "none"` has the same effect; `"low"` changes nothing.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, default thinking, `max_tokens: 4096`) using the repo's pinned GSM8K-250, Tools-30, and HumanEval-164 suites:

- **Tool-call format checks:** **30/30 (100%)**, 0 truncated, 0 errors ([bench/tools.json](bench/tools.json)).
- **HumanEval pass@1:** **152/164 (92.7%)**, **5 truncated (3.05%)**, 0 errors ([bench/humaneval.json](bench/humaneval.json)) — clears the [Qwen3.5-9B AWQ incumbent](../../comparisons/qwen3.5-9b-builds-gb10/)'s 95% Wilson accuracy lower bound (89.14%) and truncation upper bound (5.24%).
- **GSM8K:** **148/250 (59.2%)** at a 4,096-token cap (`148/150 = 98.7%` on finished answers; 100 truncated under default thinking, 0 errors; [bench/gsm8k.json](bench/gsm8k.json)). By comparison, the AWQ incumbent truncated 80/250 (168/250) even at a 32,768-token cap.
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
