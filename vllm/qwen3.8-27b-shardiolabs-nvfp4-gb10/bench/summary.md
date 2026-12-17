# Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 | `qwen38-27b-keystone-nvfp4-vllm` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 62.4 |
| 2k | 35.8 |
| 8k | 39.4 |
| 16k | 36.6 |
| 30k | 34.2 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 1,877 |
| 2k | 2,962 |
| 8k | 3,351 |
| 16k | 3,102 |
| 30k | 2,709 |

### Time to first token (s, lower is better)

| Context | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 0.262 |
| 2k | 0.686 |
| 8k | 2.41 |
| 16k | 5.20 |
| 30k | 11.1 |

### Time per output token (ms, lower is better)

| Context | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 17.0 |
| 2k | 28.2 |
| 8k | 25.6 |
| 16k | 28.4 |
| 30k | 30.1 |

### Total time (s, lower is better)

| Context | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 2.42 |
| 2k | 4.27 |
| 8k | 5.65 |
| 16k | 8.81 |
| 30k | 15.0 |

### Peak memory (GiB, lower is better)

| Context | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 48.7 |
| 2k | 48.9 |
| 8k | 49.0 |
| 16k | 49.1 |
| 30k | 49.5 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 321 |
| 2k | 177 |
| 8k | 195 |
| 16k | 165 |
| 30k | 160 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 38.5 |
| 2 | 65.0 |
| 4 | 115 |
| 8 | 178 |

### Per stream (tok/s)

| Streams | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 39.0 |
| 2 | 35.2 |
| 4 | 30.7 |
| 8 | 25.2 |

### TTFT p50 (s)

| Streams | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 0.199 |
| 2 | 0.267 |
| 4 | 0.370 |
| 8 | 0.477 |

### TTFT p95 (s)

| Streams | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 0.264 |
| 2 | 0.320 |
| 4 | 0.398 |
| 8 | 0.485 |

### TPOT (ms)

| Streams | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 25.6 |
| 2 | 28.5 |
| 4 | 32.6 |
| 8 | 39.7 |

### Peak memory (GiB)

| Streams | Qwen3.8-27B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 49.9 |
| 2 | 50.1 |
| 4 | 50.5 |
| 8 | 51.0 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
