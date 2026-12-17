# GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0.

| Series | Model | Measured | Meta |
|---|---|---|---|
| GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 | `gpt-oss-20b-keystone-vllm` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 58.9 |
| 2k | 58.6 |
| 8k | 57.5 |
| 16k | 56.0 |
| 32k | 53.5 |

### Prompt processing (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 3,224 |
| 2k | 6,737 |
| 8k | 7,707 |
| 16k | 7,314 |
| 32k | 6,271 |

### Time to first token (s, lower is better)

| Context | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 0.155 |
| 2k | 0.302 |
| 8k | 1.05 |
| 16k | 2.20 |
| 32k | 5.15 |

### Time per output token (ms, lower is better)

| Context | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 17.0 |
| 2k | 17.1 |
| 8k | 17.4 |
| 16k | 17.9 |
| 32k | 18.7 |

### Total time (s, lower is better)

| Context | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 2.31 |
| 2k | 2.47 |
| 8k | 3.25 |
| 16k | 4.47 |
| 32k | 7.52 |

### Peak memory (GiB, lower is better)

| Context | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 65.8 |
| 2k | 65.8 |
| 8k | 66.0 |
| 16k | 66.1 |
| 32k | 64.9 |

### Output bytes per second (B/s, higher is better)

| Context | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 0.5k | 291 |
| 2k | 281 |
| 8k | 276 |
| 16k | 240 |
| 32k | 253 |

## Concurrency

### Aggregate (tok/s)

| Streams | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 57.0 |
| 2 | 93.8 |
| 4 | 133 |
| 8 | 197 |

### Per stream (tok/s)

| Streams | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 57.7 |
| 2 | 47.6 |
| 4 | 33.7 |
| 8 | 24.9 |

### TTFT p50 (s)

| Streams | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 0.123 |
| 2 | 0.131 |
| 4 | 0.204 |
| 8 | 0.248 |

### TTFT p95 (s)

| Streams | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 0.126 |
| 2 | 0.187 |
| 4 | 0.207 |
| 8 | 0.263 |

### TPOT (ms)

| Streams | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 17.3 |
| 2 | 21.0 |
| 4 | 29.7 |
| 8 | 40.1 |

### Peak memory (GiB)

| Streams | GPT-OSS-20B MXFP4-FP8 · vLLM 0.34.0 |
|---|---|
| 1 | 64.2 |
| 2 | 65.0 |
| 4 | 66.0 |
| 8 | 64.5 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
