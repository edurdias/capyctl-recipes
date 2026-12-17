# inkling-ora-8gib-1x32k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with inkling-ora-8gib-1x32k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| inkling-ora-8gib-1x32k | `inkling-ora-8gib-1x32k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | inkling-ora-8gib-1x32k |
|---|---|
| 0.5k | 32.8 |
| 2k | 33.3 |
| 8k | 32.5 |
| 16k | 31.9 |
| 30k | 30.2 |

### Prompt processing (tok/s, higher is better)

| Context | inkling-ora-8gib-1x32k |
|---|---|
| 0.5k | 228 |
| 2k | 266 |
| 8k | 244 |
| 16k | 264 |
| 30k | 263 |

### Time to first token (s, lower is better)

| Context | inkling-ora-8gib-1x32k |
|---|---|
| 0.5k | 2.27 |
| 2k | 7.65 |
| 8k | 32.6 |
| 16k | 61.6 |
| 30k | 114 |

### Time per output token (ms, lower is better)

| Context | inkling-ora-8gib-1x32k |
|---|---|
| 0.5k | 30.5 |
| 2k | 30.0 |
| 8k | 30.7 |
| 16k | 31.3 |
| 30k | 33.1 |

### Total time (s, lower is better)

| Context | inkling-ora-8gib-1x32k |
|---|---|
| 0.5k | 6.07 |
| 2k | 11.5 |
| 8k | 36.6 |
| 16k | 65.6 |
| 30k | 118 |

### Peak memory (GiB, lower is better)

| Context | inkling-ora-8gib-1x32k |
|---|---|
| 0.5k | 6.43 |
| 2k | 6.43 |
| 8k | 6.44 |
| 16k | 6.44 |
| 30k | 6.44 |

### Output bytes per second (B/s, higher is better)

| Context | inkling-ora-8gib-1x32k |
|---|---|
| 0.5k | 148 |
| 2k | 153 |
| 8k | 155 |
| 16k | 148 |
| 30k | 141 |

## Concurrency

### Aggregate (tok/s)

| Streams | inkling-ora-8gib-1x32k |
|---|---|
| 1 | 22.7 |

### Per stream (tok/s)

| Streams | inkling-ora-8gib-1x32k |
|---|---|
| 1 | 23.5 |

### TTFT p50 (s)

| Streams | inkling-ora-8gib-1x32k |
|---|---|
| 1 | 0.823 |

### TTFT p95 (s)

| Streams | inkling-ora-8gib-1x32k |
|---|---|
| 1 | 1.01 |

### TPOT (ms)

| Streams | inkling-ora-8gib-1x32k |
|---|---|
| 1 | 42.5 |

### Peak memory (GiB)

| Streams | inkling-ora-8gib-1x32k |
|---|---|
| 1 | 6.44 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
