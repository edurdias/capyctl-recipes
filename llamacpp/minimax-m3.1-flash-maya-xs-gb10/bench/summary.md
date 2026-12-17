# MiniMax-M3.1-Flash Maya-XS on llama.cpp v1.1.0 (1x GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with MiniMax-M3.1-Flash Maya-XS (4x32k plain).

| Series | Model | Measured | Meta |
|---|---|---|---|
| MiniMax-M3.1-Flash Maya-XS (4x32k plain) | `minimax-m3.1-flash-maya-xs-gb10` | 2026-12-12 | hardware=1x NVIDIA GB10 (128 GB unified memory), keystone=0.2.3, engine=llama.cpp v1.1.0 (1715275) |

## Context sweep

### Generation (tok/s, higher is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 0.5k | 12.3 |
| 1k | 12.3 |
| 2k | 12.7 |
| 4k | 13.1 |
| 8k | 12.9 |
| 16k | 12.4 |
| 24k | 12.0 |
| 30k | 11.7 |

### Prompt processing (tok/s, higher is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 0.5k | 428 |
| 1k | 436 |
| 2k | 500 |
| 4k | 535 |
| 8k | 480 |
| 16k | 404 |
| 24k | 346 |
| 30k | 300 |

### Time to first token (s, lower is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 0.5k | 1.14 |
| 1k | 2.27 |
| 2k | 4.09 |
| 4k | 7.57 |
| 8k | 16.8 |
| 16k | 40.0 |
| 24k | 70.0 |
| 30k | 101 |

### Time per output token (ms, lower is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 0.5k | 81.4 |
| 1k | 81.0 |
| 2k | 78.7 |
| 4k | 76.6 |
| 8k | 77.5 |
| 16k | 80.8 |
| 24k | 83.6 |
| 30k | 85.2 |

### Total time (s, lower is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 0.5k | 11.5 |
| 1k | 12.6 |
| 2k | 14.1 |
| 4k | 17.3 |
| 8k | 26.6 |
| 16k | 50.3 |
| 24k | 80.6 |
| 30k | 112 |

### Peak memory (GiB, lower is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 0.5k | 116 |
| 1k | 116 |
| 2k | 116 |
| 4k | 116 |
| 8k | 116 |
| 16k | 117 |
| 24k | 117 |
| 30k | 119 |

### Output bytes per second (B/s, higher is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 0.5k | 61.0 |
| 1k | 64.1 |
| 2k | 64.2 |
| 4k | 67.2 |
| 8k | 68.8 |
| 16k | 67.0 |
| 24k | 51.7 |
| 30k | 62.9 |

## Concurrency

### Aggregate (tok/s)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 1 | 11.9 |
| 2 | 18.0 |
| 4 | 35.0 |

### Per stream (tok/s)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 1 | 12.1 |
| 2 | 9.14 |
| 4 | 8.96 |

### TTFT p50 (s)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 1 | 0.526 |
| 2 | 0.934 |
| 4 | 1.42 |

### TTFT p95 (s)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 1 | 0.547 |
| 2 | 1.06 |
| 4 | 1.51 |

### TPOT (ms)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 1 | 82.9 |
| 2 | 109 |
| 4 | 112 |

### Peak memory (GiB)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) |
|---|---|
| 1 | 119 |
| 2 | 119 |
| 4 | 119 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
