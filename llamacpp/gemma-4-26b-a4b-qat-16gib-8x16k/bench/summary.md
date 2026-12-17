# gemma4-26b-16gib-8x16k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with gemma4-26b-16gib-8x16k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| gemma4-26b-16gib-8x16k | `gemma4-26b-16gib-8x16k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | gemma4-26b-16gib-8x16k |
|---|---|
| 0.5k | 70.0 |
| 2k | 36.9 |
| 8k | 30.7 |
| 15k | 25.7 |

### Prompt processing (tok/s, higher is better)

| Context | gemma4-26b-16gib-8x16k |
|---|---|
| 0.5k | 1,350 |
| 2k | 1,211 |
| 8k | 1,445 |
| 15k | 1,413 |

### Time to first token (s, lower is better)

| Context | gemma4-26b-16gib-8x16k |
|---|---|
| 0.5k | 0.358 |
| 2k | 1.72 |
| 8k | 5.64 |
| 15k | 10.7 |

### Time per output token (ms, lower is better)

| Context | gemma4-26b-16gib-8x16k |
|---|---|
| 0.5k | 14.3 |
| 2k | 27.1 |
| 8k | 32.6 |
| 15k | 38.9 |

### Total time (s, lower is better)

| Context | gemma4-26b-16gib-8x16k |
|---|---|
| 0.5k | 2.17 |
| 2k | 5.17 |
| 8k | 9.65 |
| 15k | 15.6 |

### Peak memory (GiB, lower is better)

| Context | gemma4-26b-16gib-8x16k |
|---|---|
| 0.5k | 15.0 |
| 2k | 15.0 |
| 8k | 15.0 |
| 15k | 15.0 |

### Output bytes per second (B/s, higher is better)

| Context | gemma4-26b-16gib-8x16k |
|---|---|
| 0.5k | 353 |
| 2k | 199 |
| 8k | 151 |
| 15k | 129 |

## Concurrency

### Aggregate (tok/s)

| Streams | gemma4-26b-16gib-8x16k |
|---|---|
| 1 | 37.2 |
| 2 | 87.3 |
| 4 | 106 |
| 8 | 115 |

### Per stream (tok/s)

| Streams | gemma4-26b-16gib-8x16k |
|---|---|
| 1 | 38.1 |
| 2 | 44.0 |
| 4 | 26.6 |
| 8 | 14.4 |

### TTFT p50 (s)

| Streams | gemma4-26b-16gib-8x16k |
|---|---|
| 1 | 0.401 |
| 2 | 0.135 |
| 4 | 0.214 |
| 8 | 0.320 |

### TTFT p95 (s)

| Streams | gemma4-26b-16gib-8x16k |
|---|---|
| 1 | 0.401 |
| 2 | 0.775 |
| 4 | 0.219 |
| 8 | 0.565 |

### TPOT (ms)

| Streams | gemma4-26b-16gib-8x16k |
|---|---|
| 1 | 26.2 |
| 2 | 22.7 |
| 4 | 37.5 |
| 8 | 69.2 |

### Peak memory (GiB)

| Streams | gemma4-26b-16gib-8x16k |
|---|---|
| 1 | 15.0 |
| 2 | 15.0 |
| 4 | 15.0 |
| 8 | 15.0 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
