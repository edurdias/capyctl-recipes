# gemma4-26b-16gib-1x32k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with gemma4-26b-16gib-1x32k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| gemma4-26b-16gib-1x32k | `gemma4-26b-16gib-1x32k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | gemma4-26b-16gib-1x32k |
|---|---|
| 0.5k | 126 |
| 2k | 123 |
| 8k | 116 |
| 16k | 106 |
| 30k | 92.1 |

### Prompt processing (tok/s, higher is better)

| Context | gemma4-26b-16gib-1x32k |
|---|---|
| 0.5k | 3,979 |
| 2k | 4,606 |
| 8k | 5,600 |
| 16k | 5,327 |
| 30k | 4,856 |

### Time to first token (s, lower is better)

| Context | gemma4-26b-16gib-1x32k |
|---|---|
| 0.5k | 0.126 |
| 2k | 0.441 |
| 8k | 1.44 |
| 16k | 3.01 |
| 30k | 6.20 |

### Time per output token (ms, lower is better)

| Context | gemma4-26b-16gib-1x32k |
|---|---|
| 0.5k | 7.93 |
| 2k | 8.12 |
| 8k | 8.61 |
| 16k | 9.45 |
| 30k | 10.9 |

### Total time (s, lower is better)

| Context | gemma4-26b-16gib-1x32k |
|---|---|
| 0.5k | 1.13 |
| 2k | 1.48 |
| 8k | 2.53 |
| 16k | 4.22 |
| 30k | 7.60 |

### Peak memory (GiB, lower is better)

| Context | gemma4-26b-16gib-1x32k |
|---|---|
| 0.5k | 14.5 |
| 2k | 14.5 |
| 8k | 14.5 |
| 16k | 14.5 |
| 30k | 14.5 |

### Output bytes per second (B/s, higher is better)

| Context | gemma4-26b-16gib-1x32k |
|---|---|
| 0.5k | 650 |
| 2k | 643 |
| 8k | 586 |
| 16k | 533 |
| 30k | 469 |

## Concurrency

### Aggregate (tok/s)

| Streams | gemma4-26b-16gib-1x32k |
|---|---|
| 1 | 128 |

### Per stream (tok/s)

| Streams | gemma4-26b-16gib-1x32k |
|---|---|
| 1 | 129 |

### TTFT p50 (s)

| Streams | gemma4-26b-16gib-1x32k |
|---|---|
| 1 | 0.050 |

### TTFT p95 (s)

| Streams | gemma4-26b-16gib-1x32k |
|---|---|
| 1 | 0.051 |

### TPOT (ms)

| Streams | gemma4-26b-16gib-1x32k |
|---|---|
| 1 | 7.72 |

### Peak memory (GiB)

| Streams | gemma4-26b-16gib-1x32k |
|---|---|
| 1 | 14.5 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
