# inkling-2-mini-16gib

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with inkling-2-mini-16gib.

| Series | Model | Measured | Meta |
|---|---|---|---|
| inkling-2-mini-16gib | `inkling-2-mini-16gib` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | inkling-2-mini-16gib |
|---|---|
| 0.5k | 91.3 |
| 2k | 91.2 |
| 8k | 88.7 |
| 15k | 85.7 |

### Prompt processing (tok/s, higher is better)

| Context | inkling-2-mini-16gib |
|---|---|
| 0.5k | 1,425 |
| 2k | 1,933 |
| 8k | 2,117 |
| 15k | 2,009 |

### Time to first token (s, lower is better)

| Context | inkling-2-mini-16gib |
|---|---|
| 0.5k | 0.351 |
| 2k | 1.05 |
| 8k | 3.77 |
| 15k | 7.56 |

### Time per output token (ms, lower is better)

| Context | inkling-2-mini-16gib |
|---|---|
| 0.5k | 11.0 |
| 2k | 11.0 |
| 8k | 11.3 |
| 15k | 11.7 |

### Total time (s, lower is better)

| Context | inkling-2-mini-16gib |
|---|---|
| 0.5k | 1.74 |
| 2k | 2.44 |
| 8k | 5.20 |
| 15k | 9.04 |

### Peak memory (GiB, lower is better)

| Context | inkling-2-mini-16gib |
|---|---|
| 0.5k | 13.9 |
| 2k | 13.9 |
| 8k | 13.9 |
| 15k | 13.9 |

### Output bytes per second (B/s, higher is better)

| Context | inkling-2-mini-16gib |
|---|---|
| 0.5k | 410 |
| 2k | 428 |
| 8k | 393 |
| 15k | 403 |

## Concurrency

### Aggregate (tok/s)

| Streams | inkling-2-mini-16gib |
|---|---|
| 1 | 89.4 |
| 2 | 136 |
| 4 | 178 |
| 8 | 231 |

### Per stream (tok/s)

| Streams | inkling-2-mini-16gib |
|---|---|
| 1 | 91.6 |
| 2 | 70.4 |
| 4 | 46.2 |
| 8 | 29.5 |

### TTFT p50 (s)

| Streams | inkling-2-mini-16gib |
|---|---|
| 1 | 0.151 |
| 2 | 0.272 |
| 4 | 0.415 |
| 8 | 0.338 |

### TTFT p95 (s)

| Streams | inkling-2-mini-16gib |
|---|---|
| 1 | 0.153 |
| 2 | 0.282 |
| 4 | 0.438 |
| 8 | 0.356 |

### TPOT (ms)

| Streams | inkling-2-mini-16gib |
|---|---|
| 1 | 10.9 |
| 2 | 14.2 |
| 4 | 21.7 |
| 8 | 33.9 |

### Peak memory (GiB)

| Streams | inkling-2-mini-16gib |
|---|---|
| 1 | 14.0 |
| 2 | 14.0 |
| 4 | 14.0 |
| 8 | 14.0 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
