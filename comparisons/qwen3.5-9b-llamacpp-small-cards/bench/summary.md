# Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) vs Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) vs Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | `qwen35-9b-8gib` | 2026-12-08 | – |
| Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | `qwen35-9b-12gib` | 2026-12-08 | – |
| Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) | `qwen35-9b-12gib-8x32k` | 2026-12-08 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 0.5k | 81.7 | 81.1 (-0.8%) | 81.4 (-0.4%) |
| 2k | 81.0 | 81.9 (+1.1%) | 81.3 (+0.3%) |
| 8k | 78.7 | 79.2 (+0.6%) | 78.8 (+0.2%) |
| 15k | 76.6 | 77.3 (+1.0%) | – |
| 16k | – | – | 76.4 |
| 30k | – | – | 72.5 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 0.5k | 3,098 | 3,056 (-1.4%) | 3,075 (-0.7%) |
| 2k | 4,334 | 4,559 (+5.2%) | 4,443 (+2.5%) |
| 8k | 4,990 | 5,004 (+0.3%) | 5,007 (+0.3%) |
| 15k | 4,910 | 4,944 (+0.7%) | – |
| 16k | – | – | 4,921 |
| 30k | – | – | 4,611 |

### Time to first token (s, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 0.5k | 0.167 | 0.170 (+1.4%) | 0.170 (+1.8%) |
| 2k | 0.467 | 0.445 (-4.5%) | 0.455 (-2.6%) |
| 8k | 1.62 | 1.61 (-0.9%) | 1.61 (-0.5%) |
| 15k | 3.08 | 3.05 (-0.7%) | – |
| 16k | – | – | 3.28 |
| 30k | – | – | 6.55 |

### Time per output token (ms, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 0.5k | 12.2 | 12.3 (+0.8%) | 12.3 (+0.4%) |
| 2k | 12.3 | 12.2 (-1.1%) | 12.3 (-0.3%) |
| 8k | 12.7 | 12.6 (-0.6%) | 12.7 (-0.1%) |
| 15k | 13.1 | 12.9 (-1.0%) | – |
| 16k | – | – | 13.1 |
| 30k | – | – | 13.8 |

### Total time (s, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 0.5k | 1.72 | 1.74 (+0.8%) | 1.73 (+0.6%) |
| 2k | 2.03 | 2.01 (-1.4%) | 2.02 (-0.8%) |
| 8k | 3.23 | 3.21 (-0.8%) | 3.22 (-0.3%) |
| 15k | 4.72 | 4.70 (-0.5%) | – |
| 16k | – | – | 4.94 |
| 30k | – | – | 8.31 |

### Peak memory (GiB, lower is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 0.5k | 6.90 | 8.41 (+21.8%) | 11.1 (+60.1%) |
| 2k | 6.90 | 8.41 (+21.8%) | 11.1 (+60.1%) |
| 8k | 6.90 | 8.41 (+21.8%) | 11.1 (+60.1%) |
| 15k | 6.90 | 8.41 (+21.8%) | – |
| 16k | – | – | 11.1 |
| 30k | – | – | 11.1 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 0.5k | 303 | 301 (-0.7%) | 298 (-1.8%) |
| 2k | 327 | 330 (+1.1%) | 325 (-0.6%) |
| 8k | 335 | 333 (-0.6%) | 320 (-4.6%) |
| 15k | 309 | 312 (+1.0%) | – |
| 16k | – | – | 319 |
| 30k | – | – | 310 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 1 | 80.9 | 80.9 (+0.1%) | 80.6 (-0.3%) |
| 2 | 72.8 | 141 (+93.4%) | 140 (+91.9%) |
| 4 | 236 | 240 (+1.7%) | 131 (-44.6%) |
| 8 | – | 379 | 378 |

### Per stream (tok/s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 1 | 81.6 | 81.7 (+0.1%) | 81.4 (-0.3%) |
| 2 | 36.8 | 71.1 (+93.4%) | 70.9 (+92.9%) |
| 4 | 61.3 | 61.1 (-0.4%) | 33.1 (-46.0%) |
| 8 | – | 49.1 | 49.0 |

### TTFT p50 (s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 1 | 0.072 | 0.072 (+0.5%) | 0.075 (+4.2%) |
| 2 | 0.177 | 0.127 (-28.3%) | 0.134 (-24.3%) |
| 4 | 0.328 | 0.200 (-39.1%) | 0.222 (-32.4%) |
| 8 | – | 0.376 | 0.391 |

### TTFT p95 (s)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 1 | 0.116 | 0.073 (-37.2%) | 0.084 (-27.2%) |
| 2 | 0.189 | 0.169 (-10.2%) | 0.184 (-2.3%) |
| 4 | 0.338 | 0.217 (-36.0%) | 0.253 (-25.3%) |
| 8 | – | 0.396 | 0.408 |

### TPOT (ms)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 1 | 12.3 | 12.2 (-0.1%) | 12.3 (+0.3%) |
| 2 | 27.2 | 14.1 (-48.3%) | 14.1 (-48.2%) |
| 4 | 16.3 | 16.4 (+0.4%) | 30.2 (+85.1%) |
| 8 | – | 20.4 | 20.4 |

### Peak memory (GiB)

| Streams | Qwen3.5-9B UD-Q4_K_XL 8 GiB (4x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x16k Q8 KV) | Qwen3.5-9B UD-Q4_K_XL 12 GiB (8x32k Q8 KV) |
|---|---|---|---|
| 1 | 6.90 | 8.41 (+21.8%) | 11.1 (+60.1%) |
| 2 | 6.90 | 8.41 (+21.8%) | 11.1 (+60.1%) |
| 4 | 6.90 | 8.41 (+21.8%) | 11.1 (+60.1%) |
| 8 | – | 8.41 | 11.1 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
