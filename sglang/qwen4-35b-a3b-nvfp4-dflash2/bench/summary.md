# Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | `qwen4-35b-a3b-gb10` | 2026-12-08 | keystone=0.2.3, engine=sglang-0.0.0.dev1+gb69214f35, gpu=NVIDIA GB10 128GB, quant=NVFP4, drafter=RadixArk/Qwen4-35B-A3B-Dflash2@162f0a55c9d0649a91eaf7d4514df15f6c5c95c8, revision=b5e5f103d0413640b83981af5b9cb932fd0e6d53 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 0.5k | 63.8 |
| 2k | 61.6 |
| 8k | 59.0 |
| 16k | 56.7 |
| 32k | 59.5 |
| 64k | 62.0 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 0.5k | 2,844 |
| 2k | 4,382 |
| 8k | 4,045 |
| 16k | 4,819 |
| 32k | 4,807 |
| 64k | 4,166 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 0.5k | 0.180 |
| 2k | 0.464 |
| 8k | 2.07 |
| 16k | 3.34 |
| 32k | 6.72 |
| 64k | 15.7 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 0.5k | 15.8 |
| 2k | 16.2 |
| 8k | 17.1 |
| 16k | 17.7 |
| 32k | 16.8 |
| 64k | 16.3 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 0.5k | 2.19 |
| 2k | 2.53 |
| 8k | 4.25 |
| 16k | 5.60 |
| 32k | 8.86 |
| 64k | 17.8 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 0.5k | 82.8 |
| 2k | 82.7 |
| 8k | 84.1 |
| 16k | 84.0 |
| 32k | 83.8 |
| 64k | 84.0 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 0.5k | 312 |
| 2k | 300 |
| 8k | 288 |
| 16k | 285 |
| 32k | 306 |
| 64k | 283 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 1 | 74.9 |
| 2 | 92.1 |
| 4 | 135 |
| 8 | 205 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 1 | 76.1 |
| 2 | 52.3 |
| 4 | 39.1 |
| 8 | 28.0 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 1 | 0.128 |
| 2 | 0.155 |
| 4 | 0.437 |
| 8 | 0.183 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 1 | 0.130 |
| 2 | 0.239 |
| 4 | 0.732 |
| 8 | 0.201 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 1 | 13.1 |
| 2 | 19.2 |
| 4 | 25.6 |
| 8 | 35.7 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) |
|---|---|
| 1 | 83.8 |
| 2 | 83.8 |
| 4 | 83.8 |
| 8 | 83.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
