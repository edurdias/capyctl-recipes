# MiniMax-M3.1-Flash Maya-XS: Plain vs DSpark on 1x GB10

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with MiniMax-M3.1-Flash Maya-XS (4x32k plain).

| Series | Model | Measured | Meta |
|---|---|---|---|
| MiniMax-M3.1-Flash Maya-XS (4x32k plain) | `minimax-m3.1-flash-maya-xs-gb10` | 2026-12-12 | hardware=1x NVIDIA GB10 (128 GB unified memory), keystone=0.2.3, engine=llama.cpp v1.1.0 (1715275) |
| Maya-XS + DSpark k=7 (1x32k) | `minimax-m3.1-flash-maya-xs-dspark-gb10` | 2026-12-12 | hardware=1x NVIDIA GB10 (128 GB unified memory), keystone=0.2.3, engine=llama.cpp v1.1.0 (1715275) |
| Maya-XS + DSpark k=7 (4x32k) | `minimax-m3.1-flash-maya-xs-dspark-4x32k` | 2026-12-12 | hardware=1x NVIDIA GB10 (128 GB unified memory), keystone=0.2.3, engine=llama.cpp v1.1.0 (1715275) |

## Context sweep

### Generation (tok/s, higher is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 0.5k | 12.3 | 21.2 (+72.8%) | 21.0 (+70.4%) |
| 1k | 12.3 | 20.2 (+63.5%) | 27.5 (+122.4%) |
| 2k | 12.7 | 20.4 (+60.4%) | 17.4 (+37.2%) |
| 4k | 13.1 | 16.6 (+27.5%) | 17.8 (+36.6%) |
| 8k | 12.9 | 17.4 (+34.8%) | 21.5 (+66.3%) |
| 16k | 12.4 | 16.1 (+30.0%) | 16.8 (+35.4%) |
| 24k | 12.0 | 15.8 (+32.4%) | 13.0 (+8.6%) |
| 30k | 11.7 | 13.1 (+11.2%) | 14.2 (+20.8%) |

### Prompt processing (tok/s, higher is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 0.5k | 428 | 476 (+11.2%) | 401 (-6.3%) |
| 1k | 436 | 531 (+21.8%) | 411 (-5.7%) |
| 2k | 500 | 551 (+10.2%) | 463 (-7.4%) |
| 4k | 535 | 527 (-1.5%) | 515 (-3.8%) |
| 8k | 480 | 484 (+0.8%) | 465 (-3.3%) |
| 16k | 404 | 418 (+3.5%) | 373 (-7.6%) |
| 24k | 346 | 368 (+6.1%) | 275 (-20.6%) |
| 30k | 300 | 333 (+11.2%) | 197 (-34.4%) |

### Time to first token (s, lower is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 0.5k | 1.14 | 1.03 (-10.1%) | 1.22 (+6.8%) |
| 1k | 2.27 | 1.87 (-17.9%) | 2.41 (+6.1%) |
| 2k | 4.09 | 3.66 (-10.6%) | 4.44 (+8.5%) |
| 4k | 7.57 | 7.68 (+1.5%) | 7.87 (+3.9%) |
| 8k | 16.8 | 16.7 (-0.8%) | 17.4 (+3.4%) |
| 16k | 40.0 | 38.7 (-3.4%) | 43.3 (+8.3%) |
| 24k | 70.0 | 65.9 (-5.8%) | 88.1 (+25.9%) |
| 30k | 101 | 90.7 (-10.1%) | 154 (+52.4%) |

### Time per output token (ms, lower is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 0.5k | 81.4 | 47.2 (-42.0%) | 48.6 (-40.3%) |
| 1k | 81.0 | 52.4 (-35.3%) | 36.7 (-54.7%) |
| 2k | 78.7 | 53.6 (-31.9%) | 57.4 (-27.0%) |
| 4k | 76.6 | 60.3 (-21.3%) | 57.1 (-25.4%) |
| 8k | 77.5 | 57.6 (-25.7%) | 48.3 (-37.7%) |
| 16k | 80.8 | 62.4 (-22.7%) | 60.7 (-24.8%) |
| 24k | 83.6 | 63.1 (-24.4%) | 77.0 (-7.9%) |
| 30k | 85.2 | 76.7 (-10.0%) | 71.8 (-15.7%) |

