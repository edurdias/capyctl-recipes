# Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | `qwen35-9b-8gib` | 2026-12-08 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 0.5k | 81.7 |
| 2k | 81.0 |
| 8k | 78.7 |
| 15k | 76.6 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 0.5k | 3,098 |
| 2k | 4,334 |
| 8k | 4,990 |
| 15k | 4,910 |

### Time to first token (s, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 0.5k | 0.167 |
| 2k | 0.467 |
| 8k | 1.62 |
| 15k | 3.08 |

### Time per output token (ms, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 0.5k | 12.2 |
| 2k | 12.3 |
| 8k | 12.7 |
| 15k | 13.1 |

### Total time (s, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 0.5k | 1.72 |
| 2k | 2.03 |
| 8k | 3.23 |
| 15k | 4.72 |

### Peak memory (GiB, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 0.5k | 6.90 |
| 2k | 6.90 |
| 8k | 6.90 |
| 15k | 6.90 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 0.5k | 303 |
| 2k | 327 |
| 8k | 335 |
| 15k | 309 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 1 | 80.9 |
| 2 | 72.8 |
| 4 | 236 |

### Per stream (tok/s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 1 | 81.6 |
| 2 | 36.8 |
| 4 | 61.3 |

### TTFT p50 (s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 1 | 0.072 |
| 2 | 0.177 |
| 4 | 0.328 |

### TTFT p95 (s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 1 | 0.116 |
| 2 | 0.189 |
| 4 | 0.338 |

### TPOT (ms)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 1 | 12.3 |
| 2 | 27.2 |
| 4 | 16.3 |

### Peak memory (GiB)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) |
|---|---|
| 1 | 6.90 |
| 2 | 6.90 |
| 4 | 6.90 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
