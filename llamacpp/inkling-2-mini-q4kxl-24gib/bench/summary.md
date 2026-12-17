# Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 | `inkling-2-mini-24gib` | 2026-12-11 | hardware=1x NVIDIA GB10 (128 GB unified memory), target_tier=24 GiB discrete (projected) |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 39.3 |
| 2k | 38.4 |
| 8k | 37.2 |
| 15k | 36.2 |

### Prompt processing (tok/s, higher is better)

| Context | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 651 |
| 2k | 608 |
| 8k | 540 |
| 15k | 462 |

### Time to first token (s, lower is better)

| Context | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 0.777 |
| 2k | 3.32 |
| 8k | 14.9 |
| 15k | 32.8 |

### Time per output token (ms, lower is better)

| Context | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 25.4 |
| 2k | 26.1 |
| 8k | 26.9 |
| 15k | 27.6 |

### Total time (s, lower is better)

| Context | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 4.01 |
| 2k | 6.63 |
| 8k | 18.3 |
| 15k | 36.3 |

### Peak memory (GiB, lower is better)

| Context | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 28.2 |
| 2k | 27.7 |
| 8k | 27.7 |
| 15k | 27.8 |

### Output bytes per second (B/s, higher is better)

| Context | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 183 |
| 2k | 181 |
| 8k | 168 |
| 15k | 161 |

## Concurrency

### Aggregate (tok/s)

| Streams | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 38.6 |
| 2 | 54.8 |
| 4 | 70.0 |
| 8 | 86.6 |

### Per stream (tok/s)

| Streams | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 39.3 |
| 2 | 28.2 |
| 4 | 18.0 |
| 8 | 10.9 |

### TTFT p50 (s)

| Streams | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 0.275 |
| 2 | 0.516 |
| 4 | 0.834 |
| 8 | 0.501 |

### TTFT p95 (s)

| Streams | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 0.277 |
| 2 | 0.540 |
| 4 | 0.857 |
| 8 | 0.516 |

### TPOT (ms)

| Streams | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 25.4 |
| 2 | 35.5 |
| 4 | 55.6 |
| 8 | 91.6 |

### Peak memory (GiB)

| Streams | Inkling 2 Mini UD-Q4_K_XL (8x16k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 27.8 |
| 2 | 27.6 |
| 4 | 27.4 |
| 8 | 26.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
