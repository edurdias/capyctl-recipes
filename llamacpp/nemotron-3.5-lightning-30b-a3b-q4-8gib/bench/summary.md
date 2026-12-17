# nemotron-30b-8gib-1x32k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with nemotron-30b-8gib-1x32k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| nemotron-30b-8gib-1x32k | `nemotron-30b-8gib-1x32k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | nemotron-30b-8gib-1x32k |
|---|---|
| 0.5k | 39.8 |
| 2k | 41.7 |
| 8k | 39.2 |
| 16k | 40.1 |
| 30k | 39.8 |

### Prompt processing (tok/s, higher is better)

| Context | nemotron-30b-8gib-1x32k |
|---|---|
| 0.5k | 398 |
| 2k | 467 |
| 8k | 496 |
| 16k | 502 |
| 30k | 510 |

### Time to first token (s, lower is better)

| Context | nemotron-30b-8gib-1x32k |
|---|---|
| 0.5k | 1.25 |
| 2k | 4.32 |
| 8k | 16.1 |
| 16k | 31.9 |
| 30k | 59.0 |

### Time per output token (ms, lower is better)

| Context | nemotron-30b-8gib-1x32k |
|---|---|
| 0.5k | 25.2 |
| 2k | 24.0 |
| 8k | 25.5 |
| 16k | 24.9 |
| 30k | 25.1 |

### Total time (s, lower is better)

| Context | nemotron-30b-8gib-1x32k |
|---|---|
| 0.5k | 4.45 |
| 2k | 7.66 |
| 8k | 19.3 |
| 16k | 35.0 |
| 30k | 62.1 |

### Peak memory (GiB, lower is better)

| Context | nemotron-30b-8gib-1x32k |
|---|---|
| 0.5k | 6.77 |
| 2k | 6.77 |
| 8k | 6.77 |
| 16k | 6.77 |
| 30k | 6.79 |

### Output bytes per second (B/s, higher is better)

| Context | nemotron-30b-8gib-1x32k |
|---|---|
| 0.5k | 171 |
| 2k | 170 |
| 8k | 157 |
| 16k | 162 |
| 30k | 166 |

## Concurrency

### Aggregate (tok/s)

| Streams | nemotron-30b-8gib-1x32k |
|---|---|
| 1 | 39.1 |

### Per stream (tok/s)

| Streams | nemotron-30b-8gib-1x32k |
|---|---|
| 1 | 42.0 |

### TTFT p50 (s)

| Streams | nemotron-30b-8gib-1x32k |
|---|---|
| 1 | 0.924 |

### TTFT p95 (s)

| Streams | nemotron-30b-8gib-1x32k |
|---|---|
| 1 | 0.927 |

### TPOT (ms)

| Streams | nemotron-30b-8gib-1x32k |
|---|---|
| 1 | 23.8 |

### Peak memory (GiB)

| Streams | nemotron-30b-8gib-1x32k |
|---|---|
| 1 | 6.79 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
