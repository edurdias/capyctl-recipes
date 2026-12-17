# Qwen4-35B-A3B FP8 on stock vLLM 0.35.0 (48 GiB tier, 65k)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) | `qwen4-35b-a3b-fp8-48gib` | 2026-12-16 | keystone=0.4.0, engine=vllm-0.35.0, gpu=RTX-6000-Ada-48GB, model_repo=shardiolabs/Qwen4-35B-A3B-FP8, model_revision=27d06300363e4d46090bce88b551e66d9b79b52d |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 116 |
| 1k | 116 |
| 2k | 114 |
| 4k | 114 |
| 8k | 114 |
| 16k | 114 |
| 32k | 114 |
| 60k | 114 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 3,321 |
| 1k | 6,466 |
| 2k | 12,668 |
| 4k | 9,105 |
| 8k | 8,370 |
| 16k | 8,139 |
| 32k | 7,465 |
| 60k | 8,093 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 0.156 |
| 1k | 0.153 |
| 2k | 0.161 |
| 4k | 0.436 |
| 8k | 0.966 |
| 16k | 1.97 |
| 32k | 4.33 |
| 60k | 7.46 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 8.66 |
| 1k | 8.66 |
| 2k | 8.77 |
| 4k | 8.78 |
| 8k | 8.76 |
| 16k | 8.76 |
| 32k | 8.78 |
| 60k | 8.80 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 1.25 |
| 1k | 1.25 |
| 2k | 1.28 |
| 4k | 1.55 |
| 8k | 2.08 |
| 16k | 3.08 |
| 32k | 5.44 |
| 60k | 8.58 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 41.5 |
| 1k | 41.5 |
| 2k | 41.5 |
| 4k | 41.5 |
| 8k | 41.5 |
| 16k | 41.5 |
| 32k | 41.5 |
| 60k | 41.5 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 0.5k | 576 |
| 1k | 573 |
| 2k | 565 |
| 4k | 548 |
| 8k | 578 |
| 16k | 567 |
| 32k | 572 |
| 60k | 574 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 1 | 112 |
| 2 | 182 |
| 4 | 306 |
| 8 | 458 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 1 | 115 |
| 2 | 96.2 |
| 4 | 80.0 |
| 8 | 59.4 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 1 | 0.153 |
| 2 | 0.301 |
| 4 | 0.308 |
| 8 | 0.321 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 1 | 0.209 |
| 2 | 1.59 |
| 4 | 0.320 |
| 8 | 0.531 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 1 | 8.68 |
| 2 | 10.4 |
| 4 | 12.5 |
| 8 | 16.8 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B FP8 stock vLLM 0.35.0 (48 GiB tier, 65k, 4 GiB FP8 KV) |
|---|---|
| 1 | 41.5 |
| 2 | 41.5 |
| 4 | 41.5 |
| 8 | 41.5 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
