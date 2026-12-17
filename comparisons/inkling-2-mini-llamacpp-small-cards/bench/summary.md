# inkling-2-mini-16gib vs inkling-ora-12gib-1x32k vs inkling-ora-12gib-8x16k vs inkling-ora-8gib-1x32k vs inkling-ora-8gib-4x16k

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with inkling-2-mini-16gib.

| Series | Model | Measured | Meta |
|---|---|---|---|
| inkling-2-mini-16gib | `inkling-2-mini-16gib` | 2026-12-09 | – |
| inkling-ora-12gib-1x32k | `inkling-ora-12gib-1x32k` | 2026-12-09 | – |
| inkling-ora-12gib-8x16k | `inkling-ora-12gib-8x16k` | 2026-12-09 | – |
| inkling-ora-8gib-1x32k | `inkling-ora-8gib-1x32k` | 2026-12-09 | – |
| inkling-ora-8gib-4x16k | `inkling-ora-8gib-4x16k` | 2026-12-09 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 0.5k | 91.3 | 94.1 (+3.0%) | 60.0 (-34.3%) | 32.8 (-64.1%) | 31.1 (-65.9%) |
| 2k | 91.2 | 92.6 (+1.5%) | 58.7 (-35.6%) | 33.3 (-63.4%) | 30.4 (-66.7%) |
| 8k | 88.7 | 90.4 (+2.0%) | 57.6 (-35.1%) | 32.5 (-63.3%) | 29.5 (-66.7%) |
| 15k | 85.7 | – | 59.4 (-30.7%) | – | 30.3 (-64.6%) |
| 16k | – | 88.2 | – | 31.9 | – |
| 30k | – | 82.4 | – | 30.2 | – |

### Prompt processing (tok/s, higher is better)

| Context | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 0.5k | 1,425 | 1,350 (-5.3%) | 729 (-48.8%) | 228 (-84.0%) | 207 (-85.5%) |
| 2k | 1,933 | 1,648 (-14.7%) | 1,049 (-45.7%) | 266 (-86.2%) | 281 (-85.5%) |
| 8k | 2,117 | 1,756 (-17.0%) | 1,079 (-49.0%) | 244 (-88.5%) | 272 (-87.2%) |
| 15k | 2,009 | – | 1,140 (-43.2%) | – | 279 (-86.1%) |
| 16k | – | 1,670 | – | 264 | – |
| 30k | – | 1,486 | – | 263 | – |

### Time to first token (s, lower is better)

| Context | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 0.5k | 0.351 | 0.376 (+7.2%) | 0.712 (+102.8%) | 2.27 (+547.4%) | 2.51 (+615.2%) |
| 2k | 1.05 | 1.22 (+16.3%) | 1.91 (+81.5%) | 7.65 (+627.9%) | 7.39 (+603.2%) |
| 8k | 3.77 | 4.58 (+21.3%) | 7.54 (+99.9%) | 32.6 (+765.3%) | 29.7 (+685.9%) |
| 15k | 7.56 | – | 13.2 (+74.7%) | – | 54.4 (+620.1%) |
| 16k | – | 9.56 | – | 61.6 | – |
| 30k | – | 20.3 | – | 114 | – |

### Time per output token (ms, lower is better)

| Context | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 0.5k | 11.0 | 10.6 (-2.9%) | 16.7 (+52.3%) | 30.5 (+178.7%) | 32.1 (+193.4%) |
| 2k | 11.0 | 10.8 (-1.5%) | 17.0 (+55.3%) | 30.0 (+173.6%) | 32.9 (+200.1%) |
| 8k | 11.3 | 11.1 (-1.9%) | 17.4 (+54.0%) | 30.7 (+172.6%) | 33.9 (+200.7%) |
| 15k | 11.7 | – | 16.8 (+44.2%) | – | 33.0 (+182.8%) |
| 16k | – | 11.3 | – | 31.3 | – |
| 30k | – | 12.1 | – | 33.1 | – |

### Total time (s, lower is better)

| Context | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 0.5k | 1.74 | 1.72 (-1.1%) | 2.83 (+62.5%) | 6.07 (+248.2%) | 6.59 (+278.1%) |
| 2k | 2.44 | 2.61 (+6.9%) | 4.09 (+67.4%) | 11.5 (+369.0%) | 11.4 (+368.4%) |
| 8k | 5.20 | 5.97 (+14.7%) | 9.72 (+86.8%) | 36.6 (+603.6%) | 34.1 (+555.8%) |
| 15k | 9.04 | – | 15.3 (+69.6%) | – | 60.7 (+571.6%) |
| 16k | – | 11.0 | – | 65.6 | – |
| 30k | – | 21.8 | – | 118 | – |

