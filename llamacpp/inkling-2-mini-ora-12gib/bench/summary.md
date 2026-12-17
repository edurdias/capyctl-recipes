# inkling-ora-12gib-1x32k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with inkling-ora-12gib-1x32k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| inkling-ora-12gib-1x32k | `inkling-ora-12gib-1x32k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | inkling-ora-12gib-1x32k |
|---|---|
| 0.5k | 94.1 |
| 2k | 92.6 |
| 8k | 90.4 |
| 16k | 88.2 |
| 30k | 82.4 |

### Prompt processing (tok/s, higher is better)

| Context | inkling-ora-12gib-1x32k |
|---|---|
| 0.5k | 1,350 |
| 2k | 1,648 |
| 8k | 1,756 |
| 16k | 1,670 |
| 30k | 1,486 |

### Time to first token (s, lower is better)

| Context | inkling-ora-12gib-1x32k |
|---|---|
| 0.5k | 0.376 |
| 2k | 1.22 |
| 8k | 4.58 |
| 16k | 9.56 |
| 30k | 20.3 |

### Time per output token (ms, lower is better)

| Context | inkling-ora-12gib-1x32k |
|---|---|
| 0.5k | 10.6 |
| 2k | 10.8 |
| 8k | 11.1 |
| 16k | 11.3 |
| 30k | 12.1 |

### Total time (s, lower is better)

| Context | inkling-ora-12gib-1x32k |
|---|---|
| 0.5k | 1.72 |
| 2k | 2.61 |
| 8k | 5.97 |
| 16k | 11.0 |
| 30k | 21.8 |

### Peak memory (GiB, lower is better)

| Context | inkling-ora-12gib-1x32k |
|---|---|
| 0.5k | 8.87 |
| 2k | 8.87 |
| 8k | 8.87 |
| 16k | 8.87 |
| 30k | 8.87 |

### Output bytes per second (B/s, higher is better)

| Context | inkling-ora-12gib-1x32k |
|---|---|
| 0.5k | 428 |
| 2k | 429 |
| 8k | 397 |
| 16k | 407 |
| 30k | 387 |

## Concurrency

### Aggregate (tok/s)

| Streams | inkling-ora-12gib-1x32k |
|---|---|
| 1 | 89.3 |

### Per stream (tok/s)

| Streams | inkling-ora-12gib-1x32k |
|---|---|
| 1 | 92.9 |

### TTFT p50 (s)

| Streams | inkling-ora-12gib-1x32k |
|---|---|
| 1 | 0.226 |

### TTFT p95 (s)

| Streams | inkling-ora-12gib-1x32k |
|---|---|
| 1 | 0.228 |

### TPOT (ms)

| Streams | inkling-ora-12gib-1x32k |
|---|---|
| 1 | 10.8 |

### Peak memory (GiB)

| Streams | inkling-ora-12gib-1x32k |
|---|---|
| 1 | 8.87 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
