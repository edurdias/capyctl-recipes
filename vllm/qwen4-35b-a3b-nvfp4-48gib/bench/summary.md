# Qwen4-35B-A3B NVFP4 on stock vLLM 0.35.0 (48 GiB tier, 131k)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) | `qwen4-35b-a3b-nvfp4-48gib` | 2026-12-16 | keystone=0.4.0, engine=vllm-0.35.0, gpu=RTX-6000-Ada-48GB, model_repo=shardiolabs/Qwen4-35B-A3B-NVFP4, model_revision=beb441a3238ca0d713e3d51c920ff40e904ce6c9 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 0.5k | 121 |
| 1k | 121 |
| 2k | 119 |
| 4k | 119 |
| 8k | 120 |
| 16k | 119 |
| 32k | 119 |
| 60k | 118 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 0.5k | 4,042 |
| 1k | 7,505 |
| 2k | 12,695 |
| 4k | 9,822 |
| 8k | 5,756 |
| 16k | 6,080 |
| 32k | 9,068 |
| 60k | 9,548 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 0.5k | 0.122 |
| 1k | 0.132 |
| 2k | 0.159 |
| 4k | 0.411 |
| 8k | 1.39 |
| 16k | 2.67 |
| 32k | 3.58 |
| 60k | 6.35 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 0.5k | 8.25 |
| 1k | 8.27 |
| 2k | 8.40 |
| 4k | 8.42 |
| 8k | 8.33 |
| 16k | 8.38 |
| 32k | 8.40 |
| 60k | 8.50 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 0.5k | 1.17 |
| 1k | 1.18 |
| 2k | 1.23 |
| 4k | 1.48 |
| 8k | 2.45 |
| 16k | 3.73 |
| 32k | 4.64 |
| 60k | 7.43 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 0.5k | 36.4 |
| 1k | 36.4 |
| 2k | 36.4 |
| 4k | 36.4 |
| 8k | 36.4 |
| 16k | 36.4 |
| 32k | 36.4 |
| 60k | 36.4 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 0.5k | 596 |
| 1k | 587 |
| 2k | 564 |
| 4k | 585 |
| 8k | 572 |
| 16k | 605 |
| 32k | 576 |
| 60k | 583 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 1 | 117 |
| 2 | 196 |
| 4 | 353 |
| 8 | 563 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 1 | 120 |
| 2 | 104 |
| 4 | 92.8 |
| 8 | 73.3 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 1 | 0.136 |
| 2 | 0.311 |
| 4 | 0.289 |
| 8 | 0.314 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 1 | 0.150 |
| 2 | 1.61 |
| 4 | 0.305 |
| 8 | 0.325 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 1 | 8.30 |
| 2 | 9.59 |
| 4 | 10.8 |
| 8 | 13.6 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (48 GiB tier, 131k, 12 GiB FP8 KV) |
|---|---|
| 1 | 36.4 |
| 2 | 36.4 |
| 4 | 36.4 |
| 8 | 36.4 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
