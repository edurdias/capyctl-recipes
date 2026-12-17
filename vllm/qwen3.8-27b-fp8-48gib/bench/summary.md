# Qwen3.8-27B FP8 on vLLM 0.34.0 (48 GiB Ada)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) | `qwen3.8-27b-fp8-48gib` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 30.4 |
| 2k | 30.3 |
| 8k | 30.1 |
| 16k | 29.8 |
| 32k | 29.3 |
| 60k | 28.5 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 2,223 |
| 2k | 2,272 |
| 8k | 2,258 |
| 16k | 2,183 |
| 32k | 2,061 |
| 60k | 1,879 |

### Time to first token (s, lower is better)

| Context | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 0.220 |
| 2k | 0.890 |
| 8k | 3.54 |
| 16k | 7.34 |
| 32k | 15.7 |
| 60k | 32.3 |

### Time per output token (ms, lower is better)

| Context | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 32.9 |
| 2k | 32.9 |
| 8k | 33.2 |
| 16k | 33.5 |
| 32k | 34.1 |
| 60k | 35.1 |

### Total time (s, lower is better)

| Context | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 4.40 |
| 2k | 5.08 |
| 8k | 7.76 |
| 16k | 11.6 |
| 32k | 20.0 |
| 60k | 36.7 |

### Peak memory (GiB, lower is better)

| Context | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 37.5 |
| 2k | 37.5 |
| 8k | 37.5 |
| 16k | 37.5 |
| 32k | 37.5 |
| 60k | 37.5 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 160 |
| 2k | 155 |
| 8k | 143 |
| 16k | 140 |
| 32k | 141 |
| 60k | 130 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 30.2 |
| 2 | 58.5 |
| 4 | 115 |
| 8 | 226 |

### Per stream (tok/s)

| Streams | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 30.4 |
| 2 | 29.6 |
| 4 | 29.1 |
| 8 | 28.8 |

### TTFT p50 (s)

| Streams | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 0.107 |
| 2 | 0.210 |
| 4 | 0.243 |
| 8 | 0.406 |

### TTFT p95 (s)

| Streams | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 0.117 |
| 2 | 0.224 |
| 4 | 0.264 |
| 8 | 0.421 |

### TPOT (ms)

| Streams | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 32.9 |
| 2 | 33.8 |
| 4 | 34.3 |
| 8 | 34.7 |

### Peak memory (GiB)

| Streams | Qwen3.8-27B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 37.5 |
| 2 | 37.5 |
| 4 | 37.5 |
| 8 | 37.5 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
