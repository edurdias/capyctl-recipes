# Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 | `gemma4-26b-a4b-keystone-nvfp4-vllm` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 0.5k | 70.3 |
| 2k | 67.7 |
| 8k | 67.7 |
| 16k | 62.9 |
| 32k | 62.9 |

### Prompt processing (tok/s, higher is better)

| Context | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 0.5k | 4,270 |
| 2k | 8,860 |
| 8k | 8,657 |
| 16k | 7,522 |
| 32k | 5,850 |

### Time to first token (s, lower is better)

| Context | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 0.5k | 0.115 |
| 2k | 0.229 |
| 8k | 0.932 |
| 16k | 2.14 |
| 32k | 5.52 |

### Time per output token (ms, lower is better)

| Context | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 0.5k | 14.2 |
| 2k | 14.8 |
| 8k | 14.8 |
| 16k | 15.9 |
| 32k | 15.9 |

### Total time (s, lower is better)

| Context | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 0.5k | 1.92 |
| 2k | 2.11 |
| 8k | 2.81 |
| 16k | 4.17 |
| 32k | 7.55 |

### Peak memory (GiB, lower is better)

| Context | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 0.5k | 74.0 |
| 2k | 74.0 |
| 8k | 74.0 |
| 16k | 74.1 |
| 32k | 74.3 |

### Output bytes per second (B/s, higher is better)

| Context | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 0.5k | 379 |
| 2k | 349 |
| 8k | 353 |
| 16k | 342 |
| 32k | 341 |

## Concurrency

### Aggregate (tok/s)

| Streams | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 1 | 72.7 |
| 2 | 132 |
| 4 | 196 |
| 8 | 298 |

### Per stream (tok/s)

| Streams | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 1 | 73.4 |
| 2 | 67.6 |
| 4 | 53.0 |
| 8 | 43.3 |

### TTFT p50 (s)

| Streams | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 1 | 0.080 |
| 2 | 0.100 |
| 4 | 0.154 |
| 8 | 0.181 |

### TTFT p95 (s)

| Streams | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 1 | 0.083 |
| 2 | 0.134 |
| 4 | 0.165 |
| 8 | 0.186 |

### TPOT (ms)

| Streams | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 1 | 13.6 |
| 2 | 14.8 |
| 4 | 18.9 |
| 8 | 23.1 |

### Peak memory (GiB)

| Streams | Gemma 4 26B-A4B NVFP4 · vLLM 0.34.0 MTP3 |
|---|---|
| 1 | 74.6 |
| 2 | 75.0 |
| 4 | 75.7 |
| 8 | 74.9 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
