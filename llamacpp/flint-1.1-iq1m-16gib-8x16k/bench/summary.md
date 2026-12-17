# flint-1.1-16gib-iq1m-8x16k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with flint-1.1-16gib-iq1m-8x16k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| flint-1.1-16gib-iq1m-8x16k | `flint-1.1-16gib-iq1m-8x16k` | 2026-12-10 | keystone=0.2.3, gpu=RTX-4090-Laptop-16GB |

## Context sweep

### Generation (tok/s, higher is better)

| Context | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 0.5k | 146 |
| 2k | 139 |
| 8k | 131 |
| 14k | 122 |

### Prompt processing (tok/s, higher is better)

| Context | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 0.5k | 3,860 |
| 2k | 5,137 |
| 8k | 5,594 |
| 14k | 5,450 |

### Time to first token (s, lower is better)

| Context | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 0.5k | 0.127 |
| 2k | 0.396 |
| 8k | 1.44 |
| 14k | 2.58 |

### Time per output token (ms, lower is better)

| Context | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 0.5k | 6.87 |
| 2k | 7.19 |
| 8k | 7.61 |
| 14k | 8.18 |

### Total time (s, lower is better)

| Context | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 0.5k | 1.00 |
| 2k | 1.31 |
| 8k | 2.40 |
| 14k | 3.61 |

### Peak memory (GiB, lower is better)

| Context | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 0.5k | 13.3 |
| 2k | 13.3 |
| 8k | 13.3 |
| 14k | 13.3 |

### Output bytes per second (B/s, higher is better)

| Context | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 0.5k | 799 |
| 2k | 688 |
| 8k | 644 |
| 14k | 609 |

## Concurrency

### Aggregate (tok/s)

| Streams | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 1 | 148 |
| 2 | 257 |
| 4 | 347 |
| 8 | 495 |

### Per stream (tok/s)

| Streams | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 1 | 151 |
| 2 | 131 |
| 4 | 88.5 |
| 8 | 62.8 |

### TTFT p50 (s)

| Streams | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 1 | 0.063 |
| 2 | 0.084 |
| 4 | 0.114 |
| 8 | 0.130 |

### TTFT p95 (s)

| Streams | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 1 | 0.064 |
| 2 | 0.115 |
| 4 | 0.132 |
| 8 | 0.154 |

### TPOT (ms)

| Streams | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 1 | 6.64 |
| 2 | 7.63 |
| 4 | 11.3 |
| 8 | 15.9 |

### Peak memory (GiB)

| Streams | flint-1.1-16gib-iq1m-8x16k |
|---|---|
| 1 | 13.3 |
| 2 | 13.3 |
| 4 | 13.3 |
| 8 | 13.3 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
