# Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) | `qwen4-35b-a3b-24gib` | 2026-12-08 | keystone=0.2.3, engine=llamacpp-1.1.0+74e7f44, gpu=NVIDIA GB10 128GB (sized for 24 GiB), quant=UD-IQ4_XS, kv_cache_dtype=q8_0, revision=400b9113d44de8dfb8541a690aebbeaf8f597d3b |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 0.5k | 60.3 |
| 2k | 59.8 |
| 8k | 57.3 |
| 16k | 53.8 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 0.5k | 1,580 |
| 2k | 2,156 |
| 8k | 2,381 |
| 16k | 2,360 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 0.5k | 0.318 |
| 2k | 0.942 |
| 8k | 3.39 |
| 16k | 6.83 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 0.5k | 16.6 |
| 2k | 16.7 |
| 8k | 17.5 |
| 16k | 18.6 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 0.5k | 2.42 |
| 2k | 3.06 |
| 8k | 5.61 |
| 16k | 9.19 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 0.5k | 39.1 |
| 2k | 39.4 |
| 8k | 39.5 |
| 16k | 39.8 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 0.5k | 297 |
| 2k | 275 |
| 8k | 297 |
| 16k | 262 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 1 | 58.5 |
| 2 | 96.7 |
| 4 | 137 |
| 8 | 192 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 1 | 59.6 |
| 2 | 49.5 |
| 4 | 35.6 |
| 8 | 24.4 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 1 | 0.162 |
| 2 | 0.281 |
| 4 | 0.561 |
| 8 | 0.422 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 1 | 0.164 |
| 2 | 0.330 |
| 4 | 0.567 |
| 8 | 0.431 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 1 | 16.8 |
| 2 | 20.2 |
| 4 | 28.1 |
| 8 | 41.1 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B UD-IQ4_XS 8x16k Q8 KV (Keystone 0.2.3, llama.cpp 74e7f44, GB10) |
|---|---|
| 1 | 39.6 |
| 2 | 39.5 |
| 4 | 39.4 |
| 8 | 39.3 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
