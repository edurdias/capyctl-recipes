# Gemma 4 31B NVFP4 on vLLM 0.34.0 (32 GiB, 64k C8)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) | `gemma4-31b-nvfp4-32gib` | 2026-12-11 | keystone=0.2.3, engine=vllm-0.34.0, gpu=NVIDIA GB10 128GB (sized for 32 GiB), quant=NVFP4, kv_cache_dtype=fp8, revision=254f13461ffbfd296c7bcf1e4d8e46abbde7ec80 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 0.5k | 10.7 |
| 1k | 10.6 |
| 2k | 10.5 |
| 4k | 10.5 |
| 8k | 10.4 |
| 16k | 10.2 |
| 32k | 9.78 |
| 60k | 9.35 |

### Prompt processing (tok/s, higher is better)

| Context | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 0.5k | 2,515 |
| 1k | 2,940 |
| 2k | 2,872 |
| 4k | 2,715 |
| 8k | 2,484 |
| 16k | 2,145 |
| 32k | 1,674 |
| 60k | 1,210 |

### Time to first token (s, lower is better)

| Context | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 0.5k | 0.198 |
| 1k | 0.340 |
| 2k | 0.711 |
| 4k | 1.50 |
| 8k | 3.21 |
| 16k | 7.47 |
| 32k | 19.3 |
| 60k | 50.1 |

### Time per output token (ms, lower is better)

| Context | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 0.5k | 93.8 |
| 1k | 94.7 |
| 2k | 95.1 |
| 4k | 95.5 |
| 8k | 96.6 |
| 16k | 98.5 |
| 32k | 102 |
| 60k | 107 |

### Total time (s, lower is better)

| Context | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 0.5k | 12.1 |
| 1k | 12.4 |
| 2k | 12.8 |
| 4k | 13.6 |
| 8k | 15.5 |
| 16k | 20.0 |
| 32k | 32.3 |
| 60k | 63.7 |

### Peak memory (GiB, lower is better)

| Context | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 0.5k | 38.7 |
| 1k | 38.7 |
| 2k | 38.7 |
| 4k | 38.7 |
| 8k | 38.7 |
| 16k | 38.7 |
| 32k | 38.7 |
| 60k | 38.7 |

### Output bytes per second (B/s, higher is better)

| Context | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 0.5k | 56.2 |
| 1k | 54.2 |
| 2k | 54.7 |
| 4k | 56.3 |
| 8k | 53.1 |
| 16k | 54.3 |
| 32k | 51.1 |
| 60k | 48.2 |

## Concurrency

### Aggregate (tok/s)

| Streams | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 1 | 10.7 |
| 2 | 22.2 |
| 4 | 43.6 |
| 8 | 84.0 |

### Per stream (tok/s)

| Streams | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 1 | 10.7 |
| 2 | 11.1 |
| 4 | 10.9 |
| 8 | 10.5 |

### TTFT p50 (s)

| Streams | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 1 | 0.113 |
| 2 | 0.164 |
| 4 | 0.239 |
| 8 | 0.291 |

### TTFT p95 (s)

| Streams | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 1 | 0.114 |
| 2 | 0.214 |
| 4 | 0.250 |
| 8 | 0.299 |

### TPOT (ms)

| Streams | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 1 | 93.4 |
| 2 | 89.7 |
| 4 | 91.5 |
| 8 | 94.8 |

### Peak memory (GiB)

| Streams | Gemma 4 31B NVFP4 64k C8 (vLLM 0.34.0, GB10) |
|---|---|
| 1 | 38.7 |
| 2 | 38.7 |
| 4 | 38.7 |
| 8 | 38.7 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
