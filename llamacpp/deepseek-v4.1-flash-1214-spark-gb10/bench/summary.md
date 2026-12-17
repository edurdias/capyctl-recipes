# DeepSeek-V4.1-Flash-1214 Spark-110G on llama.cpp 1.1.1-dev (1× NVIDIA GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k).

| Series | Model | Measured | Meta |
|---|---|---|---|
| DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) | `deepseek-v41-flash-1214-spark-gb10` | 2026-12-15 | hardware=1× NVIDIA GB10 (121.7 GiB usable unified memory), keystone=0.3.2, engine=llama.cpp 1.1.1-dev (0da2b84) |

## Context sweep

### Generation (tok/s, higher is better)

| Context | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 0.5k | 18.0 |
| 1k | 17.8 |
| 2k | 17.7 |
| 4k | 17.6 |
| 8k | 17.7 |
| 16k | 17.6 |
| 24k | 17.7 |
| 30k | 17.7 |

### Prompt processing (tok/s, higher is better)

| Context | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 0.5k | 479 |
| 1k | 648 |
| 2k | 415 |
| 4k | 544 |
| 8k | 500 |
| 16k | 491 |
| 24k | 495 |
| 30k | 489 |

### Time to first token (s, lower is better)

| Context | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 0.5k | 1.03 |
| 1k | 1.53 |
| 2k | 4.84 |
| 4k | 7.46 |
| 8k | 16.2 |
| 16k | 33.0 |
| 24k | 48.6 |
| 30k | 61.4 |

### Time per output token (ms, lower is better)

| Context | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 0.5k | 55.5 |
| 1k | 56.1 |
| 2k | 56.5 |
| 4k | 56.7 |
| 8k | 56.6 |
| 16k | 56.7 |
| 24k | 56.6 |
| 30k | 56.6 |

### Total time (s, lower is better)

| Context | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 0.5k | 8.06 |
| 1k | 8.66 |
| 2k | 12.0 |
| 4k | 14.7 |
| 8k | 23.4 |
| 16k | 40.2 |
| 24k | 55.8 |
| 30k | 68.6 |

### Peak memory (GiB, lower is better)

| Context | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 0.5k | 119 |
| 1k | 119 |
| 2k | 119 |
| 4k | 119 |
| 8k | 119 |
| 16k | 119 |
| 24k | 119 |
| 30k | 119 |

### Output bytes per second (B/s, higher is better)

| Context | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 0.5k | 90.6 |
| 1k | 89.7 |
| 2k | 87.2 |
| 4k | 87.2 |
| 8k | 89.9 |
| 16k | 84.0 |
| 24k | 87.9 |
| 30k | 85.7 |

## Concurrency

### Aggregate (tok/s)

| Streams | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 1 | 17.9 |
| 2 | 30.7 |
| 4 | 46.9 |

### Per stream (tok/s)

| Streams | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 1 | 18.2 |
| 2 | 15.7 |
| 4 | 12.0 |

### TTFT p50 (s)

| Streams | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 1 | 0.383 |
| 2 | 0.730 |
| 4 | 1.21 |

### TTFT p95 (s)

| Streams | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 1 | 0.578 |
| 2 | 0.810 |
| 4 | 1.34 |

### TPOT (ms)

| Streams | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 1 | 55.0 |
| 2 | 63.7 |
| 4 | 83.1 |

### Peak memory (GiB)

| Streams | DeepSeek-V4.1-Flash-1214 Spark-110G (4×32k) |
|---|---|
| 1 | 118 |
| 2 | 119 |
| 4 | 119 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
