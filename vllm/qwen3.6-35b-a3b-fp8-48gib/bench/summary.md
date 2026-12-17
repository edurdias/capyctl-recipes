# Qwen3.6-35B-A3B FP8 on vLLM 0.34.0 (48 GiB Ada)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) | `qwen3.6-35b-a3b-fp8-48gib` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 176 |
| 2k | 175 |
| 8k | 173 |
| 16k | 170 |
| 32k | 165 |
| 60k | 158 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 4,674 |
| 2k | 9,921 |
| 8k | 10,484 |
| 16k | 11,106 |
| 32k | 11,696 |
| 60k | 10,306 |

### Time to first token (s, lower is better)

| Context | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 0.107 |
| 2k | 0.205 |
| 8k | 0.763 |
| 16k | 1.45 |
| 32k | 2.77 |
| 60k | 5.86 |

### Time per output token (ms, lower is better)

| Context | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 5.69 |
| 2k | 5.70 |
| 8k | 5.77 |
| 16k | 5.88 |
| 32k | 6.07 |
| 60k | 6.32 |

### Total time (s, lower is better)

| Context | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 0.830 |
| 2k | 0.929 |
| 8k | 1.50 |
| 16k | 2.19 |
| 32k | 3.55 |
| 60k | 6.66 |

### Peak memory (GiB, lower is better)

| Context | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 38.8 |
| 2k | 38.8 |
| 8k | 38.8 |
| 16k | 38.8 |
| 32k | 38.8 |
| 60k | 38.8 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 0.5k | 687 |
| 2k | 635 |
| 8k | 644 |
| 16k | 624 |
| 32k | 589 |
| 60k | 570 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 169 |
| 2 | 254 |
| 4 | 406 |
| 8 | 589 |

### Per stream (tok/s)

| Streams | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 175 |
| 2 | 135 |
| 4 | 106 |
| 8 | 75.9 |

### TTFT p50 (s)

| Streams | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 0.113 |
| 2 | 0.224 |
| 4 | 0.213 |
| 8 | 0.217 |

### TTFT p95 (s)

| Streams | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 0.124 |
| 2 | 0.247 |
| 4 | 0.222 |
| 8 | 0.220 |

### TPOT (ms)

| Streams | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 5.71 |
| 2 | 7.43 |
| 4 | 9.44 |
| 8 | 13.2 |

### Peak memory (GiB)

| Streams | Qwen3.6-35B-A3B FP8 (vLLM 0.34.0, 48 GiB Ada) |
|---|---|
| 1 | 38.8 |
| 2 | 38.8 |
| 4 | 38.8 |
| 8 | 38.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
