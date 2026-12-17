# GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15).

| Series | Model | Measured | Meta |
|---|---|---|---|
| GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) | `gpt-oss-20b-8gib-8x16k` | 2026-12-08 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 0.5k | 31.0 |
| 2k | 31.9 |
| 8k | 28.2 |
| 15k | 26.3 |

### Prompt processing (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 0.5k | 574 |
| 2k | 668 |
| 8k | 840 |
| 15k | 856 |

### Time to first token (s, lower is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 0.5k | 0.873 |
| 2k | 3.04 |
| 8k | 9.61 |
| 15k | 17.7 |

### Time per output token (ms, lower is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 0.5k | 32.3 |
| 2k | 31.5 |
| 8k | 35.6 |
| 15k | 38.0 |

### Total time (s, lower is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 0.5k | 4.97 |
| 2k | 7.04 |
| 8k | 14.1 |
| 15k | 22.5 |

### Peak memory (GiB, lower is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 0.5k | 7.05 |
| 2k | 7.05 |
| 8k | 7.05 |
| 15k | 7.05 |

### Output bytes per second (B/s, higher is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 0.5k | 142 |
| 2k | 159 |
| 8k | 133 |
| 15k | 123 |

## Concurrency

### Aggregate (tok/s)

| Streams | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 1 | 27.1 |
| 2 | 26.8 |
| 4 | 35.4 |
| 8 | 38.2 |

### Per stream (tok/s)

| Streams | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 1 | 28.3 |
| 2 | 14.0 |
| 4 | 9.35 |
| 8 | 4.83 |

### TTFT p50 (s)

| Streams | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 1 | 0.786 |
| 2 | 1.75 |
| 4 | 3.12 |
| 8 | 1.42 |

### TTFT p95 (s)

| Streams | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 1 | 0.823 |
| 2 | 1.94 |
| 4 | 3.66 |
| 8 | 1.55 |

### TPOT (ms)

| Streams | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 1 | 35.4 |
| 2 | 73.2 |
| 4 | 108 |
| 8 | 207 |

### Peak memory (GiB)

| Streams | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|
| 1 | 7.05 |
| 2 | 7.05 |
| 4 | 7.05 |
| 8 | 7.05 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
