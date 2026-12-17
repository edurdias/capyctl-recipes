# GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | `gpt-oss-20b-16gib` | 2026-12-08 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 151 |
| 2k | 148 |
| 8k | 139 |
| 15k | 130 |

### Prompt processing (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 4,239 |
| 2k | 5,349 |
| 8k | 6,162 |
| 15k | 5,986 |

### Time to first token (s, lower is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 0.119 |
| 2k | 0.386 |
| 8k | 1.30 |
| 15k | 2.53 |

### Time per output token (ms, lower is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 6.64 |
| 2k | 6.75 |
| 8k | 7.18 |
| 15k | 7.70 |

### Total time (s, lower is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 0.962 |
| 2k | 1.25 |
| 8k | 2.21 |
| 15k | 3.51 |

### Peak memory (GiB, lower is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 13.0 |
| 2k | 13.0 |
| 8k | 13.0 |
| 15k | 13.0 |

### Output bytes per second (B/s, higher is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 0.5k | 724 |
| 2k | 693 |
| 8k | 683 |
| 15k | 600 |

## Concurrency

### Aggregate (tok/s)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 146 |
| 2 | 201 |
| 4 | 253 |
| 8 | 324 |

### Per stream (tok/s)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 150 |
| 2 | 103 |
| 4 | 65.3 |
| 8 | 41.0 |

### TTFT p50 (s)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 0.079 |
| 2 | 0.134 |
| 4 | 0.206 |
| 8 | 0.164 |

### TTFT p95 (s)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 0.087 |
| 2 | 0.144 |
| 4 | 0.244 |
| 8 | 0.222 |

### TPOT (ms)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 6.69 |
| 2 | 9.70 |
| 4 | 15.3 |
| 8 | 24.4 |

### Peak memory (GiB)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) |
|---|---|
| 1 | 13.0 |
| 2 | 13.0 |
| 4 | 13.0 |
| 8 | 13.0 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
