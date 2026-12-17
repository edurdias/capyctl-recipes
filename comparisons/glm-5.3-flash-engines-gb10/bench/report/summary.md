# GLM-5.3-Flash on GB10: 2xGB10 NVFP4 + MTP (vLLM 0.34.0) vs 1xGB10 UD-Q2_K_XL (llama.cpp v1.1.0)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with glm-5.3-flash-nvfp4-2xgb10.

| Series | Model | Measured | Meta |
|---|---|---|---|
| glm-5.3-flash-nvfp4-2xgb10 | `glm-5.3-flash-vllm-mtp-tp2` | 2026-12-11 | keystone=0.2.3, gpu=2xGB10 |
| glm-5.3-flash-q2kxl-gb10 | `glm-5.3-flash-llamacpp-q2kxl` | 2026-12-11 | keystone=0.2.3, gpu=GB10 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 | glm-5.3-flash-q2kxl-gb10 |
|---|---|---|
| 1k | 27.7 | 18.7 (-32.4%) |
| 8k | 29.3 | 18.4 (-37.2%) |
| 24k | 33.6 | 17.7 (-47.3%) |
| 48k | 31.4 | – |

### Prompt processing (tok/s, higher is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 | glm-5.3-flash-q2kxl-gb10 |
|---|---|---|
| 1k | 1,290 | 397 (-69.2%) |
| 8k | 1,796 | 491 (-72.6%) |
| 24k | 1,833 | 436 (-76.2%) |
| 48k | 1,829 | – |

### Time to first token (s, lower is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 | glm-5.3-flash-q2kxl-gb10 |
|---|---|---|
| 1k | 0.771 | 2.54 (+229.0%) |
| 8k | 4.44 | 16.2 (+265.6%) |
| 24k | 13.2 | 55.5 (+321.9%) |
| 48k | 26.4 | – |

### Time per output token (ms, lower is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 | glm-5.3-flash-q2kxl-gb10 |
|---|---|---|
| 1k | 36.1 | 53.4 (+48.0%) |
| 8k | 34.1 | 54.3 (+59.4%) |
| 24k | 29.7 | 56.4 (+89.7%) |
| 48k | 31.8 | – |

### Total time (s, lower is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 | glm-5.3-flash-q2kxl-gb10 |
|---|---|---|
| 1k | 5.35 | 9.32 (+74.1%) |
| 8k | 8.87 | 23.1 (+161.1%) |
| 24k | 17.0 | 62.7 (+268.3%) |
| 48k | 30.6 | – |

### Output bytes per second (B/s, higher is better)

| Context | glm-5.3-flash-nvfp4-2xgb10 | glm-5.3-flash-q2kxl-gb10 |
|---|---|---|
| 1k | 131 | 86.4 (-34.1%) |
| 8k | 133 | 83.5 (-37.2%) |
| 24k | 147 | 86.9 (-40.8%) |
| 48k | 158 | – |

## Concurrency

### Aggregate (tok/s)

| Streams | glm-5.3-flash-nvfp4-2xgb10 | glm-5.3-flash-q2kxl-gb10 |
|---|---|---|
| 1 | 28.9 | 17.4 (-39.6%) |
| 2 | 42.3 | 25.8 (-39.0%) |
| 4 | 55.8 | 33.3 (-40.5%) |
| 8 | 75.7 | – |

### Per stream (tok/s)

| Streams | glm-5.3-flash-nvfp4-2xgb10 | glm-5.3-flash-q2kxl-gb10 |
|---|---|---|
| 1 | 31.8 | 18.8 (-40.7%) |
| 2 | 23.0 | 14.5 (-36.8%) |
| 4 | 15.7 | 9.65 (-38.5%) |
| 8 | 10.9 | – |

### TTFT p50 (s)

| Streams | glm-5.3-flash-nvfp4-2xgb10 | glm-5.3-flash-q2kxl-gb10 |
|---|---|---|
| 1 | 0.421 | 0.592 (+40.7%) |
| 2 | 0.477 | 1.07 (+125.1%) |
| 4 | 0.538 | 2.15 (+300.0%) |
| 8 | 0.953 | – |

### TTFT p95 (s)

| Streams | glm-5.3-flash-nvfp4-2xgb10 | glm-5.3-flash-q2kxl-gb10 |
|---|---|---|
| 1 | 0.429 | 0.604 (+40.7%) |
| 2 | 0.491 | 1.22 (+147.9%) |
| 4 | 0.853 | 2.25 (+164.1%) |
| 8 | 1.85 | – |

### TPOT (ms)

| Streams | glm-5.3-flash-nvfp4-2xgb10 | glm-5.3-flash-q2kxl-gb10 |
|---|---|---|
| 1 | 31.5 | 53.1 (+68.7%) |
| 2 | 43.5 | 68.7 (+58.2%) |
| 4 | 63.8 | 104 (+62.5%) |
| 8 | 92.0 | – |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
