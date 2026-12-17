# Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | `qwen35-9b-12gib` | 2026-12-08 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 81.1 |
| 2k | 81.9 |
| 8k | 79.2 |
| 15k | 77.3 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 3,056 |
| 2k | 4,559 |
| 8k | 5,004 |
| 15k | 4,944 |

### Time to first token (s, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 0.170 |
| 2k | 0.445 |
| 8k | 1.61 |
| 15k | 3.05 |

### Time per output token (ms, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 12.3 |
| 2k | 12.2 |
| 8k | 12.6 |
| 15k | 12.9 |

### Total time (s, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 1.74 |
| 2k | 2.01 |
| 8k | 3.21 |
| 15k | 4.70 |

### Peak memory (GiB, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 8.41 |
| 2k | 8.41 |
| 8k | 8.41 |
| 15k | 8.41 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 301 |
| 2k | 330 |
| 8k | 333 |
| 15k | 312 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 80.9 |
| 2 | 141 |
| 4 | 240 |
| 8 | 379 |

### Per stream (tok/s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 81.7 |
| 2 | 71.1 |
| 4 | 61.1 |
| 8 | 49.1 |

### TTFT p50 (s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 0.072 |
| 2 | 0.127 |
| 4 | 0.200 |
| 8 | 0.376 |

### TTFT p95 (s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 0.073 |
| 2 | 0.169 |
| 4 | 0.217 |
| 8 | 0.396 |

### TPOT (ms)

| Streams | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 12.2 |
| 2 | 14.1 |
| 4 | 16.4 |
| 8 | 20.4 |

### Peak memory (GiB)

| Streams | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 8.41 |
| 2 | 8.41 |
| 4 | 8.41 |
| 8 | 8.41 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
