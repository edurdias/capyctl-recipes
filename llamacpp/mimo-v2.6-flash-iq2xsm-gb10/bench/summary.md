# MiMo-V2.6-Flash IQ2_XS_M-v2.1 on llama.cpp v1.1.0 (1× NVIDIA GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10).

| Series | Model | Measured | Meta |
|---|---|---|---|
| llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) | `mimo-v2.6-flash-iq2xsm-gb10` | 2026-12-12 | keystone=0.2.3, gpu=1xGB10 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|
| 1k | 30.5 |
| 8k | 28.9 |
| 24k | 27.5 |

### Prompt processing (tok/s, higher is better)

| Context | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|
| 1k | 612 |
| 8k | 794 |
| 24k | 775 |

### Time to first token (s, lower is better)

| Context | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|
| 1k | 1.63 |
| 8k | 10.1 |
| 24k | 31.2 |

### Time per output token (ms, lower is better)

| Context | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|
| 1k | 32.8 |
| 8k | 34.7 |
| 24k | 36.4 |

### Total time (s, lower is better)

| Context | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|
| 1k | 5.80 |
| 8k | 14.5 |
| 24k | 35.8 |

### Output bytes per second (B/s, higher is better)

| Context | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|
| 1k | 156 |
| 8k | 133 |
| 24k | 130 |

## Concurrency

### Aggregate (tok/s)

| Streams | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|
| 1 | 28.8 |
| 2 | 28.1 |
| 4 | 47.9 |

### Per stream (tok/s)

| Streams | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|
| 1 | 31.5 |
| 2 | 15.3 |
| 4 | 13.5 |

### TTFT p50 (s)

| Streams | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|
| 1 | 0.410 |
| 2 | 0.781 |
| 4 | 1.26 |

### TTFT p95 (s)

| Streams | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|
| 1 | 0.426 |
| 2 | 0.821 |
| 4 | 1.34 |

### TPOT (ms)

| Streams | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|
| 1 | 31.7 |
| 2 | 65.4 |
| 4 | 74.1 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