### Peak memory (GiB, lower is better)

| Context | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 0.5k | 13.9 | 8.87 (-36.4%) | 10.9 (-21.5%) | 6.43 (-53.9%) | 6.66 (-52.2%) |
| 2k | 13.9 | 8.87 (-36.4%) | 10.9 (-21.5%) | 6.43 (-53.9%) | 6.66 (-52.2%) |
| 8k | 13.9 | 8.87 (-36.4%) | 10.9 (-21.5%) | 6.44 (-53.8%) | 6.66 (-52.2%) |
| 15k | 13.9 | – | 10.9 (-21.5%) | – | 6.66 (-52.2%) |
| 16k | – | 8.87 | – | 6.44 | – |
| 30k | – | 8.87 | – | 6.44 | – |

### Output bytes per second (B/s, higher is better)

| Context | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 0.5k | 410 | 428 (+4.5%) | 267 (-34.8%) | 148 (-63.8%) | 142 (-65.4%) |
| 2k | 428 | 429 (+0.2%) | 270 (-36.8%) | 153 (-64.3%) | 144 (-66.5%) |
| 8k | 393 | 397 (+0.9%) | 242 (-38.4%) | 155 (-60.6%) | 135 (-65.7%) |
| 15k | 403 | – | 265 (-34.2%) | – | 135 (-66.5%) |
| 16k | – | 407 | – | 148 | – |
| 30k | – | 387 | – | 141 | – |

## Concurrency

### Aggregate (tok/s)

| Streams | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 1 | 89.4 | 89.3 (-0.1%) | 60.8 (-32.0%) | 22.7 (-74.6%) | 29.4 (-67.1%) |
| 2 | 136 | – | 87.7 (-35.4%) | – | 37.3 (-72.5%) |
| 4 | 178 | – | 109 (-38.7%) | – | 41.0 (-77.0%) |
| 8 | 231 | – | 112 (-51.7%) | – | – |

### Per stream (tok/s)

| Streams | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 1 | 91.6 | 92.9 (+1.4%) | 62.5 (-31.7%) | 23.5 (-74.3%) | 30.5 (-66.8%) |
| 2 | 70.4 | – | 45.7 (-35.1%) | – | 19.6 (-72.2%) |
| 4 | 46.2 | – | 28.5 (-38.3%) | – | 10.7 (-76.9%) |
| 8 | 29.5 | – | 14.2 (-51.9%) | – | – |

### TTFT p50 (s)

| Streams | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 1 | 0.151 | 0.226 (+49.6%) | 0.251 (+66.0%) | 0.823 (+443.9%) | 0.673 (+345.0%) |
| 2 | 0.272 | – | 0.473 (+73.7%) | – | 1.28 (+370.6%) |
| 4 | 0.415 | – | 0.800 (+92.8%) | – | 2.07 (+398.8%) |
| 8 | 0.338 | – | 0.560 (+65.6%) | – | – |

### TTFT p95 (s)

| Streams | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 1 | 0.153 | 0.228 (+49.7%) | 0.254 (+66.5%) | 1.01 (+562.9%) | 1.25 (+720.5%) |
| 2 | 0.282 | – | 0.491 (+74.0%) | – | 1.58 (+461.0%) |
| 4 | 0.438 | – | 0.824 (+88.0%) | – | 2.12 (+382.8%) |
| 8 | 0.356 | – | 0.621 (+74.4%) | – | – |

### TPOT (ms)

| Streams | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 1 | 10.9 | 10.8 (-1.4%) | 16.0 (+46.5%) | 42.5 (+289.1%) | 32.8 (+200.8%) |
| 2 | 14.2 | – | 21.9 (+54.1%) | – | 51.1 (+260.1%) |
| 4 | 21.7 | – | 35.1 (+62.0%) | – | 93.7 (+332.7%) |
| 8 | 33.9 | – | 70.5 (+107.8%) | – | – |

### Peak memory (GiB)

| Streams | inkling-2-mini-16gib | inkling-ora-12gib-1x32k | inkling-ora-12gib-8x16k | inkling-ora-8gib-1x32k | inkling-ora-8gib-4x16k |
|---|---|---|---|---|---|
| 1 | 14.0 | 8.87 (-36.5%) | 10.9 (-21.6%) | 6.44 (-53.9%) | 6.67 (-52.2%) |
| 2 | 14.0 | – | 10.9 (-21.6%) | – | 6.67 (-52.2%) |
| 4 | 14.0 | – | 10.9 (-21.6%) | – | 6.67 (-52.2%) |
| 8 | 14.0 | – | 10.9 (-21.6%) | – | – |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
