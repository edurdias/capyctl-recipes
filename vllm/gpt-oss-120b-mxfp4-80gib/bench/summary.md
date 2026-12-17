# GPT-OSS-120B MXFP4 on vLLM 0.34.0 (80 GiB Ampere, BF16 KV)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere).

| Series | Model | Measured | Meta |
|---|---|---|---|
| GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) | `gpt-oss-120b-80gib` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 0.5k | 170 |
| 2k | 163 |
| 8k | 147 |
| 16k | 132 |
| 32k | 109 |
| 64k | 80.5 |

### Prompt processing (tok/s, higher is better)

| Context | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 0.5k | 5,489 |
| 2k | 9,425 |
| 8k | 8,545 |
| 16k | 6,955 |
| 32k | 4,954 |
| 64k | 3,139 |

### Time to first token (s, lower is better)

| Context | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 0.5k | 0.091 |
| 2k | 0.217 |
| 8k | 0.934 |
| 16k | 2.30 |
| 32k | 6.52 |
| 64k | 20.6 |

### Time per output token (ms, lower is better)

| Context | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 0.5k | 5.89 |
| 2k | 6.15 |
| 8k | 6.79 |
| 16k | 7.59 |
| 32k | 9.21 |
| 64k | 12.4 |

### Total time (s, lower is better)

| Context | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 0.5k | 0.840 |
| 2k | 0.998 |
| 8k | 1.80 |
| 16k | 3.26 |
| 32k | 7.69 |
| 64k | 22.2 |

### Peak memory (GiB, lower is better)

| Context | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 0.5k | 73.8 |
| 2k | 73.8 |
| 8k | 73.8 |
| 16k | 73.8 |
| 32k | 73.8 |
| 64k | 73.8 |

### Output bytes per second (B/s, higher is better)

| Context | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 0.5k | 787 |
| 2k | 775 |
| 8k | 689 |
| 16k | 650 |
| 32k | 525 |
| 64k | 414 |

## Concurrency

### Aggregate (tok/s)

| Streams | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 1 | 166 |
| 2 | 266 |
| 4 | 404 |
| 8 | 576 |

### Per stream (tok/s)

| Streams | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 1 | 168 |
| 2 | 135 |
| 4 | 103 |
| 8 | 73.4 |

### TTFT p50 (s)

| Streams | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 1 | 0.050 |
| 2 | 0.072 |
| 4 | 0.096 |
| 8 | 0.141 |

### TTFT p95 (s)

| Streams | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 1 | 0.051 |
| 2 | 0.080 |
| 4 | 0.099 |
| 8 | 0.150 |

### TPOT (ms)

| Streams | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 1 | 5.95 |
| 2 | 7.39 |
| 4 | 9.73 |
| 8 | 13.6 |

### Peak memory (GiB)

| Streams | GPT-OSS-120B MXFP4 (vLLM 0.34.0, BF16 KV, 80 GiB Ampere) |
|---|---|
| 1 | 73.8 |
| 2 | 73.8 |
| 4 | 73.8 |
| 8 | 73.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
