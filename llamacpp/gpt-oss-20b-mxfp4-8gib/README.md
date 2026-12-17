# GPT-OSS-20B MXFP4 on llama.cpp, 8 GiB (fast 1×32k)

Measured through published Keystone 0.2.3 on a 16 GB RTX 4090 Laptop GPU with **8,430 MiB** pinned in a separate CUDA process (`cudaMalloc(8192 MiB)` + CUDA context), leaving **7,451 MiB (7.28 GiB)** of free physical VRAM before launch. Keeps **12 of 24 MoE layers**, all attention, router, and a full **32,768-token `q8_0` KV cache** on the GPU (`--n-cpu-moe 12`), peaking at **6.90 GiB** (`7,062 MiB`, 386 MiB free under the 7.28 GiB ceiling).

For **8 concurrent streams** under the same 8 GiB cap, see the companion [8 GiB 8×16k C8 recipe](../gpt-oss-20b-mxfp4-8gib-8x16k/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (8,430 MiB pinned externally → 7.28 GiB free VRAM), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`ggml-org/gpt-oss-20b-GGUF`](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF) at `41e8a94d15d62070b36cf4553a0250717ecf46b8`, `gpt-oss-20b-MXFP4.gguf` (11.28 GiB) |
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
keystone start deployment gpt-oss-20b-8gib --wait
```

## Measured through Keystone 0.2.3 (under 7.28 GiB free-VRAM cap)

All benchmarks use `temperature: 0` and `reasoning_effort: low`.

| | |
|---|---|
| Ready time, cold / warm | 5.91 s / 4.82 s |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | **31.5 / 30.8 / 30.7 / 32.2 / 29.6** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 649 / 897 / 1,018 / 1,034 / 1,032 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.779 / 2.25 / 7.92 / 15.6 / 29.3 s |
| One stream, 512 tokens (3 rounds) | **30.1** tokens/s aggregate (31.2 per stream; TTFT p50 0.669 s, p95 1.00 s) |
| Peak GPU memory (`llama-server`) | **6.90 GiB** (`7,062 MiB`, 386 MiB free under the 7.28 GiB cap), against 7 GiB GPU and 20 GiB RAM reserved |
| Concurrency | 1 request at a time (`max_concurrent_requests: 1`, 32,768-token context) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU without the free-VRAM cap (the checks cover behavior, not memory fit).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 99.0% / 98.9% | 2.82 → 0.60 s | pass at 25,423 tokens (TTFT 23.4 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format deepseek`. Reasoning arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking cannot be turned off.** Use `reasoning_effort`: `low` (about 20 characters of reasoning on the test prompt), `medium` (the default, about 130) or `high` (about 190). `minimal` behaves as `low`; `none` and `enable_thinking: false` do not disable it. The "Thinking off" column is the `reasoning_effort: low` run.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.

## Accuracy

Serves the identical pinned `gpt-oss-20b-MXFP4.gguf` checkpoint (`41e8a94d`) and `q8_0` KV setting qualified in the [16 GiB recipe](../gpt-oss-20b-mxfp4-16gib/#accuracy) (differing only in CPU vs. GPU placement of 12 MoE layers): **GSM8K 239/250 (95.6%, 0 truncated)**, **Tools 30/30**, **HumanEval 153/164 (93.3%, 0 truncated)**.
