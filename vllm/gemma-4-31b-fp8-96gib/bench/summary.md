# Gemma 4 31B FP8 BF16-KV on vLLM 0.34.0 (96-128 GiB, 131k C16)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) | `gemma4-31b-fp8-96gib` | 2026-12-11 | keystone=0.2.3, engine=vllm-0.34.0, gpu=NVIDIA GB10 128GB (sized for 96-128 GiB), quant=FP8-dynamic, kv_cache_dtype=auto, revision=260f2143947c491ee6c2885706df5564d80473b7 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 0.5k | 6.52 |
| 1k | 6.43 |
| 2k | 6.41 |
| 4k | 6.37 |
| 8k | 6.30 |
| 16k | 6.13 |
| 32k | 5.89 |
| 64k | 5.53 |

### Prompt processing (tok/s, higher is better)

| Context | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 0.5k | 1,621 |
| 1k | 1,841 |
| 2k | 1,684 |
| 4k | 1,593 |
| 8k | 1,448 |
| 16k | 1,222 |
| 32k | 930 |
| 64k | 569 |

### Time to first token (s, lower is better)

| Context | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 0.5k | 0.303 |
| 1k | 0.537 |
| 2k | 1.21 |
| 4k | 2.55 |
| 8k | 5.57 |
| 16k | 13.2 |
| 32k | 34.7 |
| 64k | 113 |

### Time per output token (ms, lower is better)

| Context | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 0.5k | 153 |
| 1k | 155 |
| 2k | 156 |
| 4k | 157 |
| 8k | 159 |
| 16k | 163 |
| 32k | 170 |
| 64k | 181 |

### Total time (s, lower is better)

| Context | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 0.5k | 19.8 |
| 1k | 20.3 |
| 2k | 21.0 |
| 4k | 22.5 |
| 8k | 25.7 |
| 16k | 33.9 |
| 32k | 56.3 |
| 64k | 136 |

### Peak memory (GiB, lower is better)

| Context | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 0.5k | 88.5 |
| 1k | 88.5 |
| 2k | 88.5 |
| 4k | 88.5 |
| 8k | 88.5 |
| 16k | 88.5 |
| 32k | 88.5 |
| 64k | 88.5 |

### Output bytes per second (B/s, higher is better)

| Context | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 0.5k | 35.6 |
| 1k | 35.2 |
| 2k | 35.0 |
| 4k | 33.1 |
| 8k | 33.2 |
| 16k | 31.6 |
| 32k | 31.5 |
| 64k | 29.8 |

## Concurrency

### Aggregate (tok/s)

| Streams | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 1 | 6.56 |
| 2 | 13.3 |
| 4 | 26.0 |
| 8 | 49.9 |
| 16 | 93.3 |

### Per stream (tok/s)

| Streams | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 1 | 6.56 |
| 2 | 6.67 |
| 4 | 6.51 |
| 8 | 6.26 |
| 16 | 5.87 |

### TTFT p50 (s)

| Streams | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 1 | 0.184 |
| 2 | 0.265 |
| 4 | 0.374 |
| 8 | 0.437 |
| 16 | 0.741 |

### TTFT p95 (s)

| Streams | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 1 | 0.184 |
| 2 | 0.348 |
| 4 | 0.385 |
| 8 | 0.546 |
| 16 | 0.744 |

### TPOT (ms)

| Streams | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 1 | 152 |
| 2 | 150 |
| 4 | 154 |
| 8 | 160 |
| 16 | 170 |

### Peak memory (GiB)

| Streams | Gemma 4 31B FP8 BF16-KV 131k C16 (vLLM 0.34.0, 96-128 GiB, GB10) |
|---|---|
| 1 | 88.5 |
| 2 | 88.5 |
| 4 | 88.6 |
| 8 | 88.5 |
| 16 | 88.5 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
