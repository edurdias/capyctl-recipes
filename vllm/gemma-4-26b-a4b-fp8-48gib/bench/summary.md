# Gemma 4 26B-A4B FP8 on vLLM 0.34.0 (48 GiB Ada)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) | `gemma-4-26b-a4b-fp8-48gib` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 141 |
| 2k | 138 |
| 8k | 132 |
| 16k | 127 |
| 32k | 120 |
| 60k | 116 |

### Prompt processing (tok/s, higher is better)

| Context | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 8,974 |
| 2k | 19,031 |
| 8k | 17,814 |
| 16k | 15,852 |
| 32k | 12,881 |
| 60k | 9,602 |

### Time to first token (s, lower is better)

| Context | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 0.056 |
| 2k | 0.107 |
| 8k | 0.450 |
| 16k | 1.01 |
| 32k | 2.51 |
| 60k | 6.30 |

### Time per output token (ms, lower is better)

| Context | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 7.09 |
| 2k | 7.22 |
| 8k | 7.58 |
| 16k | 7.88 |
| 32k | 8.34 |
| 60k | 8.62 |

### Total time (s, lower is better)

| Context | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 0.958 |
| 2k | 1.03 |
| 8k | 1.41 |
| 16k | 2.02 |
| 32k | 3.57 |
| 60k | 7.39 |

### Peak memory (GiB, lower is better)

| Context | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 34.0 |
| 2k | 34.0 |
| 8k | 34.0 |
| 16k | 34.0 |
| 32k | 34.0 |
| 60k | 34.0 |

### Output bytes per second (B/s, higher is better)

| Context | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 750 |
| 2k | 709 |
| 8k | 715 |
| 16k | 667 |
| 32k | 610 |
| 60k | 589 |

## Concurrency

### Aggregate (tok/s)

| Streams | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 140 |
| 2 | 216 |
| 4 | 331 |
| 8 | 504 |

### Per stream (tok/s)

| Streams | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 142 |
| 2 | 111 |
| 4 | 84.3 |
| 8 | 63.8 |

### TTFT p50 (s)

| Streams | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 0.051 |
| 2 | 0.104 |
| 4 | 0.097 |
| 8 | 0.101 |

### TTFT p95 (s)

| Streams | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 0.060 |
| 2 | 1.05 |
| 4 | 0.108 |
| 8 | 0.109 |

### TPOT (ms)

| Streams | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 7.05 |
| 2 | 9.04 |
| 4 | 11.9 |
| 8 | 15.7 |

### Peak memory (GiB)

| Streams | Gemma 4 26B-A4B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 34.0 |
| 2 | 34.0 |
| 4 | 34.0 |
| 8 | 34.0 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
