# flint-1.1-32gib

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with flint-1.1-32gib.

| Series | Model | Measured | Meta |
|---|---|---|---|
| flint-1.1-32gib | `flint-1.1-32gib` | 2026-12-10 | keystone=0.2.3, gpu=GB10 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | flint-1.1-32gib |
|---|---|
| 1k | 109 |
| 8k | 98.8 |
| 24k | 82.3 |

### Prompt processing (tok/s, higher is better)

| Context | flint-1.1-32gib |
|---|---|
| 1k | 5,478 |
| 8k | 7,594 |
| 24k | 6,726 |

### Time to first token (s, lower is better)

| Context | flint-1.1-32gib |
|---|---|
| 1k | 0.183 |
| 8k | 1.06 |
| 24k | 3.60 |

### Time per output token (ms, lower is better)

| Context | flint-1.1-32gib |
|---|---|
| 1k | 9.18 |
| 8k | 10.1 |
| 24k | 12.1 |

### Total time (s, lower is better)

| Context | flint-1.1-32gib |
|---|---|
| 1k | 1.35 |
| 8k | 2.34 |
| 24k | 5.15 |

### Peak memory (GiB, lower is better)

| Context | flint-1.1-32gib |
|---|---|
| 1k | 30.9 |
| 8k | 30.9 |
| 24k | 30.9 |

### Output bytes per second (B/s, higher is better)

| Context | flint-1.1-32gib |
|---|---|
| 1k | 535 |
| 8k | 508 |
| 24k | 416 |

## Concurrency

### Aggregate (tok/s)

| Streams | flint-1.1-32gib |
|---|---|
| 1 | 109 |
| 2 | 162 |
| 4 | 246 |
| 8 | 334 |

### Per stream (tok/s)

| Streams | flint-1.1-32gib |
|---|---|
| 1 | 111 |
| 2 | 82.4 |
| 4 | 62.7 |
| 8 | 42.4 |

### TTFT p50 (s)

| Streams | flint-1.1-32gib |
|---|---|
| 1 | 0.074 |
| 2 | 0.127 |
| 4 | 0.165 |
| 8 | 0.195 |

### TTFT p95 (s)

| Streams | flint-1.1-32gib |
|---|---|
| 1 | 0.074 |
| 2 | 0.146 |
| 4 | 0.190 |
| 8 | 0.240 |

### TPOT (ms)

| Streams | flint-1.1-32gib |
|---|---|
| 1 | 9.03 |
| 2 | 12.1 |
| 4 | 15.9 |
| 8 | 23.6 |

### Peak memory (GiB)

| Streams | flint-1.1-32gib |
|---|---|
| 1 | 30.9 |
| 2 | 30.9 |
| 4 | 30.9 |
| 8 | 30.9 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
