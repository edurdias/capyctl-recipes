# nemotron-30b-8gib-8x16k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with nemotron-30b-8gib-8x16k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| nemotron-30b-8gib-8x16k | `nemotron-30b-8gib-8x16k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | nemotron-30b-8gib-8x16k |
|---|---|
| 0.5k | 41.4 |
| 2k | 39.8 |
| 8k | 38.1 |
| 15k | 39.6 |

### Prompt processing (tok/s, higher is better)

| Context | nemotron-30b-8gib-8x16k |
|---|---|
| 0.5k | 369 |
| 2k | 434 |
| 8k | 475 |
| 15k | 480 |

### Time to first token (s, lower is better)

| Context | nemotron-30b-8gib-8x16k |
|---|---|
| 0.5k | 1.37 |
| 2k | 4.68 |
| 8k | 16.9 |
| 15k | 31.4 |

### Time per output token (ms, lower is better)

| Context | nemotron-30b-8gib-8x16k |
|---|---|
| 0.5k | 24.2 |
| 2k | 25.1 |
| 8k | 26.3 |
| 15k | 25.3 |

### Total time (s, lower is better)

| Context | nemotron-30b-8gib-8x16k |
|---|---|
| 0.5k | 4.43 |
| 2k | 7.87 |
| 8k | 20.2 |
| 15k | 34.6 |

### Peak memory (GiB, lower is better)

| Context | nemotron-30b-8gib-8x16k |
|---|---|
| 0.5k | 6.71 |
| 2k | 6.71 |
| 8k | 6.72 |
| 15k | 6.72 |

### Output bytes per second (B/s, higher is better)

| Context | nemotron-30b-8gib-8x16k |
|---|---|
| 0.5k | 171 |
| 2k | 167 |
| 8k | 155 |
| 15k | 160 |

## Concurrency

### Aggregate (tok/s)

| Streams | nemotron-30b-8gib-8x16k |
|---|---|
| 1 | 36.9 |
| 2 | 45.1 |
| 4 | 47.7 |
| 8 | 59.4 |

### Per stream (tok/s)

| Streams | nemotron-30b-8gib-8x16k |
|---|---|
| 1 | 39.5 |
| 2 | 24.5 |
| 4 | 12.7 |
| 8 | 7.50 |

### TTFT p50 (s)

| Streams | nemotron-30b-8gib-8x16k |
|---|---|
| 1 | 0.968 |
| 2 | 1.85 |
| 4 | 2.69 |
| 8 | 0.753 |

### TTFT p95 (s)

| Streams | nemotron-30b-8gib-8x16k |
|---|---|
| 1 | 0.970 |
| 2 | 2.00 |
| 4 | 2.78 |
| 8 | 0.785 |

### TPOT (ms)

| Streams | nemotron-30b-8gib-8x16k |
|---|---|
| 1 | 25.3 |
| 2 | 40.7 |
| 4 | 78.9 |
| 8 | 133 |

### Peak memory (GiB)

| Streams | nemotron-30b-8gib-8x16k |
|---|---|
| 1 | 6.72 |
| 2 | 6.72 |
| 4 | 6.72 |
| 8 | 6.72 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
