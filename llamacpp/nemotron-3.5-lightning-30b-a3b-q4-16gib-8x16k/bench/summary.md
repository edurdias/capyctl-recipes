# nemotron-30b-16gib-8x16k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with nemotron-30b-16gib-8x16k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| nemotron-30b-16gib-8x16k | `nemotron-30b-16gib-8x16k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | nemotron-30b-16gib-8x16k |
|---|---|
| 0.5k | 72.0 |
| 2k | 70.9 |
| 8k | 68.8 |
| 15k | 67.3 |

### Prompt processing (tok/s, higher is better)

| Context | nemotron-30b-16gib-8x16k |
|---|---|
| 0.5k | 875 |
| 2k | 1,058 |
| 8k | 1,119 |
| 15k | 1,137 |

### Time to first token (s, lower is better)

| Context | nemotron-30b-16gib-8x16k |
|---|---|
| 0.5k | 0.577 |
| 2k | 1.91 |
| 8k | 7.13 |
| 15k | 13.2 |

### Time per output token (ms, lower is better)

| Context | nemotron-30b-16gib-8x16k |
|---|---|
| 0.5k | 13.9 |
| 2k | 14.1 |
| 8k | 14.5 |
| 15k | 14.9 |

### Total time (s, lower is better)

| Context | nemotron-30b-16gib-8x16k |
|---|---|
| 0.5k | 2.34 |
| 2k | 3.70 |
| 8k | 8.98 |
| 15k | 15.1 |

### Peak memory (GiB, lower is better)

| Context | nemotron-30b-16gib-8x16k |
|---|---|
| 0.5k | 14.7 |
| 2k | 14.7 |
| 8k | 14.7 |
| 15k | 14.8 |

### Output bytes per second (B/s, higher is better)

| Context | nemotron-30b-16gib-8x16k |
|---|---|
| 0.5k | 310 |
| 2k | 311 |
| 8k | 264 |
| 15k | 284 |

## Concurrency

### Aggregate (tok/s)

| Streams | nemotron-30b-16gib-8x16k |
|---|---|
| 1 | 68.7 |
| 2 | 81.3 |
| 4 | 99.6 |
| 8 | 130 |

### Per stream (tok/s)

| Streams | nemotron-30b-16gib-8x16k |
|---|---|
| 1 | 72.8 |
| 2 | 43.5 |
| 4 | 26.3 |
| 8 | 16.4 |

### TTFT p50 (s)

| Streams | nemotron-30b-16gib-8x16k |
|---|---|
| 1 | 0.433 |
| 2 | 0.782 |
| 4 | 1.13 |
| 8 | 0.485 |

### TTFT p95 (s)

| Streams | nemotron-30b-16gib-8x16k |
|---|---|
| 1 | 0.438 |
| 2 | 0.860 |
| 4 | 1.25 |
| 8 | 0.488 |

### TPOT (ms)

| Streams | nemotron-30b-16gib-8x16k |
|---|---|
| 1 | 13.7 |
| 2 | 23.0 |
| 4 | 38.0 |
| 8 | 60.9 |

### Peak memory (GiB)

| Streams | nemotron-30b-16gib-8x16k |
|---|---|
| 1 | 14.8 |
| 2 | 14.8 |
| 4 | 14.8 |
| 8 | 14.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
