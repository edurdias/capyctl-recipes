# GLM-5.3-Flash UD-Q2_K_XL (llama.cpp v1.1.0, 1x GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with glm-5.3-flash-q2kxl-gb10.

| Series | Model | Measured | Meta |
|---|---|---|---|
| glm-5.3-flash-q2kxl-gb10 | `glm-5.3-flash-llamacpp-q2kxl` | 2026-12-11 | keystone=0.2.3, gpu=GB10 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | glm-5.3-flash-q2kxl-gb10 |
|---|---|
| 1k | 18.7 |
| 8k | 18.4 |
| 24k | 17.7 |

### Prompt processing (tok/s, higher is better)

| Context | glm-5.3-flash-q2kxl-gb10 |
|---|---|
| 1k | 397 |
| 8k | 491 |
| 24k | 436 |

### Time to first token (s, lower is better)

| Context | glm-5.3-flash-q2kxl-gb10 |
|---|---|
| 1k | 2.54 |
| 8k | 16.2 |
| 24k | 55.5 |

### Time per output token (ms, lower is better)

| Context | glm-5.3-flash-q2kxl-gb10 |
|---|---|
| 1k | 53.4 |
| 8k | 54.3 |
| 24k | 56.4 |

### Total time (s, lower is better)

| Context | glm-5.3-flash-q2kxl-gb10 |
|---|---|
| 1k | 9.32 |
| 8k | 23.1 |
| 24k | 62.7 |

### Output bytes per second (B/s, higher is better)

| Context | glm-5.3-flash-q2kxl-gb10 |
|---|---|
| 1k | 86.4 |
| 8k | 83.5 |
| 24k | 86.9 |

## Concurrency

### Aggregate (tok/s)

| Streams | glm-5.3-flash-q2kxl-gb10 |
|---|---|
| 1 | 17.4 |
| 2 | 25.8 |
| 4 | 33.3 |

### Per stream (tok/s)

| Streams | glm-5.3-flash-q2kxl-gb10 |
|---|---|
| 1 | 18.8 |
| 2 | 14.5 |
| 4 | 9.65 |

### TTFT p50 (s)

| Streams | glm-5.3-flash-q2kxl-gb10 |
|---|---|
| 1 | 0.592 |
| 2 | 1.07 |
| 4 | 2.15 |

### TTFT p95 (s)

| Streams | glm-5.3-flash-q2kxl-gb10 |
|---|---|
| 1 | 0.604 |
| 2 | 1.22 |
| 4 | 2.25 |

### TPOT (ms)

| Streams | glm-5.3-flash-q2kxl-gb10 |
|---|---|
| 1 | 53.1 |
| 2 | 68.7 |
| 4 | 104 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
