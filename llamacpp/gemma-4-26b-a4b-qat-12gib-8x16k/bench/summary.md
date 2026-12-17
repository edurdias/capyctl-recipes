# gemma4-26b-12gib-8x16k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with gemma4-26b-12gib-8x16k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| gemma4-26b-12gib-8x16k | `gemma4-26b-12gib-8x16k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | gemma4-26b-12gib-8x16k |
|---|---|
| 0.5k | 39.1 |
| 2k | 33.5 |
| 8k | 36.8 |
| 15k | 37.5 |

### Prompt processing (tok/s, higher is better)

| Context | gemma4-26b-12gib-8x16k |
|---|---|
| 0.5k | 689 |
| 2k | 835 |
| 8k | 971 |
| 15k | 1,017 |

### Time to first token (s, lower is better)

| Context | gemma4-26b-12gib-8x16k |
|---|---|
| 0.5k | 0.716 |
| 2k | 2.42 |
| 8k | 8.23 |
| 15k | 14.9 |

### Time per output token (ms, lower is better)

| Context | gemma4-26b-12gib-8x16k |
|---|---|
| 0.5k | 25.6 |
| 2k | 29.9 |
| 8k | 27.2 |
| 15k | 26.6 |

### Total time (s, lower is better)

| Context | gemma4-26b-12gib-8x16k |
|---|---|
| 0.5k | 3.96 |
| 2k | 6.28 |
| 8k | 11.6 |
| 15k | 18.2 |

### Peak memory (GiB, lower is better)

| Context | gemma4-26b-12gib-8x16k |
|---|---|
| 0.5k | 10.6 |
| 2k | 10.6 |
| 8k | 10.6 |
| 15k | 10.6 |

### Output bytes per second (B/s, higher is better)

| Context | gemma4-26b-12gib-8x16k |
|---|---|
| 0.5k | 199 |
| 2k | 182 |
| 8k | 184 |
| 15k | 190 |

## Concurrency

### Aggregate (tok/s)

| Streams | gemma4-26b-12gib-8x16k |
|---|---|
| 1 | 37.2 |
| 2 | 44.1 |
| 4 | 51.3 |
| 8 | 68.1 |

### Per stream (tok/s)

| Streams | gemma4-26b-12gib-8x16k |
|---|---|
| 1 | 38.7 |
| 2 | 22.2 |
| 4 | 12.9 |
| 8 | 8.57 |

### TTFT p50 (s)

| Streams | gemma4-26b-12gib-8x16k |
|---|---|
| 1 | 0.532 |
| 2 | 0.204 |
| 4 | 0.363 |
| 8 | 0.535 |

### TTFT p95 (s)

| Streams | gemma4-26b-12gib-8x16k |
|---|---|
| 1 | 0.540 |
| 2 | 1.10 |
| 4 | 0.378 |
| 8 | 0.593 |

### TPOT (ms)

| Streams | gemma4-26b-12gib-8x16k |
|---|---|
| 1 | 25.9 |
| 2 | 45.0 |
| 4 | 77.4 |
| 8 | 117 |

### Peak memory (GiB)

| Streams | gemma4-26b-12gib-8x16k |
|---|---|
| 1 | 10.6 |
| 2 | 10.6 |
| 4 | 10.6 |
| 8 | 10.6 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
