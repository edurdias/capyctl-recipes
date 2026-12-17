# GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2).

| Series | Model | Measured | Meta |
|---|---|---|---|
| GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | `gpt-oss-20b-12gib` | 2026-12-08 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 0.5k | 86.9 |
| 2k | 85.7 |
| 8k | 84.3 |
| 16k | 78.5 |
| 30k | 72.6 |

### Prompt processing (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 0.5k | 2,085 |
| 2k | 2,862 |
| 8k | 3,143 |
| 16k | 3,108 |
| 30k | 2,969 |

### Time to first token (s, lower is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 0.5k | 0.242 |
| 2k | 0.719 |
| 8k | 2.56 |
| 16k | 5.15 |
| 30k | 10.2 |

### Time per output token (ms, lower is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 0.5k | 11.5 |
| 2k | 11.7 |
| 8k | 11.9 |
| 16k | 12.7 |
| 30k | 13.8 |

### Total time (s, lower is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 0.5k | 1.71 |
| 2k | 2.20 |
| 8k | 4.07 |
| 16k | 6.77 |
| 30k | 11.9 |

### Peak memory (GiB, lower is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 0.5k | 10.8 |
| 2k | 10.8 |
| 8k | 10.8 |
| 16k | 10.8 |
| 30k | 10.8 |

### Output bytes per second (B/s, higher is better)

| Context | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 0.5k | 435 |
| 2k | 410 |
| 8k | 391 |
| 16k | 372 |
| 30k | 363 |

## Concurrency

### Aggregate (tok/s)

| Streams | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 1 | 83.2 |

### Per stream (tok/s)

| Streams | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 1 | 86.3 |

### TTFT p50 (s)

| Streams | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 1 | 0.214 |

### TTFT p95 (s)

| Streams | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 1 | 0.225 |

### TPOT (ms)

| Streams | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 1 | 11.6 |

### Peak memory (GiB)

| Streams | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) |
|---|---|
| 1 | 10.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
