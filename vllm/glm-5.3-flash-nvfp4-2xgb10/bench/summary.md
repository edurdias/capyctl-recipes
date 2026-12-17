# GLM-5.3-Flash NVFP4 (vLLM 0.34.0 + MTP k=3, 2x GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with glm-5.3-flash-nvfp4-2xgb10.

| Series | Model | Measured | Meta |
|---|---|---|---|
| glm-5.3-flash-nvfp4-2xgb10 | `glm-5.3-flash-vllm-mtp-tp2` | 2026-12-11 | keystone=0.2.3, gpu=2xGB10 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 |
|---|---|
| 1k | 27.7 |
| 8k | 29.3 |
| 24k | 33.6 |
| 48k | 31.4 |

### Prompt processing (tok/s, higher is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 |
|---|---|
| 1k | 1,290 |
| 8k | 1,796 |
| 24k | 1,833 |
| 48k | 1,829 |

### Time to first token (s, lower is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 |
|---|---|
| 1k | 0.771 |
| 8k | 4.44 |
| 24k | 13.2 |
| 48k | 26.4 |

### Time per output token (ms, lower is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 |
|---|---|
| 1k | 36.1 |
| 8k | 34.1 |
| 24k | 29.7 |
| 48k | 31.8 |

### Total time (s, lower is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 |
|---|---|
| 1k | 5.35 |
| 8k | 8.87 |
| 24k | 17.0 |
| 48k | 30.6 |

### Output bytes per second (B/s, higher is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 |
|---|---|
| 1k | 131 |
| 8k | 133 |
| 24k | 147 |
| 48k | 158 |

## Concurrency

### Aggregate (tok/s)

| Streams | glm-5.3-flash-nvfp4-2xgb10 |
|---|---|
| 1 | 28.9 |
| 2 | 42.3 |
| 4 | 55.8 |
| 8 | 75.7 |

### Per stream (tok/s)

| Streams | glm-5.3-flash-nvfp4-2xgb10 |
|---|---|
| 1 | 31.8 |
| 2 | 23.0 |
| 4 | 15.7 |
| 8 | 10.9 |

### TTFT p50 (s)

| Streams | glm-5.3-flash-nvfp4-2xgb10 |
|---|---|
| 1 | 0.421 |
| 2 | 0.477 |
| 4 | 0.538 |
| 8 | 0.953 |

### TTFT p95 (s)

| Streams | glm-5.3-flash-nvfp4-2xgb10 |
|---|---|
| 1 | 0.429 |
| 2 | 0.491 |
| 4 | 0.853 |
| 8 | 1.85 |

### TPOT (ms)

| Streams | glm-5.3-flash-nvfp4-2xgb10 |
|---|---|
| 1 | 31.5 |
| 2 | 43.5 |
| 4 | 63.8 |
| 8 | 92.0 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
