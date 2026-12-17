# inkling-ora-8gib-4x16k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with inkling-ora-8gib-4x16k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| inkling-ora-8gib-4x16k | `inkling-ora-8gib-4x16k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | inkling-ora-8gib-4x16k |
|---|---|
| 0.5k | 31.1 |
| 2k | 30.4 |
| 8k | 29.5 |
| 15k | 30.3 |

### Prompt processing (tok/s, higher is better)

| Context | inkling-ora-8gib-4x16k |
|---|---|
| 0.5k | 207 |
| 2k | 281 |
| 8k | 272 |
| 15k | 279 |

### Time to first token (s, lower is better)

| Context | inkling-ora-8gib-4x16k |
|---|---|
| 0.5k | 2.51 |
| 2k | 7.39 |
| 8k | 29.7 |
| 15k | 54.4 |

### Time per output token (ms, lower is better)

| Context | inkling-ora-8gib-4x16k |
|---|---|
| 0.5k | 32.1 |
| 2k | 32.9 |
| 8k | 33.9 |
| 15k | 33.0 |

### Total time (s, lower is better)

| Context | inkling-ora-8gib-4x16k |
|---|---|
| 0.5k | 6.59 |
| 2k | 11.4 |
| 8k | 34.1 |
| 15k | 60.7 |

### Peak memory (GiB, lower is better)

| Context | inkling-ora-8gib-4x16k |
|---|---|
| 0.5k | 6.66 |
| 2k | 6.66 |
| 8k | 6.66 |
| 15k | 6.66 |

### Output bytes per second (B/s, higher is better)

| Context | inkling-ora-8gib-4x16k |
|---|---|
| 0.5k | 142 |
| 2k | 144 |
| 8k | 135 |
| 15k | 135 |

## Concurrency

### Aggregate (tok/s)

| Streams | inkling-ora-8gib-4x16k |
|---|---|
| 1 | 29.4 |
| 2 | 37.3 |
| 4 | 41.0 |

### Per stream (tok/s)

| Streams | inkling-ora-8gib-4x16k |
|---|---|
| 1 | 30.5 |
| 2 | 19.6 |
| 4 | 10.7 |

### TTFT p50 (s)

| Streams | inkling-ora-8gib-4x16k |
|---|---|
| 1 | 0.673 |
| 2 | 1.28 |
| 4 | 2.07 |

### TTFT p95 (s)

| Streams | inkling-ora-8gib-4x16k |
|---|---|
| 1 | 1.25 |
| 2 | 1.58 |
| 4 | 2.12 |

### TPOT (ms)

| Streams | inkling-ora-8gib-4x16k |
|---|---|
| 1 | 32.8 |
| 2 | 51.1 |
| 4 | 93.7 |

### Peak memory (GiB)

| Streams | inkling-ora-8gib-4x16k |
|---|---|
| 1 | 6.67 |
| 2 | 6.67 |
| 4 | 6.67 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
