# inkling-ora-12gib-8x16k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with inkling-ora-12gib-8x16k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| inkling-ora-12gib-8x16k | `inkling-ora-12gib-8x16k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | inkling-ora-12gib-8x16k |
|---|---|
| 0.5k | 60.0 |
| 2k | 58.7 |
| 8k | 57.6 |
| 15k | 59.4 |

### Prompt processing (tok/s, higher is better)

| Context | inkling-ora-12gib-8x16k |
|---|---|
| 0.5k | 729 |
| 2k | 1,049 |
| 8k | 1,079 |
| 15k | 1,140 |

### Time to first token (s, lower is better)

| Context | inkling-ora-12gib-8x16k |
|---|---|
| 0.5k | 0.712 |
| 2k | 1.91 |
| 8k | 7.54 |
| 15k | 13.2 |

### Time per output token (ms, lower is better)

| Context | inkling-ora-12gib-8x16k |
|---|---|
| 0.5k | 16.7 |
| 2k | 17.0 |
| 8k | 17.4 |
| 15k | 16.8 |

### Total time (s, lower is better)

| Context | inkling-ora-12gib-8x16k |
|---|---|
| 0.5k | 2.83 |
| 2k | 4.09 |
| 8k | 9.72 |
| 15k | 15.3 |

### Peak memory (GiB, lower is better)

| Context | inkling-ora-12gib-8x16k |
|---|---|
| 0.5k | 10.9 |
| 2k | 10.9 |
| 8k | 10.9 |
| 15k | 10.9 |

### Output bytes per second (B/s, higher is better)

| Context | inkling-ora-12gib-8x16k |
|---|---|
| 0.5k | 267 |
| 2k | 270 |
| 8k | 242 |
| 15k | 265 |

## Concurrency

### Aggregate (tok/s)

| Streams | inkling-ora-12gib-8x16k |
|---|---|
| 1 | 60.8 |
| 2 | 87.7 |
| 4 | 109 |
| 8 | 112 |

### Per stream (tok/s)

| Streams | inkling-ora-12gib-8x16k |
|---|---|
| 1 | 62.5 |
| 2 | 45.7 |
| 4 | 28.5 |
| 8 | 14.2 |

### TTFT p50 (s)

| Streams | inkling-ora-12gib-8x16k |
|---|---|
| 1 | 0.251 |
| 2 | 0.473 |
| 4 | 0.800 |
| 8 | 0.560 |

### TTFT p95 (s)

| Streams | inkling-ora-12gib-8x16k |
|---|---|
| 1 | 0.254 |
| 2 | 0.491 |
| 4 | 0.824 |
| 8 | 0.621 |

### TPOT (ms)

| Streams | inkling-ora-12gib-8x16k |
|---|---|
| 1 | 16.0 |
| 2 | 21.9 |
| 4 | 35.1 |
| 8 | 70.5 |

### Peak memory (GiB)

| Streams | inkling-ora-12gib-8x16k |
|---|---|
| 1 | 10.9 |
| 2 | 10.9 |
| 4 | 10.9 |
| 8 | 10.9 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
