# gemma4-26b-8gib-1x32k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with gemma4-26b-8gib-1x32k.

| Series | Model | Measured | Meta |
|---|---|---|---|
| gemma4-26b-8gib-1x32k | `gemma4-26b-8gib-1x32k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | gemma4-26b-8gib-1x32k |
|---|---|
| 0.5k | 31.1 |
| 2k | 30.2 |
| 8k | 29.6 |
| 16k | 29.2 |
| 30k | 28.0 |

### Prompt processing (tok/s, higher is better)

| Context | gemma4-26b-8gib-1x32k |
|---|---|
| 0.5k | 588 |
| 2k | 719 |
| 8k | 835 |
| 16k | 872 |
| 30k | 884 |

### Time to first token (s, lower is better)

| Context | gemma4-26b-8gib-1x32k |
|---|---|
| 0.5k | 0.846 |
| 2k | 2.82 |
| 8k | 9.54 |
| 16k | 18.4 |
| 30k | 34.2 |

### Time per output token (ms, lower is better)

| Context | gemma4-26b-8gib-1x32k |
|---|---|
| 0.5k | 32.2 |
| 2k | 33.1 |
| 8k | 33.7 |
| 16k | 34.2 |
| 30k | 35.7 |

### Total time (s, lower is better)

| Context | gemma4-26b-8gib-1x32k |
|---|---|
| 0.5k | 4.94 |
| 2k | 7.02 |
| 8k | 13.8 |
| 16k | 22.8 |
| 30k | 38.8 |

### Peak memory (GiB, lower is better)

| Context | gemma4-26b-8gib-1x32k |
|---|---|
| 0.5k | 6.72 |
| 2k | 6.72 |
| 8k | 6.72 |
| 16k | 6.72 |
| 30k | 6.72 |

### Output bytes per second (B/s, higher is better)

| Context | gemma4-26b-8gib-1x32k |
|---|---|
| 0.5k | 163 |
| 2k | 158 |
| 8k | 150 |
| 16k | 151 |
| 30k | 145 |

## Concurrency

### Aggregate (tok/s)

| Streams | gemma4-26b-8gib-1x32k |
|---|---|
| 1 | 30.3 |

### Per stream (tok/s)

| Streams | gemma4-26b-8gib-1x32k |
|---|---|
| 1 | 31.5 |

### TTFT p50 (s)

| Streams | gemma4-26b-8gib-1x32k |
|---|---|
| 1 | 0.673 |

### TTFT p95 (s)

| Streams | gemma4-26b-8gib-1x32k |
|---|---|
| 1 | 0.875 |

### TPOT (ms)

| Streams | gemma4-26b-8gib-1x32k |
|---|---|
| 1 | 31.7 |

### Peak memory (GiB)

| Streams | gemma4-26b-8gib-1x32k |
|---|---|
| 1 | 6.72 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
