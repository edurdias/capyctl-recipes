# flint-1.1-atomic-8gib vs flint-1.1-atomic-12gib vs flint-1.1-atomic-16gib vs flint-1.1-atomic-q3-8gib vs flint-1.1-atomic-q3-12gib vs flint-1.1-atomic-q3-16gib

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with flint-1.1-atomic-8gib.

| Series | Model | Measured | Meta |
|---|---|---|---|
| flint-1.1-atomic-8gib | `flint-1.1-atomic-8gib` | 2026-12-10 | keystone=0.2.3, gpu=RTX-4090-Laptop-16GB |
| flint-1.1-atomic-12gib | `flint-1.1-atomic-12gib` | 2026-12-10 | keystone=0.2.3, gpu=RTX-4090-Laptop-16GB |
| flint-1.1-atomic-16gib | `flint-1.1-atomic-16gib` | 2026-12-10 | keystone=0.2.3, gpu=RTX-4090-Laptop-16GB |
| flint-1.1-atomic-q3-8gib | `flint-1.1-atomic-q3-8gib` | 2026-12-10 | keystone=0.2.3, gpu=RTX-4090-Laptop-16GB |
| flint-1.1-atomic-q3-12gib | `flint-1.1-atomic-q3-12gib` | 2026-12-10 | keystone=0.2.3, gpu=RTX-4090-Laptop-16GB |
| flint-1.1-atomic-q3-16gib | `flint-1.1-atomic-q3-16gib` | 2026-12-10 | keystone=0.2.3, gpu=RTX-4090-Laptop-16GB |

## Context sweep

### Generation (tok/s, higher is better)

| Context | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 0.5k | 114 | 160 (+39.9%) | 176 (+54.4%) | 89.4 (-21.6%) | 114 (+0.2%) | 168 (+47.3%) |
| 2k | 117 | 164 (+40.0%) | 177 (+50.9%) | 89.6 (-23.6%) | 120 (+2.5%) | 144 (+22.7%) |
| 8k | 109 | 152 (+39.8%) | 168 (+54.1%) | 87.4 (-19.9%) | 116 (+6.6%) | 140 (+28.3%) |
| 16k | 107 | 141 (+31.2%) | 154 (+43.7%) | 81.9 (-23.6%) | 114 (+6.0%) | 136 (+26.3%) |
| 30k | 95.9 | 127 (+32.3%) | 137 (+43.0%) | 71.1 (-25.8%) | 100.0 (+4.3%) | 119 (+24.6%) |

### Prompt processing (tok/s, higher is better)

| Context | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 0.5k | 845 | 1,294 (+53.2%) | 2,068 (+144.8%) | 679 (-19.6%) | 958 (+13.4%) | 1,410 (+66.9%) |
| 2k | 1,924 | 2,553 (+32.7%) | 4,436 (+130.5%) | 1,492 (-22.4%) | 2,046 (+6.3%) | 2,593 (+34.8%) |
| 8k | 3,446 | 3,834 (+11.3%) | 4,919 (+42.7%) | 3,007 (-12.7%) | 3,453 (+0.2%) | 4,001 (+16.1%) |
| 16k | 3,954 | 4,082 (+3.2%) | 4,832 (+22.2%) | 3,668 (-7.2%) | 3,954 (-0.0%) | 4,295 (+8.6%) |
| 30k | 3,859 | 3,839 (-0.5%) | 4,312 (+11.7%) | 3,745 (-3.0%) | 3,901 (+1.1%) | 4,012 (+4.0%) |

### Time to first token (s, lower is better)

| Context | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 0.5k | 0.608 | 0.391 (-35.8%) | 0.248 (-59.2%) | 0.738 (+21.3%) | 0.524 (-13.9%) | 0.348 (-42.8%) |
| 2k | 1.05 | 0.788 (-24.6%) | 0.453 (-56.6%) | 1.35 (+28.9%) | 0.983 (-6.0%) | 0.776 (-25.8%) |
| 8k | 2.32 | 2.09 (-10.2%) | 1.62 (-30.2%) | 2.65 (+14.2%) | 2.32 (-0.2%) | 1.99 (-14.2%) |
| 16k | 4.04 | 3.92 (-3.0%) | 3.31 (-18.2%) | 4.37 (+8.0%) | 4.04 (-0.0%) | 3.72 (-7.9%) |
| 30k | 7.81 | 7.86 (+0.6%) | 6.99 (-10.5%) | 8.06 (+3.1%) | 7.75 (-0.9%) | 7.53 (-3.6%) |

### Time per output token (ms, lower is better)

| Context | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 0.5k | 8.77 | 6.27 (-28.5%) | 5.68 (-35.2%) | 11.2 (+27.5%) | 8.75 (-0.2%) | 5.96 (-32.1%) |
| 2k | 8.54 | 6.09 (-28.6%) | 5.66 (-33.7%) | 11.2 (+30.8%) | 8.33 (-2.4%) | 6.96 (-18.5%) |
| 8k | 9.17 | 6.56 (-28.5%) | 5.95 (-35.1%) | 11.4 (+24.8%) | 8.60 (-6.2%) | 7.15 (-22.1%) |
| 16k | 9.32 | 7.10 (-23.8%) | 6.49 (-30.4%) | 12.2 (+31.0%) | 8.79 (-5.6%) | 7.38 (-20.9%) |
| 30k | 10.4 | 7.89 (-24.4%) | 7.30 (-30.1%) | 14.1 (+34.7%) | 10.0 (-4.1%) | 8.37 (-19.7%) |

