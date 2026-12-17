# Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 | `qwen38-27b-24gib` | 2026-12-11 | hardware=1x NVIDIA GB10 (128 GB unified memory), target_tier=24 GiB discrete (projected) |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 12.5 |
| 2k | 12.4 |
| 8k | 12.2 |
| 15k | 12.1 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 667 |
| 2k | 850 |
| 8k | 924 |
| 15k | 923 |

### Time to first token (s, lower is better)

| Context | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 0.738 |
| 2k | 2.38 |
| 8k | 8.73 |
| 15k | 16.4 |

### Time per output token (ms, lower is better)

| Context | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 79.9 |
| 2k | 80.3 |
| 8k | 81.6 |
| 15k | 83.0 |

### Total time (s, lower is better)

| Context | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 10.9 |
| 2k | 12.6 |
| 8k | 19.1 |
| 15k | 27.0 |

### Peak memory (GiB, lower is better)

| Context | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 30.8 |
| 2k | 30.7 |
| 8k | 30.4 |
| 15k | 30.2 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 65.4 |
| 2k | 63.0 |
| 8k | 58.1 |
| 15k | 58.0 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 12.4 |
| 2 | 25.3 |
| 4 | 46.6 |
| 8 | 78.5 |

### Per stream (tok/s)

| Streams | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 12.5 |
| 2 | 12.8 |
| 4 | 12.0 |
| 8 | 10.0 |

### TTFT p50 (s)

| Streams | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 0.345 |
| 2 | 0.614 |
| 4 | 1.26 |
| 8 | 1.05 |

### TTFT p95 (s)

| Streams | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 0.346 |
| 2 | 0.617 |
| 4 | 1.34 |
| 8 | 1.31 |

### TPOT (ms)

| Streams | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 79.9 |
| 2 | 77.9 |
| 4 | 83.6 |
| 8 | 100.0 |

### Peak memory (GiB)

| Streams | Qwen3.8-27B UD-Q4_K_M (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 30.3 |
| 2 | 30.4 |
| 4 | 30.9 |
| 8 | 29.3 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
