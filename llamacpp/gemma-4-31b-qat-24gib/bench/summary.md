# Gemma 4 31B QAT Q4_0 on llama.cpp 1.1.0 (24 GiB, 2x32k)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) | `gemma4-31b-24gib` | 2026-12-11 | keystone=0.2.3, engine=llamacpp-1.1.0+1715275, gpu=NVIDIA GB10 128GB (sized for 24 GiB), quant=Q4_0-QAT, kv_cache_dtype=q8_0, revision=59dde24573e7e61570dba08b18a2e1fe246955ed |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.5k | 11.8 |
| 1k | 11.6 |
| 2k | 11.4 |
| 4k | 11.1 |
| 8k | 10.7 |
| 16k | 9.90 |
| 30k | 8.77 |

### Prompt processing (tok/s, higher is better)

| Context | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.5k | 636 |
| 1k | 669 |
| 2k | 703 |
| 4k | 739 |
| 8k | 742 |
| 16k | 716 |
| 30k | 652 |

### Time to first token (s, lower is better)

| Context | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.5k | 0.779 |
| 1k | 1.48 |
| 2k | 2.89 |
| 4k | 5.43 |
| 8k | 10.8 |
| 16k | 22.3 |
| 30k | 46.2 |

### Time per output token (ms, lower is better)

| Context | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.5k | 84.6 |
| 1k | 86.3 |
| 2k | 87.5 |
| 4k | 89.7 |
| 8k | 93.6 |
| 16k | 101 |
| 30k | 114 |

### Total time (s, lower is better)

| Context | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.5k | 11.6 |
| 1k | 12.4 |
| 2k | 14.0 |
| 4k | 16.8 |
| 8k | 22.6 |
| 16k | 35.2 |
| 30k | 60.7 |

### Peak memory (GiB, lower is better)

| Context | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.5k | 27.2 |
| 1k | 28.0 |
| 2k | 28.5 |
| 4k | 28.6 |
| 8k | 28.6 |
| 16k | 28.6 |
| 30k | 28.6 |

### Output bytes per second (B/s, higher is better)

| Context | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.5k | 65.4 |
| 1k | 63.4 |
| 2k | 60.6 |
| 4k | 59.3 |
| 8k | 59.1 |
| 16k | 54.6 |
| 30k | 45.5 |

## Concurrency

### Aggregate (tok/s)

| Streams | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 11.8 |
| 2 | 22.8 |
| 4 | 22.9 |

### Per stream (tok/s)

| Streams | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 11.9 |
| 2 | 11.5 |
| 4 | 11.5 |

### TTFT p50 (s)

| Streams | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 0.230 |
| 2 | 0.358 |
| 4 | 22.8 |

### TTFT p95 (s)

| Streams | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 0.333 |
| 2 | 0.525 |
| 4 | 45.3 |

### TPOT (ms)

| Streams | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 84.0 |
| 2 | 86.8 |
| 4 | 86.8 |

### Peak memory (GiB)

| Streams | Gemma 4 31B QAT Q4_0 2x32k (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 27.0 |
| 2 | 27.0 |
| 4 | 27.0 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
