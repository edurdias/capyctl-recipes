# nemotron-30b-16gib-1x32k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with nemotron-30b-16gib-1x32k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| nemotron-30b-16gib-1x32k | `nemotron-30b-16gib-1x32k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | nemotron-30b-16gib-1x32k |
|---|---|
| 0.5k | 76.1 |
| 2k | 74.2 |
| 8k | 77.9 |
| 16k | 71.4 |
| 30k | 69.7 |

### Prompt processing (tok/s, higher is better)

| Context | nemotron-30b-16gib-1x32k |
|---|---|
| 0.5k | 1,002 |
| 2k | 1,188 |
| 8k | 1,261 |
| 16k | 1,278 |
| 30k | 1,288 |

### Time to first token (s, lower is better)

| Context | nemotron-30b-16gib-1x32k |
|---|---|
| 0.5k | 0.508 |
| 2k | 1.71 |
| 8k | 6.33 |
| 16k | 12.5 |
| 30k | 23.4 |

### Time per output token (ms, lower is better)

| Context | nemotron-30b-16gib-1x32k |
|---|---|
| 0.5k | 13.1 |
| 2k | 13.5 |
| 8k | 12.8 |
| 16k | 14.0 |
| 30k | 14.3 |

### Total time (s, lower is better)

| Context | nemotron-30b-16gib-1x32k |
|---|---|
| 0.5k | 2.18 |
| 2k | 3.46 |
| 8k | 7.98 |
| 16k | 14.3 |
| 30k | 25.2 |

### Peak memory (GiB, lower is better)

| Context | nemotron-30b-16gib-1x32k |
|---|---|
| 0.5k | 14.8 |
| 2k | 14.8 |
| 8k | 14.8 |
| 16k | 14.8 |
| 30k | 14.8 |

### Output bytes per second (B/s, higher is better)

| Context | nemotron-30b-16gib-1x32k |
|---|---|
| 0.5k | 302 |
| 2k | 321 |
| 8k | 316 |
| 16k | 297 |
| 30k | 287 |

## Concurrency

### Aggregate (tok/s)

| Streams | nemotron-30b-16gib-1x32k |
|---|---|
| 1 | 72.4 |

### Per stream (tok/s)

| Streams | nemotron-30b-16gib-1x32k |
|---|---|
| 1 | 76.6 |

### TTFT p50 (s)

| Streams | nemotron-30b-16gib-1x32k |
|---|---|
| 1 | 0.399 |

### TTFT p95 (s)

| Streams | nemotron-30b-16gib-1x32k |
|---|---|
| 1 | 0.417 |

### TPOT (ms)

| Streams | nemotron-30b-16gib-1x32k |
|---|---|
| 1 | 13.1 |

### Peak memory (GiB)

| Streams | nemotron-30b-16gib-1x32k |
|---|---|
| 1 | 14.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
