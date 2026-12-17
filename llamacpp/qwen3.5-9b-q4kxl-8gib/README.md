# Qwen3.5-9B UD-Q4_K_XL on llama.cpp, 8 GiB (4×16k C4, full GPU)

Measured through published Keystone 0.2.3 on a 16 GB RTX 4090 Laptop GPU with **8,430 MiB** pinned in a separate CUDA process (`cudaMalloc(8192 MiB)` + CUDA context), leaving **7,451 MiB (7.28 GiB)** of free physical VRAM before launch. All layers plus **4 concurrent 16,384-token `q8_0` KV + DeltaNet state slots** stay **100% on the GPU** (zero CPU offload) inside **6.90 GiB** (`7,068 MiB`, 380 MiB free under the 7.28 GiB ceiling).

For **8 concurrent streams** on 12–16 GiB cards (`8×16k` at 8.41 GiB or `8×32k` at 11.05 GiB, 379 tok/s @ C8), see [12 GiB 8×16k / 8×32k](../qwen3.5-9b-q4kxl-12gib/) and the [Qwen3.5-9B small-card comparison](../../comparisons/qwen3.5-9b-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (8,430 MiB pinned externally → 7.28 GiB free VRAM), 61 GiB RAM, x86_64 |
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
keystone start deployment qwen35-9b-8gib --wait
```

## Measured through Keystone 0.2.3 (under 7.28 GiB free-VRAM cap)

All benchmarks use `temperature: 0` with default thinking enabled.

| | |
|---|---|
| Ready time, cold / warm | 3.78 s / 3.08 s |
| Decode, 0.5k / 2k / 8k / 15k prompt | **81.7 / 81.0 / 78.7 / 76.6** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 15k | 3,098 / 4,334 / 4,990 / 4,910 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 15k | 0.167 / 0.467 / 1.62 / 3.08 s |
| Concurrency aggregate (1 / 2 / **4** streams, 512 tok) | **80.9 / 72.8 / 236** tokens/s |
| Per-stream decode (1 / 2 / **4** streams) | 81.6 / 36.8 / **61.3** tokens/s |
| TTFT p50 (1 / 2 / 4 streams) | 0.072 / 0.177 / 0.328 s |
| Peak GPU memory (`llama-server`) | **6.90 GiB** (`7,068 MiB`, 380 MiB free under the 7.28 GiB cap), against 7 GiB GPU and 8 GiB RAM reserved |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

> [!NOTE]
> Under the same 7.28 GiB cap, `1×32k` fits at **6.09 GiB** (`6,234 MiB`, 1.2 GiB free) and `2×32k` fits at **6.79 GiB** (`6,956 MiB`, 492 MiB free). Each additional concurrent slot reserves DeltaNet recurrent state, so `4×16k` is the maximum full-GPU concurrency under 8 GiB.

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU without the free-VRAM cap (the checks cover behavior, not memory fit).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 98.9% / 98.7% | 0.54 → 0.15 s | pass at 12,898 tokens (TTFT 2.6 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto`. Thinking is on by default and arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking off:** send `chat_template_kwargs: {"enable_thinking": false}` per request; `reasoning_content` is then empty. `reasoning_effort: "none"` has the same effect; `"low"` changes nothing.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.

## Accuracy

Serves the identical pinned `Qwen3.5-9B-UD-Q4_K_XL.gguf` checkpoint (`3885219b`) and `q8_0` KV setting qualified in the [12 GiB recipe](../qwen3.5-9b-q4kxl-12gib/#accuracy): **Tools 30/30**, **HumanEval 152/164 (92.7%, 5 truncated = 3.05% — clears the AWQ incumbent's 89.14% accuracy and 5.24% truncation gates)**, **GSM8K 148/250** at a 4,096-token cap (`148/150 = 98.7%` on finished answers; 100 truncated under default thinking).
