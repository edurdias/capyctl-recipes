# gemma4-26b-12gib-1x32k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with gemma4-26b-12gib-1x32k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| gemma4-26b-12gib-1x32k | `gemma4-26b-12gib-1x32k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | gemma4-26b-12gib-1x32k |
|---|---|
| 0.5k | 41.5 |
| 2k | 41.2 |
| 8k | 44.2 |
| 16k | 46.0 |
| 30k | 40.5 |

### Prompt processing (tok/s, higher is better)

| Context | gemma4-26b-12gib-1x32k |
|---|---|
| 0.5k | 910 |
| 2k | 1,024 |
| 8k | 1,275 |
| 16k | 1,311 |
| 30k | 1,305 |

### Time to first token (s, lower is better)

| Context | gemma4-26b-12gib-1x32k |
|---|---|
| 0.5k | 0.553 |
| 2k | 2.04 |
| 8k | 6.30 |
| 16k | 12.3 |
| 30k | 23.1 |

### Time per output token (ms, lower is better)

| Context | gemma4-26b-12gib-1x32k |
|---|---|
| 0.5k | 24.1 |
| 2k | 24.3 |
| 8k | 22.6 |
| 16k | 21.7 |
| 30k | 24.7 |

### Total time (s, lower is better)

| Context | gemma4-26b-12gib-1x32k |
|---|---|
| 0.5k | 3.59 |
| 2k | 4.98 |
| 8k | 9.15 |
| 16k | 15.1 |
| 30k | 26.3 |

### Peak memory (GiB, lower is better)

| Context | gemma4-26b-12gib-1x32k |
|---|---|
| 0.5k | 10.7 |
| 2k | 10.7 |
| 8k | 10.7 |
| 16k | 10.7 |
| 30k | 10.7 |

### Output bytes per second (B/s, higher is better)

| Context | gemma4-26b-12gib-1x32k |
|---|---|
| 0.5k | 217 |
| 2k | 224 |
| 8k | 222 |
| 16k | 226 |
| 30k | 200 |

## Concurrency

### Aggregate (tok/s)

| Streams | gemma4-26b-12gib-1x32k |
|---|---|
| 1 | 23.4 |

### Per stream (tok/s)

| Streams | gemma4-26b-12gib-1x32k |
|---|---|
| 1 | 23.9 |

### TTFT p50 (s)

| Streams | gemma4-26b-12gib-1x32k |
|---|---|
| 1 | 0.425 |

### TTFT p95 (s)

| Streams | gemma4-26b-12gib-1x32k |
|---|---|
| 1 | 0.580 |

### TPOT (ms)

| Streams | gemma4-26b-12gib-1x32k |
|---|---|
| 1 | 41.9 |

### Peak memory (GiB)

| Streams | gemma4-26b-12gib-1x32k |
|---|---|
| 1 | 10.7 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
