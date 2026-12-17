# nemotron-30b-12gib-1x32k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with nemotron-30b-12gib-1x32k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| nemotron-30b-12gib-1x32k | `nemotron-30b-12gib-1x32k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | nemotron-30b-12gib-1x32k |
|---|---|
| 0.5k | 52.4 |
| 2k | 53.0 |
| 8k | 53.5 |
| 16k | 50.7 |
| 30k | 49.8 |

### Prompt processing (tok/s, higher is better)

| Context | nemotron-30b-12gib-1x32k |
|---|---|
| 0.5k | 582 |
| 2k | 672 |
| 8k | 713 |
| 16k | 724 |
| 30k | 729 |

### Time to first token (s, lower is better)

| Context | nemotron-30b-12gib-1x32k |
|---|---|
| 0.5k | 0.871 |
| 2k | 2.99 |
| 8k | 11.2 |
| 16k | 22.1 |
| 30k | 41.3 |

### Time per output token (ms, lower is better)

| Context | nemotron-30b-12gib-1x32k |
|---|---|
| 0.5k | 19.1 |
| 2k | 18.9 |
| 8k | 18.7 |
| 16k | 19.7 |
| 30k | 20.1 |

### Total time (s, lower is better)

| Context | nemotron-30b-12gib-1x32k |
|---|---|
| 0.5k | 3.30 |
| 2k | 5.42 |
| 8k | 13.5 |
| 16k | 24.6 |
| 30k | 43.8 |

### Peak memory (GiB, lower is better)

| Context | nemotron-30b-12gib-1x32k |
|---|---|
| 0.5k | 10.8 |
| 2k | 10.8 |
| 8k | 10.8 |
| 16k | 10.8 |
| 30k | 10.8 |

### Output bytes per second (B/s, higher is better)

| Context | nemotron-30b-12gib-1x32k |
|---|---|
| 0.5k | 213 |
| 2k | 226 |
| 8k | 235 |
| 16k | 208 |
| 30k | 207 |

## Concurrency

### Aggregate (tok/s)

| Streams | nemotron-30b-12gib-1x32k |
|---|---|
| 1 | 49.3 |

### Per stream (tok/s)

| Streams | nemotron-30b-12gib-1x32k |
|---|---|
| 1 | 52.4 |

### TTFT p50 (s)

| Streams | nemotron-30b-12gib-1x32k |
|---|---|
| 1 | 0.652 |

### TTFT p95 (s)

| Streams | nemotron-30b-12gib-1x32k |
|---|---|
| 1 | 0.654 |

### TPOT (ms)

| Streams | nemotron-30b-12gib-1x32k |
|---|---|
| 1 | 19.1 |

### Peak memory (GiB)

| Streams | nemotron-30b-12gib-1x32k |
|---|---|
| 1 | 10.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
