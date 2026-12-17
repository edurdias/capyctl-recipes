# Qwen4-35B-A3B NVFP4 on stock vLLM 0.35.0 (80+ GiB tier, 262k)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) | `qwen4-35b-a3b-nvfp4-80gib` | 2026-12-16 | keystone=0.4.0, engine=vllm-0.35.0, gpu=A100-SXM4-80GB, model_repo=shardiolabs/Qwen4-35B-A3B-NVFP4, model_revision=beb441a3238ca0d713e3d51c920ff40e904ce6c9 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 0.5k | 128 |
| 1k | 128 |
| 2k | 127 |
| 4k | 126 |
| 8k | 126 |
| 16k | 126 |
| 32k | 126 |
| 64k | 125 |
| 110k | 124 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 0.5k | 4,572 |
| 1k | 2,534 |
| 2k | 13,236 |
| 4k | 10,903 |
| 8k | 10,099 |
| 16k | 9,577 |
| 32k | 11,150 |
| 64k | 11,049 |
| 110k | 11,053 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 0.5k | 0.112 |
| 1k | 0.389 |
| 2k | 0.154 |
| 4k | 0.366 |
| 8k | 0.792 |
| 16k | 1.69 |
| 32k | 2.91 |
| 64k | 5.85 |
| 110k | 10.0 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 0.5k | 7.79 |
| 1k | 7.79 |
| 2k | 7.89 |
| 4k | 7.91 |
| 8k | 7.91 |
| 16k | 7.91 |
| 32k | 7.94 |
| 64k | 7.97 |
| 110k | 8.04 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 0.5k | 1.10 |
| 1k | 1.40 |
| 2k | 1.16 |
| 4k | 1.37 |
| 8k | 1.80 |
| 16k | 2.70 |
| 32k | 3.92 |
| 64k | 6.86 |
| 110k | 11.1 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 0.5k | 58.6 |
| 1k | 58.6 |
| 2k | 58.6 |
| 4k | 58.6 |
| 8k | 58.6 |
| 16k | 58.6 |
| 32k | 58.6 |
| 64k | 58.6 |
| 110k | 58.6 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 0.5k | 635 |
| 1k | 635 |
| 2k | 613 |
| 4k | 613 |
| 8k | 642 |
| 16k | 609 |
| 32k | 619 |
| 64k | 627 |
| 110k | 582 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 1 | 124 |
| 2 | 223 |
| 4 | 412 |
| 8 | 693 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 1 | 128 |
| 2 | 118 |
| 4 | 108 |
| 8 | 90.4 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 1 | 0.133 |
| 2 | 0.247 |
| 4 | 0.252 |
| 8 | 0.262 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 1 | 2.27 |
| 2 | 2.06 |
| 4 | 3.54 |
| 8 | 10.1 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 1 | 7.79 |
| 2 | 8.49 |
| 4 | 9.22 |
| 8 | 11.1 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B NVFP4 stock vLLM 0.35.0 (80+ GiB tier, 262k, 32 GiB BF16 KV) |
|---|---|
| 1 | 58.6 |
| 2 | 58.6 |
| 4 | 58.6 |
| 8 | 58.6 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
