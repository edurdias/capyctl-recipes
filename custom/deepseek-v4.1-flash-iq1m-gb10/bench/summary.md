# DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M on llama.cpp v1.1.0 (1× NVIDIA GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k).

| Series | Model | Measured | Meta |
|---|---|---|---|
| DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) | `deepseek-v41-flash-iq1m-gb10` | 2026-12-13 | hardware=1× NVIDIA GB10 (121.7 GiB usable unified memory), keystone=0.2.3, engine=llama.cpp v1.1.0 (1715275) |

## Context sweep

### Generation (tok/s, higher is better)

| Context | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 0.5k | 22.3 |
| 1k | 22.3 |
| 2k | 22.2 |
| 4k | 22.1 |
| 8k | 22.1 |
| 16k | 22.1 |
| 24k | 21.9 |
| 30k | 21.9 |

### Prompt processing (tok/s, higher is better)

| Context | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 0.5k | 329 |
| 1k | 381 |
| 2k | 382 |
| 4k | 380 |
| 8k | 368 |
| 16k | 362 |
| 24k | 357 |
| 30k | 364 |

### Time to first token (s, lower is better)

| Context | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 0.5k | 1.55 |
| 1k | 2.60 |
| 2k | 5.27 |
| 4k | 10.4 |
| 8k | 21.7 |
| 16k | 44.3 |
| 24k | 67.3 |
| 30k | 82.7 |

### Time per output token (ms, lower is better)

| Context | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 0.5k | 44.8 |
| 1k | 44.9 |
| 2k | 45.0 |
| 4k | 45.2 |
| 8k | 45.2 |
| 16k | 45.3 |
| 24k | 45.7 |
| 30k | 45.7 |

### Total time (s, lower is better)

| Context | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 0.5k | 7.22 |
| 1k | 8.31 |
| 2k | 11.0 |
| 4k | 16.2 |
| 8k | 27.5 |
| 16k | 50.1 |
| 24k | 73.2 |
| 30k | 88.5 |

### Peak memory (GiB, lower is better)

| Context | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 0.5k | 121 |
| 1k | 121 |
| 2k | 121 |
| 4k | 121 |
| 8k | 121 |
| 16k | 121 |
| 24k | 121 |
| 30k | 121 |

### Output bytes per second (B/s, higher is better)

| Context | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 0.5k | 112 |
| 1k | 112 |
| 2k | 114 |
| 4k | 115 |
| 8k | 114 |
| 16k | 113 |
| 24k | 112 |
| 30k | 111 |

## Concurrency

### Aggregate (tok/s)

| Streams | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 1 | 22.3 |
| 2 | 36.5 |
| 4 | 52.1 |

### Per stream (tok/s)

| Streams | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 1 | 22.6 |
| 2 | 18.7 |
| 4 | 13.5 |

### TTFT p50 (s)

| Streams | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 1 | 0.401 |
| 2 | 0.732 |
| 4 | 1.34 |

### TTFT p95 (s)

| Streams | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 1 | 0.404 |
| 2 | 0.804 |
| 4 | 1.57 |

### TPOT (ms)

| Streams | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 1 | 44.2 |
| 2 | 53.4 |
| 4 | 74.2 |

### Peak memory (GiB)

| Streams | DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M (4×32k) |
|---|---|
| 1 | 121 |
| 2 | 121 |
| 4 | 121 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
