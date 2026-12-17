# Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 | `gemma4-26b-24gib` | 2026-12-11 | hardware=1x NVIDIA GB10 (128 GB unified memory), target_tier=24 GiB discrete (projected) |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 74.0 |
| 2k | 71.1 |
| 8k | 64.9 |
| 16k | 57.3 |
| 30k | 48.1 |

### Prompt processing (tok/s, higher is better)

| Context | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 2,003 |
| 2k | 2,647 |
| 8k | 3,230 |
| 16k | 3,147 |
| 30k | 2,921 |

### Time to first token (s, lower is better)

| Context | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 0.261 |
| 2k | 0.768 |
| 8k | 2.50 |
| 16k | 5.13 |
| 30k | 10.3 |

### Time per output token (ms, lower is better)

| Context | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 13.5 |
| 2k | 14.1 |
| 8k | 15.4 |
| 16k | 17.5 |
| 30k | 20.8 |

### Total time (s, lower is better)

| Context | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 1.98 |
| 2k | 2.55 |
| 8k | 4.46 |
| 16k | 7.34 |
| 30k | 13.0 |

### Peak memory (GiB, lower is better)

| Context | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 28.1 |
| 2k | 27.6 |
| 8k | 27.7 |
| 16k | 28.0 |
| 30k | 28.7 |

### Output bytes per second (B/s, higher is better)

| Context | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 0.5k | 389 |
| 2k | 374 |
| 8k | 322 |
| 16k | 281 |
| 30k | 248 |

## Concurrency

### Aggregate (tok/s)

| Streams | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 74.2 |
| 2 | 70.0 |
| 4 | 106 |
| 8 | 186 |

### Per stream (tok/s)

| Streams | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 75.6 |
| 2 | 35.3 |
| 4 | 26.7 |
| 8 | 23.4 |

### TTFT p50 (s)

| Streams | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 0.132 |
| 2 | 0.150 |
| 4 | 0.126 |
| 8 | 0.172 |

### TTFT p95 (s)

| Streams | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 0.151 |
| 2 | 0.235 |
| 4 | 0.140 |
| 8 | 0.174 |

### TPOT (ms)

| Streams | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 13.2 |
| 2 | 28.3 |
| 4 | 37.4 |
| 8 | 42.7 |

### Peak memory (GiB)

| Streams | Gemma 4 26B-A4B QAT Q4_0 (8x32k, projected 24 GiB fit) · llama.cpp 1.1.0 · 1× NVIDIA GB10 |
|---|---|
| 1 | 28.6 |
| 2 | 24.7 |
| 4 | 25.6 |
| 8 | 26.6 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
