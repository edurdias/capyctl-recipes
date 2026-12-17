# GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0.

| Series | Model | Measured | Meta |
|---|---|---|---|
| GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 | `gpt-oss-120b-keystone-vllm` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 45.0 |
| 2k | 45.7 |
| 8k | 43.7 |
| 16k | 42.6 |
| 32k | 40.3 |

### Prompt processing (tok/s, higher is better)

| Context | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 1,505 |
| 2k | 3,671 |
| 8k | 4,198 |
| 16k | 4,039 |
| 32k | 3,553 |

### Time to first token (s, lower is better)

| Context | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 0.333 |
| 2k | 0.554 |
| 8k | 1.92 |
| 16k | 3.99 |
| 32k | 9.09 |

### Time per output token (ms, lower is better)

| Context | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 22.2 |
| 2k | 21.9 |
| 8k | 22.9 |
| 16k | 23.5 |
| 32k | 24.8 |

### Total time (s, lower is better)

| Context | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 3.16 |
| 2k | 3.40 |
| 8k | 4.83 |
| 16k | 6.97 |
| 32k | 12.2 |

### Peak memory (GiB, lower is better)

| Context | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 86.3 |
| 2k | 86.4 |
| 8k | 86.3 |
| 16k | 86.5 |
| 32k | 86.5 |

### Output bytes per second (B/s, higher is better)

| Context | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 208 |
| 2k | 220 |
| 8k | 209 |
| 16k | 196 |
| 32k | 199 |

## Concurrency

### Aggregate (tok/s)

| Streams | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 43.5 |
| 2 | 65.1 |
| 4 | 86.5 |
| 8 | 110 |

### Per stream (tok/s)

| Streams | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 44.5 |
| 2 | 33.5 |
| 4 | 22.1 |
| 8 | 14.0 |

### TTFT p50 (s)

| Streams | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 0.282 |
| 2 | 0.459 |
| 4 | 0.529 |
| 8 | 0.771 |

### TTFT p95 (s)

| Streams | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 0.300 |
| 2 | 0.489 |
| 4 | 0.571 |
| 8 | 0.800 |

### TPOT (ms)

| Streams | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 22.5 |
| 2 | 29.9 |
| 4 | 45.3 |
| 8 | 71.3 |

### Peak memory (GiB)

| Streams | GPT-OSS-120B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 83.7 |
| 2 | 84.4 |
| 4 | 84.0 |
| 8 | 85.7 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
