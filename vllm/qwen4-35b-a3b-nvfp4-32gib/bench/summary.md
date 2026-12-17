# Qwen4-35B-A3B NVFP4 on stock vLLM 0.35.0 (32 GiB tier, 32k)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) | `qwen4-35b-a3b-nvfp4-32gib` | 2026-12-16 | keystone=0.4.0, engine=vllm-0.35.0, gpu=RTX-6000-Ada-48GB, model_repo=shardiolabs/Qwen4-35B-A3B-NVFP4, model_revision=beb441a3238ca0d713e3d51c920ff40e904ce6c9 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 121 |
| 1k | 121 |
| 2k | 119 |
| 4k | 119 |
| 8k | 119 |
| 16k | 120 |
| 24k | 120 |
| 30k | 119 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 3,451 |
| 1k | 6,945 |
| 2k | 13,259 |
| 4k | 11,209 |
| 8k | 9,204 |
| 16k | 7,714 |
| 24k | 7,799 |
| 30k | 8,353 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 0.148 |
| 1k | 0.142 |
| 2k | 0.154 |
| 4k | 0.361 |
| 8k | 0.885 |
| 16k | 2.07 |
| 24k | 3.09 |
| 30k | 3.62 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 8.24 |
| 1k | 8.25 |
| 2k | 8.37 |
| 4k | 8.40 |
| 8k | 8.40 |
| 16k | 8.35 |
| 24k | 8.36 |
| 30k | 8.39 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 1.19 |
| 1k | 1.19 |
| 2k | 1.22 |
| 4k | 1.43 |
| 8k | 1.95 |
| 16k | 3.14 |
| 24k | 4.15 |
| 30k | 4.68 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 28.4 |
| 1k | 28.4 |
| 2k | 28.4 |
| 4k | 28.4 |
| 8k | 28.4 |
| 16k | 28.4 |
| 24k | 28.4 |
| 30k | 28.4 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 597 |
| 1k | 576 |
| 2k | 578 |
| 4k | 584 |
| 8k | 565 |
| 16k | 600 |
| 24k | 595 |
| 30k | 594 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 1 | 117 |
| 2 | 198 |
| 4 | 352 |
| 8 | 566 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 1 | 121 |
| 2 | 105 |
| 4 | 93.2 |
| 8 | 73.9 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 1 | 0.145 |
| 2 | 0.288 |
| 4 | 0.315 |
| 8 | 0.316 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 1 | 0.183 |
| 2 | 1.61 |
| 4 | 0.347 |
| 8 | 0.323 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 1 | 8.28 |
| 2 | 9.56 |
| 4 | 10.7 |
| 8 | 13.5 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (32 GiB tier, 32k, 4 GiB FP8 KV) |
|---|---|
| 1 | 28.4 |
| 2 | 28.4 |
| 4 | 28.4 |
| 8 | 28.4 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
