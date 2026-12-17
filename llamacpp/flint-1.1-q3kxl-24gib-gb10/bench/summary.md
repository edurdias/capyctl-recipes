# flint-1.1-24gib

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with flint-1.1-24gib.

| Series | Model | Measured | Meta |
|---|---|---|---|
| flint-1.1-24gib | `flint-1.1-24gib` | 2026-12-10 | keystone=0.2.3, gpu=GB10 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | flint-1.1-24gib |
|---|---|
| 1k | 74.3 |
| 8k | 66.7 |
| 24k | 58.0 |

### Prompt processing (tok/s, higher is better)

| Context | flint-1.1-24gib |
|---|---|
| 1k | 2,878 |
| 8k | 3,461 |
| 24k | 3,275 |

### Time to first token (s, lower is better)

| Context | flint-1.1-24gib |
|---|---|
| 1k | 0.351 |
| 8k | 2.31 |
| 24k | 7.39 |

### Time per output token (ms, lower is better)

| Context | flint-1.1-24gib |
|---|---|
| 1k | 13.5 |
| 8k | 15.0 |
| 24k | 17.2 |

### Total time (s, lower is better)

| Context | flint-1.1-24gib |
|---|---|
| 1k | 2.06 |
| 8k | 4.22 |
| 24k | 9.58 |

### Peak memory (GiB, lower is better)

| Context | flint-1.1-24gib |
|---|---|
| 1k | 20.0 |
| 8k | 20.0 |
| 24k | 20.0 |

### Output bytes per second (B/s, higher is better)

| Context | flint-1.1-24gib |
|---|---|
| 1k | 363 |
| 8k | 342 |
| 24k | 287 |

## Concurrency

### Aggregate (tok/s)

| Streams | flint-1.1-24gib |
|---|---|
| 1 | 76.2 |
| 2 | 127 |
| 3 | 92.3 |
| 4 | 189 |

### Per stream (tok/s)

| Streams | flint-1.1-24gib |
|---|---|
| 1 | 77.3 |
| 2 | 65.0 |
| 3 | 31.3 |
| 4 | 48.8 |

### TTFT p50 (s)

| Streams | flint-1.1-24gib |
|---|---|
| 1 | 0.114 |
| 2 | 0.205 |
| 3 | 0.295 |
| 4 | 0.324 |

### TTFT p95 (s)

| Streams | flint-1.1-24gib |
|---|---|
| 1 | 0.122 |
| 2 | 0.216 |
| 3 | 0.321 |
| 4 | 0.333 |

### TPOT (ms)

| Streams | flint-1.1-24gib |
|---|---|
| 1 | 12.9 |
| 2 | 15.4 |
| 3 | 31.9 |
| 4 | 20.5 |

### Peak memory (GiB)

| Streams | flint-1.1-24gib |
|---|---|
| 1 | 20.0 |
| 2 | 20.0 |
| 3 | 20.0 |
| 4 | 20.0 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
