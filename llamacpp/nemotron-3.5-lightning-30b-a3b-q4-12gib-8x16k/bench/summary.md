# nemotron-30b-12gib-8x16k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with nemotron-30b-12gib-8x16k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| nemotron-30b-12gib-8x16k | `nemotron-30b-12gib-8x16k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | nemotron-30b-12gib-8x16k |
|---|---|
| 0.5k | 50.0 |
| 2k | 52.0 |
| 8k | 48.9 |
| 15k | 48.7 |

### Prompt processing (tok/s, higher is better)

| Context | nemotron-30b-12gib-8x16k |
|---|---|
| 0.5k | 508 |
| 2k | 630 |
| 8k | 679 |
| 15k | 691 |

### Time to first token (s, lower is better)

| Context | nemotron-30b-12gib-8x16k |
|---|---|
| 0.5k | 0.967 |
| 2k | 3.19 |
| 8k | 11.7 |
| 15k | 21.9 |

### Time per output token (ms, lower is better)

| Context | nemotron-30b-12gib-8x16k |
|---|---|
| 0.5k | 20.0 |
| 2k | 19.2 |
| 8k | 20.5 |
| 15k | 20.5 |

### Total time (s, lower is better)

| Context | nemotron-30b-12gib-8x16k |
|---|---|
| 0.5k | 3.50 |
| 2k | 5.72 |
| 8k | 14.3 |
| 15k | 24.5 |

### Peak memory (GiB, lower is better)

| Context | nemotron-30b-12gib-8x16k |
|---|---|
| 0.5k | 10.7 |
| 2k | 10.7 |
| 8k | 10.7 |
| 15k | 10.7 |

### Output bytes per second (B/s, higher is better)

| Context | nemotron-30b-12gib-8x16k |
|---|---|
| 0.5k | 208 |
| 2k | 215 |
| 8k | 205 |
| 15k | 201 |

## Concurrency

### Aggregate (tok/s)

| Streams | nemotron-30b-12gib-8x16k |
|---|---|
| 1 | 46.8 |
| 2 | 59.3 |
| 4 | 64.1 |
| 8 | 81.7 |

### Per stream (tok/s)

| Streams | nemotron-30b-12gib-8x16k |
|---|---|
| 1 | 49.9 |
| 2 | 31.3 |
| 4 | 17.0 |
| 8 | 10.3 |

### TTFT p50 (s)

| Streams | nemotron-30b-12gib-8x16k |
|---|---|
| 1 | 0.689 |
| 2 | 1.26 |
| 4 | 1.92 |
| 8 | 0.628 |

### TTFT p95 (s)

| Streams | nemotron-30b-12gib-8x16k |
|---|---|
| 1 | 0.698 |
| 2 | 1.36 |
| 4 | 2.39 |
| 8 | 0.661 |

### TPOT (ms)

| Streams | nemotron-30b-12gib-8x16k |
|---|---|
| 1 | 20.0 |
| 2 | 32.0 |
| 4 | 58.8 |
| 8 | 96.9 |

### Peak memory (GiB)

| Streams | nemotron-30b-12gib-8x16k |
|---|---|
| 1 | 10.7 |
| 2 | 10.7 |
| 4 | 10.7 |
| 8 | 10.7 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
