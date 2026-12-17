# MiMo-V2.6-Flash MXFP4 on vLLM 0.34.0 + native MTP k=1 (2× NVIDIA GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10).

| Series | Model | Measured | Meta |
|---|---|---|---|
| vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | `mimo-v2.6-flash-mxfp4-2xgb10` | 2026-12-12 | keystone=0.2.3, gpu=2xGB10 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) |
|---|---|
| 1k | 36.6 |
| 8k | 37.2 |
| 24k | 36.9 |
| 48k | 35.1 |

### Prompt processing (tok/s, higher is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) |
|---|---|
| 1k | 1,726 |
| 8k | 2,293 |
| 24k | 1,985 |
| 48k | 1,635 |

### Time to first token (s, lower is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) |
|---|---|
| 1k | 0.582 |
| 8k | 3.49 |
| 24k | 12.2 |
| 48k | 29.7 |

### Time per output token (ms, lower is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) |
|---|---|
| 1k | 27.3 |
| 8k | 26.9 |
| 24k | 27.1 |
| 48k | 28.5 |

### Total time (s, lower is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) |
|---|---|
| 1k | 4.05 |
| 8k | 6.90 |
| 24k | 15.6 |
| 48k | 33.4 |

### Output bytes per second (B/s, higher is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) |
|---|---|
| 1k | 177 |
| 8k | 183 |
| 24k | 185 |
| 48k | 175 |

## Concurrency

### Aggregate (tok/s)

| Streams | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) |
|---|---|
| 1 | 36.8 |
| 2 | 53.2 |
| 4 | 73.9 |
| 8 | 102 |

### Per stream (tok/s)

| Streams | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) |
|---|---|
| 1 | 39.9 |
| 2 | 29.6 |
| 4 | 20.6 |
| 8 | 14.1 |

### TTFT p50 (s)

| Streams | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) |
|---|---|
| 1 | 0.263 |
| 2 | 0.412 |
| 4 | 0.537 |
| 8 | 0.707 |

### TTFT p95 (s)

| Streams | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) |
|---|---|
| 1 | 0.286 |
| 2 | 0.544 |
| 4 | 0.640 |
| 8 | 0.731 |

### TPOT (ms)

| Streams | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) |
|---|---|
| 1 | 25.1 |
| 2 | 33.8 |
| 4 | 48.6 |
| 8 | 70.7 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