### Total time (s, lower is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 0.5k | 11.5 | 7.03 (-38.8%) | 7.39 (-35.6%) |
| 1k | 12.6 | 8.52 (-32.2%) | 7.08 (-43.7%) |
| 2k | 14.1 | 10.5 (-25.8%) | 11.7 (-16.7%) |
| 4k | 17.3 | 15.3 (-11.4%) | 15.1 (-12.6%) |
| 8k | 26.6 | 24.0 (-10.0%) | 23.5 (-11.8%) |
| 16k | 50.3 | 46.6 (-7.4%) | 51.0 (+1.5%) |
| 24k | 80.6 | 73.9 (-8.3%) | 97.9 (+21.5%) |
| 30k | 112 | 100 (-10.1%) | 163 (+45.9%) |

### Peak memory (GiB, lower is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 0.5k | 116 | 112 (-3.5%) | 119 (+2.5%) |
| 1k | 116 | 112 (-3.2%) | 119 (+2.8%) |
| 2k | 116 | 112 (-3.7%) | 119 (+2.5%) |
| 4k | 116 | 112 (-3.6%) | 119 (+2.4%) |
| 8k | 116 | 112 (-3.5%) | 119 (+2.4%) |
| 16k | 117 | 112 (-3.8%) | 119 (+2.0%) |
| 24k | 117 | 112 (-3.7%) | 119 (+2.0%) |
| 30k | 119 | 114 (-3.6%) | 121 (+2.1%) |

### Output bytes per second (B/s, higher is better)

| Context | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 0.5k | 61.0 | 92.1 (+51.0%) | 105 (+72.7%) |
| 1k | 64.1 | 87.8 (+37.0%) | 146 (+127.3%) |
| 2k | 64.2 | 107 (+66.5%) | 89.3 (+39.0%) |
| 4k | 67.2 | 83.7 (+24.6%) | 93.3 (+38.9%) |
| 8k | 68.8 | 90.1 (+31.0%) | 92.4 (+34.4%) |
| 16k | 67.0 | 81.1 (+21.0%) | 81.0 (+20.8%) |
| 24k | 51.7 | 83.6 (+61.7%) | 65.9 (+27.4%) |
| 30k | 62.9 | 69.2 (+10.2%) | 63.3 (+0.8%) |

## Concurrency

### Aggregate (tok/s)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 1 | 11.9 | 18.7 (+57.0%) | 19.4 (+62.3%) |
| 2 | 18.0 | – | 19.4 (+8.2%) |
| 4 | 35.0 | – | 22.9 (-34.5%) |

### Per stream (tok/s)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 1 | 12.1 | 19.1 (+58.1%) | 19.8 (+64.4%) |
| 2 | 9.14 | – | 10.1 (+10.3%) |
| 4 | 8.96 | – | 6.26 (-30.2%) |

### TTFT p50 (s)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 1 | 0.526 | 0.534 (+1.5%) | 0.663 (+26.0%) |
| 2 | 0.934 | – | 1.32 (+41.5%) |
| 4 | 1.42 | – | 1.92 (+35.3%) |

### TTFT p95 (s)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 1 | 0.547 | 0.552 (+0.8%) | 0.670 (+22.5%) |
| 2 | 1.06 | – | 1.34 (+26.2%) |
| 4 | 1.51 | – | 2.36 (+56.0%) |

### TPOT (ms)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 1 | 82.9 | 52.5 (-36.8%) | 50.4 (-39.2%) |
| 2 | 109 | – | 99.2 (-9.3%) |
| 4 | 112 | – | 160 (+43.4%) |

### Draft acceptance (%)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 1 | – | 23.9% | 24.5% |
| 2 | – | – | 25.9% |
| 4 | – | – | 23.3% |

### Peak memory (GiB)

| Streams | MiniMax-M3.1-Flash Maya-XS (4x32k plain) | Maya-XS + DSpark k=7 (1x32k) | Maya-XS + DSpark k=7 (4x32k) |
|---|---|---|---|
| 1 | 119 | 114 (-4.6%) | 121 (+1.7%) |
| 2 | 119 | – | 121 (+1.7%) |
| 4 | 119 | – | 122 (+1.8%) |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
