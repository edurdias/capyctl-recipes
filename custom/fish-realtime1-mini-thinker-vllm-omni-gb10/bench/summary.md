# Fish Audio Realtime1-Mini-Thinker on vLLM-Omni 0.35.0 (1x GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton).

| Series | Model | Measured | Meta |
|---|---|---|---|
| vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | `fish-rt-thinker-vllm-fp8` | 2026-12-15 | keystone=0.3.2, engine=vllm-omni-0.35.0+8575b01, gpu=GB10, quantization=fp8-online, drafter=mtp-k1, model_repo=fishaudio/realtime1-mini-thinker, model_revision=ef956067ef3ec89fc59d9391719b5472854d8a59 |
| vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) | `fish-rt-thinker-vllm-bf16` | 2026-12-15 | keystone=0.3.2, engine=vllm-omni-0.35.0+8575b01, gpu=GB10, drafter=mtp-k1, model_repo=fishaudio/realtime1-mini-thinker, model_revision=ef956067ef3ec89fc59d9391719b5472854d8a59 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 0.5k | 66.8 | 45.2 (-32.3%) |
| 1k | 63.5 | 46.0 (-27.6%) |
| 2k | 65.7 | 45.6 (-30.5%) |
| 4k | 61.6 | 44.1 (-28.4%) |
| 8k | 60.7 | 43.0 (-29.2%) |
| 16k | 58.3 | 40.5 (-30.5%) |
| 24k | 55.2 | 39.0 (-29.4%) |
| 30k | 54.7 | 39.1 (-28.6%) |

### Prompt processing (tok/s, higher is better)

| Context | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 0.5k | 2,787 | 1,779 (-36.2%) |
| 1k | 4,074 | 2,600 (-36.2%) |
| 2k | 5,660 | 4,085 (-27.8%) |
| 4k | 6,421 | 4,931 (-23.2%) |
| 8k | 6,433 | 5,473 (-14.9%) |
| 16k | 5,656 | 4,830 (-14.6%) |
| 24k | 4,942 | 4,374 (-11.5%) |
| 30k | 4,504 | 3,975 (-11.8%) |

### Time to first token (s, lower is better)

| Context | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 0.5k | 0.180 | 0.291 (+62.0%) |
| 1k | 0.242 | 0.379 (+56.7%) |
| 2k | 0.359 | 0.501 (+39.8%) |
| 4k | 0.629 | 0.815 (+29.5%) |
| 8k | 1.24 | 1.46 (+17.4%) |
| 16k | 2.83 | 3.31 (+17.0%) |
| 24k | 4.89 | 5.54 (+13.3%) |
| 30k | 6.71 | 7.59 (+13.2%) |

### Time per output token (ms, lower is better)

| Context | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 0.5k | 15.0 | 22.1 (+47.7%) |
| 1k | 15.7 | 21.7 (+38.1%) |
| 2k | 15.2 | 21.9 (+44.0%) |
| 4k | 16.2 | 22.7 (+39.7%) |
| 8k | 16.5 | 23.3 (+41.3%) |
| 16k | 17.2 | 24.7 (+43.8%) |
| 24k | 18.1 | 25.7 (+41.6%) |
| 30k | 18.3 | 25.6 (+40.0%) |

### Total time (s, lower is better)

| Context | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 0.5k | 2.09 | 3.08 (+47.5%) |
| 1k | 2.24 | 3.14 (+40.1%) |
| 2k | 2.31 | 3.28 (+41.8%) |
| 4k | 2.68 | 3.70 (+37.9%) |
| 8k | 3.33 | 4.41 (+32.4%) |
| 16k | 5.04 | 6.45 (+27.9%) |
| 24k | 7.19 | 8.82 (+22.6%) |
| 30k | 9.04 | 10.8 (+19.8%) |

### Peak memory (GiB, lower is better)

| Context | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 0.5k | 88.3 | 114 (+29.1%) |
| 1k | 88.3 | 114 (+29.1%) |
| 2k | 88.4 | 114 (+29.0%) |
| 4k | 88.5 | 114 (+28.8%) |
| 8k | 88.8 | 115 (+29.9%) |
| 16k | 88.9 | 115 (+29.5%) |
| 24k | 89.0 | 114 (+28.1%) |
| 30k | 89.3 | 114 (+28.0%) |

### Output bytes per second (B/s, higher is better)

| Context | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 0.5k | 342 | 226 (-33.8%) |
| 1k | 307 | 226 (-26.4%) |
| 2k | 327 | 232 (-28.9%) |
| 4k | 298 | 218 (-26.7%) |
| 8k | 301 | 217 (-28.1%) |
| 16k | 291 | 200 (-31.3%) |
| 24k | 282 | 188 (-33.3%) |
| 30k | 256 | 181 (-29.1%) |

## Concurrency

### Aggregate (tok/s)

| Streams | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 1 | 64.2 | 44.5 (-30.6%) |
| 2 | 105 | 68.0 (-35.2%) |
| 4 | 150 | 92.6 (-38.2%) |
| 8 | 203 | 121 (-40.7%) |

### Per stream (tok/s)

| Streams | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 1 | 64.9 | 45.1 (-30.6%) |
| 2 | 53.9 | 34.6 (-35.9%) |
| 4 | 38.7 | 23.8 (-38.5%) |
| 8 | 26.2 | 15.6 (-40.5%) |

### TTFT p50 (s)

| Streams | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 1 | 0.110 | 0.170 (+55.1%) |
| 2 | 0.145 | 0.217 (+50.0%) |
| 4 | 0.227 | 0.273 (+20.5%) |
| 8 | 0.295 | 0.454 (+53.9%) |

### TTFT p95 (s)

| Streams | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 1 | 0.111 | 0.194 (+75.1%) |
| 2 | 0.178 | 0.223 (+25.3%) |
| 4 | 0.279 | 0.412 (+47.7%) |
| 8 | 0.301 | 0.460 (+52.8%) |

### TPOT (ms)

| Streams | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 1 | 15.4 | 22.2 (+44.1%) |
| 2 | 18.5 | 28.9 (+56.0%) |
| 4 | 25.9 | 42.1 (+62.7%) |
| 8 | 38.2 | 64.2 (+68.1%) |

### Peak memory (GiB)

| Streams | vLLM-Omni 0.35.0 Online FP8 + MTP (k=1, 64k, Triton) | vLLM-Omni 0.35.0 BF16 + MTP (k=1, 64k, Triton) |
|---|---|---|
| 1 | 89.8 | 112 (+25.0%) |
| 2 | 87.9 | 113 (+28.5%) |
| 4 | 88.6 | 114 (+28.9%) |
| 8 | 89.5 | 113 (+26.2%) |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
