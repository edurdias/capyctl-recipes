# Hy4-Flash IQ3_M-E4 (1×64k) · llama.cpp v1.1.0 · 1× NVIDIA GB10

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) | `hy4-flash-iq3me4-gb10` | 2026-12-12 | hardware=1x NVIDIA GB10 (128 GB unified memory), keystone=0.2.3, engine=llamacpp-1.1.0+1715275, gpu=GB10, quant=IQ3_M-E4 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 0.5k | 17.9 |
| 1k | 17.6 |
| 2k | 17.1 |
| 4k | 16.5 |
| 8k | 15.3 |
| 16k | 13.5 |
| 30k | 10.9 |

### Prompt processing (tok/s, higher is better)

| Context | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 0.5k | 475 |
| 1k | 583 |
| 2k | 655 |
| 4k | 659 |
| 8k | 649 |
| 16k | 619 |
| 30k | 614 |

### Time to first token (s, lower is better)

| Context | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 0.5k | 1.07 |
| 1k | 1.71 |
| 2k | 3.09 |
| 4k | 6.12 |
| 8k | 12.3 |
| 16k | 25.8 |
| 30k | 49.0 |

### Time per output token (ms, lower is better)

| Context | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 0.5k | 55.8 |
| 1k | 56.7 |
| 2k | 58.4 |
| 4k | 60.6 |
| 8k | 65.2 |
| 16k | 74.3 |
| 30k | 91.5 |

### Total time (s, lower is better)

| Context | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 0.5k | 8.17 |
| 1k | 8.91 |
| 2k | 10.5 |
| 4k | 13.8 |
| 8k | 20.5 |
| 16k | 35.2 |
| 30k | 60.7 |

### Peak memory (GiB, lower is better)

| Context | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 0.5k | 109 |
| 1k | 109 |
| 2k | 110 |
| 4k | 109 |
| 8k | 109 |
| 16k | 110 |
| 30k | 110 |

### Output bytes per second (B/s, higher is better)

| Context | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 0.5k | 91.2 |
| 1k | 87.6 |
| 2k | 84.0 |
| 4k | 81.2 |
| 8k | 74.8 |
| 16k | 65.1 |
| 30k | 53.0 |

## Concurrency

### Aggregate (tok/s)

| Streams | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 1 | 17.9 |

### Per stream (tok/s)

| Streams | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 1 | 18.1 |

### TTFT p50 (s)

| Streams | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 1 | 0.397 |

### TTFT p95 (s)

| Streams | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 1 | 0.398 |

### TPOT (ms)

| Streams | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 1 | 55.2 |

### Peak memory (GiB)

| Streams | Hy4-Flash IQ3_M-E4 (llama.cpp v1.1.0) |
|---|---|
| 1 | 109 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
