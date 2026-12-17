# gemma4-26b-8gib-8x16k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with gemma4-26b-8gib-8x16k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| gemma4-26b-8gib-8x16k | `gemma4-26b-8gib-8x16k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | gemma4-26b-8gib-8x16k |
|---|---|
| 0.5k | 27.6 |
| 2k | 27.7 |
| 8k | 26.5 |
| 15k | 25.6 |

### Prompt processing (tok/s, higher is better)

| Context | gemma4-26b-8gib-8x16k |
|---|---|
| 0.5k | 453 |
| 2k | 557 |
| 8k | 641 |
| 15k | 662 |

### Time to first token (s, lower is better)

| Context | gemma4-26b-8gib-8x16k |
|---|---|
| 0.5k | 1.10 |
| 2k | 3.62 |
| 8k | 12.7 |
| 15k | 23.0 |

### Time per output token (ms, lower is better)

| Context | gemma4-26b-8gib-8x16k |
|---|---|
| 0.5k | 36.3 |
| 2k | 36.1 |
| 8k | 37.7 |
| 15k | 39.0 |

### Total time (s, lower is better)

| Context | gemma4-26b-8gib-8x16k |
|---|---|
| 0.5k | 5.69 |
| 2k | 8.21 |
| 8k | 17.4 |
| 15k | 27.9 |

### Peak memory (GiB, lower is better)

| Context | gemma4-26b-8gib-8x16k |
|---|---|
| 0.5k | 6.65 |
| 2k | 6.65 |
| 8k | 6.65 |
| 15k | 6.65 |

### Output bytes per second (B/s, higher is better)

| Context | gemma4-26b-8gib-8x16k |
|---|---|
| 0.5k | 142 |
| 2k | 154 |
| 8k | 138 |
| 15k | 131 |

## Concurrency

### Aggregate (tok/s)

| Streams | gemma4-26b-8gib-8x16k |
|---|---|
| 1 | 29.6 |
| 2 | 39.9 |
| 4 | 32.7 |
| 8 | 42.2 |

### Per stream (tok/s)

| Streams | gemma4-26b-8gib-8x16k |
|---|---|
| 1 | 31.0 |
| 2 | 20.1 |
| 4 | 8.22 |
| 8 | 5.32 |

### TTFT p50 (s)

| Streams | gemma4-26b-8gib-8x16k |
|---|---|
| 1 | 0.828 |
| 2 | 0.260 |
| 4 | 0.475 |
| 8 | 0.986 |

### TTFT p95 (s)

| Streams | gemma4-26b-8gib-8x16k |
|---|---|
| 1 | 0.828 |
| 2 | 1.68 |
| 4 | 0.538 |
| 8 | 0.993 |

### TPOT (ms)

| Streams | gemma4-26b-8gib-8x16k |
|---|---|
| 1 | 32.3 |
| 2 | 49.8 |
| 4 | 122 |
| 8 | 188 |

### Peak memory (GiB)

| Streams | gemma4-26b-8gib-8x16k |
|---|---|
| 1 | 6.65 |
| 2 | 6.65 |
| 4 | 6.65 |
| 8 | 6.65 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
