# GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12).

| Series | Model | Measured | Meta |
|---|---|---|---|
| GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | `gpt-oss-20b-8gib` | 2026-12-08 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 0.5k | 31.5 |
| 2k | 30.8 |
| 8k | 30.7 |
| 16k | 32.2 |
| 30k | 29.6 |

### Prompt processing (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 0.5k | 649 |
| 2k | 897 |
| 8k | 1,018 |
| 16k | 1,034 |
| 30k | 1,032 |

### Time to first token (s, lower is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 0.5k | 0.779 |
| 2k | 2.25 |
| 8k | 7.92 |
| 16k | 15.6 |
| 30k | 29.3 |

### Time per output token (ms, lower is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 0.5k | 31.8 |
| 2k | 32.5 |
| 8k | 32.6 |
| 16k | 31.1 |
| 30k | 33.7 |

### Total time (s, lower is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 0.5k | 4.79 |
| 2k | 6.38 |
| 8k | 12.1 |
| 16k | 19.6 |
| 30k | 33.5 |

### Peak memory (GiB, lower is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 0.5k | 6.89 |
| 2k | 6.89 |
| 8k | 6.90 |
| 16k | 6.90 |
| 30k | 6.90 |

### Output bytes per second (B/s, higher is better)

| Context | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 0.5k | 158 |
| 2k | 148 |
| 8k | 148 |
| 16k | 158 |
| 30k | 139 |

## Concurrency

### Aggregate (tok/s)

| Streams | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 1 | 30.1 |

### Per stream (tok/s)

| Streams | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 1 | 31.2 |

### TTFT p50 (s)

| Streams | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 1 | 0.669 |

### TTFT p95 (s)

| Streams | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 1 | 1.00 |

### TPOT (ms)

| Streams | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 1 | 32.0 |

### Peak memory (GiB)

| Streams | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) |
|---|---|
| 1 | 6.90 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
