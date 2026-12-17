# Gemma 4 31B FP8 on vLLM 0.34.0 (48 GiB, 131k C8)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) | `gemma4-31b-fp8-48gib` | 2026-12-11 | keystone=0.2.3, engine=vllm-0.34.0, gpu=NVIDIA GB10 128GB (sized for 48 GiB), quant=FP8-dynamic, kv_cache_dtype=fp8, revision=260f2143947c491ee6c2885706df5564d80473b7 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 0.5k | 6.63 |
| 1k | 6.59 |
| 2k | 6.57 |
| 4k | 6.56 |
| 8k | 6.51 |
| 16k | 6.43 |
| 32k | 6.28 |
| 64k | 6.07 |

### Prompt processing (tok/s, higher is better)

| Context | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 0.5k | 1,634 |
| 1k | 1,887 |
| 2k | 1,811 |
| 4k | 1,768 |
| 8k | 1,679 |
| 16k | 1,519 |
| 32k | 1,268 |
| 64k | 953 |

### Time to first token (s, lower is better)

| Context | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 0.5k | 0.301 |
| 1k | 0.531 |
| 2k | 1.13 |
| 4k | 2.30 |
| 8k | 4.76 |
| 16k | 10.5 |
| 32k | 25.5 |
| 64k | 67.8 |

### Time per output token (ms, lower is better)

| Context | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 0.5k | 151 |
| 1k | 152 |
| 2k | 152 |
| 4k | 152 |
| 8k | 154 |
| 16k | 155 |
| 32k | 159 |
| 64k | 165 |

### Total time (s, lower is better)

| Context | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 0.5k | 19.5 |
| 1k | 19.8 |
| 2k | 20.5 |
| 4k | 21.7 |
| 8k | 24.3 |
| 16k | 30.3 |
| 32k | 45.8 |
| 64k | 88.8 |

### Peak memory (GiB, lower is better)

| Context | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 0.5k | 51.4 |
| 1k | 51.4 |
| 2k | 51.4 |
| 4k | 51.4 |
| 8k | 51.4 |
| 16k | 51.4 |
| 32k | 51.4 |
| 64k | 50.7 |

### Output bytes per second (B/s, higher is better)

| Context | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 0.5k | 36.6 |
| 1k | 36.3 |
| 2k | 34.5 |
| 4k | 34.2 |
| 8k | 35.3 |
| 16k | 35.0 |
| 32k | 34.4 |
| 64k | 32.1 |

## Concurrency

### Aggregate (tok/s)

| Streams | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 1 | 6.64 |
| 2 | 13.6 |
| 4 | 26.8 |
| 8 | 52.4 |

### Per stream (tok/s)

| Streams | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 1 | 6.65 |
| 2 | 6.79 |
| 4 | 6.73 |
| 8 | 6.58 |

### TTFT p50 (s)

| Streams | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 1 | 0.205 |
| 2 | 0.271 |
| 4 | 0.357 |
| 8 | 0.426 |

### TTFT p95 (s)

| Streams | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 1 | 0.209 |
| 2 | 0.357 |
| 4 | 0.360 |
| 8 | 0.434 |

### TPOT (ms)

| Streams | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 1 | 150 |
| 2 | 147 |
| 4 | 149 |
| 8 | 152 |

### Peak memory (GiB)

| Streams | Gemma 4 31B FP8 131k C8 (vLLM 0.34.0, 48 GiB, GB10) |
|---|---|
| 1 | 50.7 |
| 2 | 50.8 |
| 4 | 50.8 |
| 8 | 50.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
