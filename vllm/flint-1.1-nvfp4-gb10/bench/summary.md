# flint-1.1-gb10

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with flint-1.1-gb10.

| Series | Model | Measured | Meta |
|---|---|---|---|
| flint-1.1-gb10 | `flint-1.1-gb10` | 2026-12-10 | keystone=0.2.3, gpu=GB10 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | flint-1.1-gb10 |
|---|---|
| 1k | 108 |
| 8k | 97.3 |
| 24k | 78.5 |
| 48k | 63.7 |
| 96k | 46.4 |

### Prompt processing (tok/s, higher is better)

| Context | flint-1.1-gb10 |
|---|---|
| 1k | 5,153 |
| 8k | 7,463 |
| 24k | 6,643 |
| 48k | 5,423 |
| 96k | 3,955 |

### Time to first token (s, lower is better)

| Context | flint-1.1-gb10 |
|---|---|
| 1k | 0.193 |
| 8k | 1.08 |
| 24k | 3.64 |
| 48k | 8.90 |
| 96k | 24.4 |

### Time per output token (ms, lower is better)

| Context | flint-1.1-gb10 |
|---|---|
| 1k | 9.22 |
| 8k | 10.3 |
| 24k | 12.7 |
| 48k | 15.7 |
| 96k | 21.6 |

### Total time (s, lower is better)

| Context | flint-1.1-gb10 |
|---|---|
| 1k | 1.37 |
| 8k | 2.38 |
| 24k | 5.26 |
| 48k | 10.9 |
| 96k | 27.2 |

### Peak memory (GiB, lower is better)

| Context | flint-1.1-gb10 |
|---|---|
| 1k | 62.9 |
| 8k | 62.9 |
| 24k | 62.9 |
| 48k | 62.9 |
| 96k | 62.9 |

### Output bytes per second (B/s, higher is better)

| Context | flint-1.1-gb10 |
|---|---|
| 1k | 532 |
| 8k | 487 |
| 24k | 404 |
| 48k | 326 |
| 96k | 233 |

## Concurrency

### Aggregate (tok/s)

| Streams | flint-1.1-gb10 |
|---|---|
| 1 | 108 |
| 2 | 161 |
| 4 | 247 |
| 8 | 337 |

### Per stream (tok/s)

| Streams | flint-1.1-gb10 |
|---|---|
| 1 | 110 |
| 2 | 82.1 |
| 4 | 62.9 |
| 8 | 42.8 |

### TTFT p50 (s)

| Streams | flint-1.1-gb10 |
|---|---|
| 1 | 0.085 |
| 2 | 0.132 |
| 4 | 0.167 |
| 8 | 0.210 |

### TTFT p95 (s)

| Streams | flint-1.1-gb10 |
|---|---|
| 1 | 0.106 |
| 2 | 0.148 |
| 4 | 0.202 |
| 8 | 0.255 |

### TPOT (ms)

| Streams | flint-1.1-gb10 |
|---|---|
| 1 | 9.09 |
| 2 | 12.2 |
| 4 | 15.9 |
| 8 | 23.4 |

### Peak memory (GiB)

| Streams | flint-1.1-gb10 |
|---|---|
| 1 | 62.9 |
| 2 | 62.9 |
| 4 | 62.9 |
| 8 | 62.9 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
