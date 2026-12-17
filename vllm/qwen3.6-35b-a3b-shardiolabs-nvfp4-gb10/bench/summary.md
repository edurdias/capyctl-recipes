# Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 | `qwen3.6-35b-a3b-keystone-vllm` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 145 |
| 2k | 123 |
| 8k | 138 |
| 16k | 128 |
| 32k | 125 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 2,942 |
| 2k | 5,771 |
| 8k | 7,138 |
| 16k | 6,863 |
| 32k | 6,006 |

### Time to first token (s, lower is better)

| Context | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 0.173 |
| 2k | 0.350 |
| 8k | 1.13 |
| 16k | 2.35 |
| 32k | 5.38 |

### Time per output token (ms, lower is better)

| Context | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 7.08 |
| 2k | 8.12 |
| 8k | 7.25 |
| 16k | 7.80 |
| 32k | 8.01 |

### Total time (s, lower is better)

| Context | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 1.07 |
| 2k | 1.38 |
| 8k | 2.05 |
| 16k | 3.34 |
| 32k | 6.40 |

### Peak memory (GiB, lower is better)

| Context | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 61.5 |
| 2k | 61.5 |
| 8k | 61.5 |
| 16k | 61.6 |
| 32k | 61.7 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 0.5k | 583 |
| 2k | 459 |
| 8k | 498 |
| 16k | 457 |
| 32k | 437 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 136 |
| 2 | 199 |
| 4 | 250 |
| 8 | 341 |

### Per stream (tok/s)

| Streams | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 139 |
| 2 | 102 |
| 4 | 69.2 |
| 8 | 47.8 |

### TTFT p50 (s)

| Streams | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 0.084 |
| 2 | 0.136 |
| 4 | 0.197 |
| 8 | 0.270 |

### TTFT p95 (s)

| Streams | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 0.098 |
| 2 | 0.156 |
| 4 | 0.211 |
| 8 | 0.273 |

### TPOT (ms)

| Streams | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 7.21 |
| 2 | 9.78 |
| 4 | 14.5 |
| 8 | 20.9 |

### Peak memory (GiB)

| Streams | Qwen3.6-35B-A3B NVFP4 · vLLM 0.34.0 DFlash2 |
|---|---|
| 1 | 61.8 |
| 2 | 61.8 |
| 4 | 62.0 |
| 8 | 61.1 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
