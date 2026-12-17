# GPT-OSS-20B MXFP4 on vLLM 0.34.0 (24 GiB Ampere, BF16 KV)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere).

| Series | Model | Measured | Meta |
|---|---|---|---|
| GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) | `gpt-oss-20b-24gib` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 0.5k | 242 |
| 2k | 234 |
| 8k | 213 |
| 16k | 192 |
| 30k | 162 |

### Prompt processing (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 0.5k | 9,609 |
| 2k | 15,934 |
| 8k | 14,336 |
| 16k | 11,392 |
| 30k | 8,216 |

### Time to first token (s, lower is better)

| Context | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 0.5k | 0.053 |
| 2k | 0.130 |
| 8k | 0.557 |
| 16k | 1.40 |
| 30k | 3.67 |

### Time per output token (ms, lower is better)

| Context | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 0.5k | 4.13 |
| 2k | 4.27 |
| 8k | 4.69 |
| 16k | 5.22 |
| 30k | 6.15 |

### Total time (s, lower is better)

| Context | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 0.5k | 0.577 |
| 2k | 0.672 |
| 8k | 1.15 |
| 16k | 2.07 |
| 30k | 4.45 |

### Peak memory (GiB, lower is better)

| Context | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 0.5k | 19.3 |
| 2k | 19.3 |
| 8k | 19.3 |
| 16k | 19.3 |
| 30k | 19.3 |

### Output bytes per second (B/s, higher is better)

| Context | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 0.5k | 1,192 |
| 2k | 1,122 |
| 8k | 1,022 |
| 16k | 906 |
| 30k | 794 |

## Concurrency

### Aggregate (tok/s)

| Streams | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 1 | 237 |
| 2 | 400 |
| 4 | 633 |
| 8 | 991 |

### Per stream (tok/s)

| Streams | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 1 | 240 |
| 2 | 203 |
| 4 | 161 |
| 8 | 126 |

### TTFT p50 (s)

| Streams | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 1 | 0.032 |
| 2 | 0.044 |
| 4 | 0.054 |
| 8 | 0.072 |

### TTFT p95 (s)

| Streams | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 1 | 0.033 |
| 2 | 0.049 |
| 4 | 0.056 |
| 8 | 0.077 |

### TPOT (ms)

| Streams | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 1 | 4.17 |
| 2 | 4.91 |
| 4 | 6.22 |
| 8 | 7.94 |

### Peak memory (GiB)

| Streams | GPT-OSS-20B MXFP4 (vLLM 0.34.0, BF16 KV, Ampere) |
|---|---|
| 1 | 19.3 |
| 2 | 19.3 |
| 4 | 19.3 |
| 8 | 19.3 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
