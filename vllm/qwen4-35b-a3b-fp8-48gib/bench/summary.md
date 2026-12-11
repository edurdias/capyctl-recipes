# Qwen4-35B-A3B FP8 on vLLM nightly (48 GiB Ada)

Measured through CapyCTL with capyctl-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) | `qwen4-35b-a3b-fp8-48gib` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 0.5k | 122 |
| 2k | 120 |
| 8k | 120 |
| 16k | 120 |
| 32k | 120 |
| 60k | 119 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 0.5k | 4,376 |
| 2k | 15,650 |
| 8k | 11,151 |
| 16k | 11,635 |
| 32k | 10,572 |
| 60k | 10,675 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 0.5k | 0.117 |
| 2k | 0.129 |
| 8k | 0.719 |
| 16k | 1.38 |
| 32k | 3.06 |
| 60k | 5.68 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 0.5k | 8.19 |
| 2k | 8.31 |
| 8k | 8.33 |
| 16k | 8.32 |
| 32k | 8.31 |
| 60k | 8.40 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 0.5k | 1.16 |
| 2k | 1.19 |
| 8k | 1.78 |
| 16k | 2.44 |
| 32k | 4.12 |
| 60k | 6.75 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 0.5k | 41.4 |
| 2k | 41.4 |
| 8k | 41.4 |
| 16k | 41.4 |
| 32k | 41.4 |
| 60k | 41.4 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 0.5k | 578 |
| 2k | 564 |
| 8k | 581 |
| 16k | 589 |
| 32k | 547 |
| 60k | 617 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 1 | 119 |
| 2 | 205 |
| 4 | 325 |
| 8 | 482 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 1 | 122 |
| 2 | 107 |
| 4 | 84.1 |
| 8 | 61.7 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 1 | 0.120 |
| 2 | 0.214 |
| 4 | 0.218 |
| 8 | 0.223 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 1 | 0.338 |
| 2 | 0.234 |
| 4 | 0.224 |
| 8 | 0.225 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 1 | 8.21 |
| 2 | 9.37 |
| 4 | 11.9 |
| 8 | 16.2 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B FP8 (vLLM nightly, 48 GiB Ada) |
|---|---|
| 1 | 41.4 |
| 2 | 41.4 |
| 4 | 41.4 |
| 8 | 41.4 |

Produced by `capyctl-bench report`; settings and per-run spread are in report.html.