### Total time (s, lower is better)

| Context | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 0.5k | 1.72 | 1.20 (-30.5%) | 0.973 (-43.5%) | 2.19 (+27.4%) | 1.63 (-5.4%) | 1.12 (-34.7%) |
| 2k | 2.14 | 1.57 (-26.6%) | 1.16 (-45.8%) | 2.76 (+28.8%) | 2.06 (-4.0%) | 1.66 (-22.5%) |
| 8k | 3.49 | 2.92 (-16.4%) | 2.37 (-32.0%) | 4.17 (+19.5%) | 3.38 (-3.2%) | 2.90 (-16.8%) |
| 16k | 5.21 | 4.83 (-7.3%) | 4.11 (-21.1%) | 5.95 (+14.3%) | 5.16 (-0.9%) | 4.67 (-10.3%) |
| 30k | 9.14 | 8.84 (-3.3%) | 7.88 (-13.8%) | 9.79 (+7.2%) | 9.02 (-1.3%) | 8.60 (-5.9%) |

### Peak memory (GiB, lower is better)

| Context | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 0.5k | 6.68 | 10.7 (+60.2%) | 14.0 (+109.1%) | 6.67 (-0.1%) | 10.7 (+59.8%) | 13.9 (+107.9%) |
| 2k | 6.67 | 10.7 (+60.6%) | 14.1 (+111.0%) | 6.67 (+0.0%) | 10.7 (+60.2%) | 14.1 (+111.6%) |
| 8k | 6.84 | 10.8 (+58.0%) | 14.3 (+108.4%) | 6.85 (+0.2%) | 11.0 (+60.7%) | 14.4 (+110.1%) |
| 16k | 6.85 | 10.8 (+58.0%) | 14.2 (+107.8%) | 6.86 (+0.2%) | 11.0 (+60.6%) | 14.4 (+110.0%) |
| 30k | 6.82 | 10.8 (+58.7%) | 14.2 (+108.4%) | 6.83 (+0.1%) | 11.0 (+60.7%) | 14.4 (+110.8%) |

### Output bytes per second (B/s, higher is better)

| Context | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 0.5k | 566 | 805 (+42.3%) | 872 (+54.2%) | 447 (-20.9%) | 560 (-0.9%) | 884 (+56.4%) |
| 2k | 594 | 818 (+37.7%) | 880 (+48.2%) | 435 (-26.7%) | 603 (+1.6%) | 718 (+20.8%) |
| 8k | 547 | 759 (+38.7%) | 851 (+55.5%) | 446 (-18.5%) | 582 (+6.3%) | 703 (+28.4%) |
| 16k | 540 | 697 (+29.3%) | 774 (+43.5%) | 402 (-25.5%) | 576 (+6.8%) | 676 (+25.3%) |
| 30k | 474 | 636 (+34.2%) | 667 (+40.7%) | 359 (-24.4%) | 492 (+3.8%) | 589 (+24.2%) |

## Concurrency

### Aggregate (tok/s)

| Streams | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 1 | 86.2 | 107 (+24.0%) | 138 (+60.0%) | 68.2 (-20.8%) | 81.0 (-6.0%) | 105 (+22.3%) |

### Per stream (tok/s)

| Streams | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 1 | 89.9 | 111 (+23.9%) | 145 (+60.7%) | 71.6 (-20.4%) | 84.5 (-6.1%) | 111 (+23.1%) |

### TTFT p50 (s)

| Streams | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 1 | 0.251 | 0.228 (-9.1%) | 0.190 (-24.2%) | 0.341 (+36.1%) | 0.270 (+7.8%) | 0.240 (-4.1%) |

### TTFT p95 (s)

| Streams | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 1 | 0.259 | 0.229 (-11.3%) | 0.199 (-23.1%) | 0.360 (+39.2%) | 0.272 (+5.1%) | 0.248 (-4.3%) |

### TPOT (ms)

| Streams | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 1 | 11.1 | 8.98 (-19.3%) | 6.92 (-37.8%) | 14.0 (+25.7%) | 11.8 (+6.5%) | 9.03 (-18.8%) |

### Draft acceptance (%)

| Streams | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 1 | 46.2% | 44.5% (-3.8%) | 47.5% (+2.8%) | 67.0% (+44.9%) | 49.6% (+7.3%) | 55.9% (+20.9%) |

### Peak memory (GiB)

| Streams | flint-1.1-atomic-8gib | flint-1.1-atomic-12gib | flint-1.1-atomic-16gib | flint-1.1-atomic-q3-8gib | flint-1.1-atomic-q3-12gib | flint-1.1-atomic-q3-16gib |
|---|---|---|---|---|---|---|
| 1 | 6.57 | 10.4 (+59.0%) | 13.8 (+110.6%) | 6.68 (+1.6%) | 10.4 (+58.9%) | 13.9 (+111.2%) |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
