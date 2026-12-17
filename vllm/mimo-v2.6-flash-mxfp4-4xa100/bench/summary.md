# MiMo-V2.6-Flash MXFP4 on stock vLLM 0.35.0 (4x A100 80GB, TP=4)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k).

| Series | Model | Measured | Meta |
|---|---|---|---|
| MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) | `mimo-v2.6-flash-mxfp4-4xa100` | 2026-12-16 | keystone=0.4.0, engine=vllm-0.35.0, gpu=4xA100-SXM4-80GB, model_repo=shardiolabs/MiMo-V2.6-Flash-RL-MXFP4, model_revision=6fdb1338d22106223bcd10e6cd1b5b3dcf0790a1 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 0.5k | 232 |
| 1k | 238 |
| 2k | 233 |
| 4k | 227 |
| 8k | 207 |
| 16k | 199 |
| 32k | 183 |
| 48k | 169 |

### Prompt processing (tok/s, higher is better)

| Context | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 0.5k | 5,783 |
| 1k | 8,081 |
| 2k | 9,802 |
| 4k | 10,120 |
| 8k | 9,990 |
| 16k | 9,397 |
| 32k | 8,272 |
| 48k | 7,347 |

### Time to first token (s, lower is better)

| Context | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 0.5k | 0.089 |
| 1k | 0.124 |
| 2k | 0.208 |
| 4k | 0.399 |
| 8k | 0.804 |
| 16k | 1.70 |
| 32k | 3.90 |
| 48k | 6.57 |

### Time per output token (ms, lower is better)

| Context | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 0.5k | 4.31 |
| 1k | 4.20 |
| 2k | 4.29 |
| 4k | 4.41 |
| 8k | 4.82 |
| 16k | 5.03 |
| 32k | 5.46 |
| 48k | 5.92 |

### Total time (s, lower is better)

| Context | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 0.5k | 0.643 |
| 1k | 0.660 |
| 2k | 0.753 |
| 4k | 0.959 |
| 8k | 1.42 |
| 16k | 2.34 |
| 32k | 4.60 |
| 48k | 7.31 |

### Peak memory (GiB, lower is better)

| Context | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 0.5k | 54.4 |
| 1k | 54.4 |
| 2k | 54.4 |
| 4k | 54.4 |
| 8k | 54.4 |
| 16k | 54.4 |
| 32k | 54.4 |
| 48k | 54.4 |

### Output bytes per second (B/s, higher is better)

| Context | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 0.5k | 1,199 |
| 1k | 1,118 |
| 2k | 1,180 |
| 4k | 1,073 |
| 8k | 984 |
| 16k | 1,050 |
| 32k | 845 |
| 48k | 862 |

## Concurrency

### Aggregate (tok/s)

| Streams | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 1 | 228 |
| 2 | 374 |
| 4 | 605 |
| 8 | 890 |

### Per stream (tok/s)

| Streams | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 1 | 238 |
| 2 | 200 |
| 4 | 161 |
| 8 | 121 |

### TTFT p50 (s)

| Streams | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 1 | 0.090 |
| 2 | 0.135 |
| 4 | 0.177 |
| 8 | 0.189 |

### TTFT p95 (s)

| Streams | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 1 | 0.096 |
| 2 | 0.173 |
| 4 | 0.181 |
| 8 | 0.192 |

### TPOT (ms)

| Streams | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 1 | 4.21 |
| 2 | 5.00 |
| 4 | 6.21 |
| 8 | 8.26 |

### Peak memory (GiB)

| Streams | MiMo-V2.6-Flash MXFP4 stock vLLM 0.35.0 + MTP-1 (TP=4 A100 80GB, 131k) |
|---|---|
| 1 | 54.4 |
| 2 | 54.4 |
| 4 | 54.4 |
| 8 | 54.4 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
