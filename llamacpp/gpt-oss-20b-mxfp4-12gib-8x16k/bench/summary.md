# GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5).

| Series | Model | Measured | Meta |
|---|---|---|---|
| GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | `gpt-oss-20b-12gib-8x16k` | 2026-12-08 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 0.5k | 63.6 |
| 2k | 64.8 |
| 8k | 55.9 |
| 15k | 53.1 |

### Prompt processing (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 0.5k | 1,310 |
| 2k | 1,464 |
| 8k | 1,747 |
| 15k | 1,829 |

### Time to first token (s, lower is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 0.5k | 0.385 |
| 2k | 1.40 |
| 8k | 4.57 |
| 15k | 8.22 |

### Time per output token (ms, lower is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 0.5k | 15.7 |
| 2k | 15.4 |
| 8k | 17.9 |
| 15k | 18.8 |

### Total time (s, lower is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 0.5k | 2.39 |
| 2k | 3.36 |
| 8k | 6.85 |
| 15k | 10.6 |

### Peak memory (GiB, lower is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 0.5k | 11.0 |
| 2k | 11.0 |
| 8k | 11.0 |
| 15k | 11.0 |

### Output bytes per second (B/s, higher is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 0.5k | 305 |
| 2k | 303 |
| 8k | 260 |
| 15k | 240 |

## Concurrency

### Aggregate (tok/s)

| Streams | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 1 | 53.4 |
| 2 | 66.6 |
| 4 | 74.0 |
| 8 | 89.1 |

### Per stream (tok/s)

| Streams | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 1 | 55.3 |
| 2 | 34.6 |
| 4 | 19.2 |
| 8 | 11.3 |

### TTFT p50 (s)

| Streams | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 1 | 0.348 |
| 2 | 0.637 |
| 4 | 1.06 |
| 8 | 0.696 |

### TTFT p95 (s)

| Streams | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 1 | 0.371 |
| 2 | 0.662 |
| 4 | 1.19 |
| 8 | 0.729 |

### TPOT (ms)

| Streams | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 1 | 18.1 |
| 2 | 28.9 |
| 4 | 52.1 |
| 8 | 88.5 |

### Peak memory (GiB)

| Streams | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) |
|---|---|
| 1 | 11.0 |
| 2 | 11.0 |
| 4 | 11.0 |
| 8 | 11.0 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
