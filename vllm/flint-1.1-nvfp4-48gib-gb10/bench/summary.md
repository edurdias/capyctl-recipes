# flint-1.1-48gib

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with flint-1.1-48gib.

| Series | Model | Measured | Meta |
|---|---|---|---|
| flint-1.1-48gib | `flint-1.1-48gib` | 2026-12-10 | keystone=0.2.3, gpu=GB10 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | flint-1.1-48gib |
|---|---|
| 1k | 109 |
| 8k | 99.2 |
| 24k | 82.0 |
| 48k | 65.4 |

### Prompt processing (tok/s, higher is better)

| Context | flint-1.1-48gib |
|---|---|
| 1k | 5,474 |
| 8k | 7,580 |
| 24k | 6,692 |
| 48k | 5,457 |

### Time to first token (s, lower is better)

| Context | flint-1.1-48gib |
|---|---|
| 1k | 0.181 |
| 8k | 1.06 |
| 24k | 3.61 |
| 48k | 8.86 |

### Time per output token (ms, lower is better)

| Context | flint-1.1-48gib |
|---|---|
| 1k | 9.15 |
| 8k | 10.1 |
| 24k | 12.2 |
| 48k | 15.3 |

### Total time (s, lower is better)

| Context | flint-1.1-48gib |
|---|---|
| 1k | 1.34 |
| 8k | 2.34 |
| 24k | 5.16 |
| 48k | 10.8 |

### Peak memory (GiB, lower is better)

| Context | flint-1.1-48gib |
|---|---|
| 1k | 42.9 |
| 8k | 42.9 |
| 24k | 42.9 |
| 48k | 42.9 |

### Output bytes per second (B/s, higher is better)

| Context | flint-1.1-48gib |
|---|---|
| 1k | 546 |
| 8k | 512 |
| 24k | 409 |
| 48k | 328 |

## Concurrency

### Aggregate (tok/s)

| Streams | flint-1.1-48gib |
|---|---|
| 1 | 110 |
| 2 | 162 |
| 4 | 249 |
| 8 | 340 |

### Per stream (tok/s)

| Streams | flint-1.1-48gib |
|---|---|
| 1 | 111 |
| 2 | 82.7 |
| 4 | 63.4 |
| 8 | 43.2 |

### TTFT p50 (s)

| Streams | flint-1.1-48gib |
|---|---|
| 1 | 0.072 |
| 2 | 0.124 |
| 4 | 0.166 |
| 8 | 0.205 |

### TTFT p95 (s)

| Streams | flint-1.1-48gib |
|---|---|
| 1 | 0.072 |
| 2 | 0.133 |
| 4 | 0.168 |
| 8 | 0.207 |

### TPOT (ms)

| Streams | flint-1.1-48gib |
|---|---|
| 1 | 8.98 |
| 2 | 12.1 |
| 4 | 15.8 |
| 8 | 23.1 |

### Peak memory (GiB)

| Streams | flint-1.1-48gib |
|---|---|
| 1 | 42.9 |
| 2 | 42.9 |
| 4 | 42.9 |
| 8 | 42.9 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
