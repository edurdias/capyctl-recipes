# Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) | `qwen4-35b-a3b-48gib` | 2026-12-08 | keystone=0.2.3, engine=sglang-0.0.0.dev1+gb69214f35, gpu=NVIDIA GB10 128GB (PLE file offload, 48 GiB target), quant=NVFP4, drafter=RadixArk/Qwen4-35B-A3B-Dflash2@162f0a55c9d0649a91eaf7d4514df15f6c5c95c8, revision=b5e5f103d0413640b83981af5b9cb932fd0e6d53 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 0.5k | 44.8 |
| 2k | 46.4 |
| 8k | 44.2 |
| 16k | 45.6 |
| 32k | 45.5 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 0.5k | 1,293 |
| 2k | 2,394 |
| 8k | 2,654 |
| 16k | 715 |
| 32k | 204 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 0.5k | 0.433 |
| 2k | 0.849 |
| 8k | 3.04 |
| 16k | 28.4 |
| 32k | 169 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 0.5k | 22.3 |
| 2k | 21.6 |
| 8k | 22.9 |
| 16k | 22.0 |
| 32k | 22.0 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 0.5k | 3.27 |
| 2k | 3.59 |
| 8k | 5.95 |
| 16k | 31.2 |
| 32k | 172 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 0.5k | 53.6 |
| 2k | 53.6 |
| 8k | 54.5 |
| 16k | 54.2 |
| 32k | 54.3 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 0.5k | 218 |
| 2k | 230 |
| 8k | 215 |
| 16k | 221 |
| 32k | 227 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 1 | 60.2 |
| 2 | 79.5 |
| 4 | 102 |
| 8 | 162 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 1 | 62.1 |
| 2 | 40.5 |
| 4 | 28.2 |
| 8 | 21.5 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 1 | 0.219 |
| 2 | 0.169 |
| 4 | 0.159 |
| 8 | 0.197 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 1 | 0.276 |
| 2 | 0.183 |
| 4 | 0.168 |
| 8 | 0.217 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 1 | 16.1 |
| 2 | 24.7 |
| 4 | 35.5 |
| 8 | 46.5 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|
| 1 | 54.0 |
| 2 | 54.1 |
| 4 | 54.0 |
| 8 | 54.1 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
