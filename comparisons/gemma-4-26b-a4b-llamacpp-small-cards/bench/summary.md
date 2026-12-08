# Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) vs Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) vs Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV)

Measured through CapyCTL with capyctl-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | `gemma4-26b-16gib-iq2m` | 2026-12-08 | – |
| Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | `gemma4-26b-16gib-iq4xs` | 2026-12-08 | – |
| Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) | `gemma4-26b-16gib-iq4xs-4x16k` | 2026-12-08 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 0.5k | 132 | 107 (-18.4%) | 107 (-18.6%) |
| 2k | 127 | 105 (-17.3%) | 104 (-18.0%) |
| 8k | 122 | 101 (-17.1%) | 101 (-17.4%) |
| 15k | 113 | – | 93.9 (-17.0%) |
| 16k | – | 93.1 | – |
| 30k | – | 80.9 | – |

### Prompt processing (tok/s, higher is better)

| Context | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 0.5k | 2,907 | 2,758 (-5.1%) | 2,759 (-5.1%) |
| 2k | 3,994 | 3,839 (-3.9%) | 3,901 (-2.3%) |
| 8k | 5,104 | 4,959 (-2.8%) | 5,047 (-1.1%) |
| 15k | 5,110 | – | 5,003 (-2.1%) |
| 16k | – | 4,968 | – |
| 30k | – | 4,515 | – |

### Time to first token (s, lower is better)

| Context | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 0.5k | 0.169 | 0.182 (+8.0%) | 0.179 (+6.3%) |
| 2k | 0.504 | 0.528 (+4.7%) | 0.518 (+2.8%) |
| 8k | 1.58 | 1.62 (+2.9%) | 1.60 (+1.3%) |
| 15k | 2.96 | – | 3.03 (+2.4%) |
| 16k | – | 3.23 | – |
| 30k | – | 6.69 | – |

### Time per output token (ms, lower is better)

| Context | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 0.5k | 7.60 | 9.32 (+22.6%) | 9.33 (+22.8%) |
| 2k | 7.85 | 9.50 (+21.0%) | 9.58 (+22.0%) |
| 8k | 8.20 | 9.90 (+20.7%) | 9.93 (+21.0%) |
| 15k | 8.84 | – | 10.7 (+20.6%) |
| 16k | – | 10.7 | – |
| 30k | – | 12.4 | – |

### Total time (s, lower is better)

| Context | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 0.5k | 1.14 | 1.37 (+20.3%) | 1.36 (+20.2%) |
| 2k | 1.50 | 1.74 (+16.0%) | 1.73 (+15.5%) |
| 8k | 2.62 | 2.88 (+10.0%) | 2.86 (+9.1%) |
| 15k | 4.08 | – | 4.38 (+7.4%) |
| 16k | – | 4.59 | – |
| 30k | – | 8.27 | – |

### Peak memory (GiB, lower is better)

| Context | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 0.5k | 12.8 | 13.7 (+7.0%) | 14.6 (+14.1%) |
| 2k | 12.8 | 13.7 (+7.0%) | 14.6 (+14.1%) |
| 8k | 12.8 | 13.7 (+7.0%) | 14.6 (+14.1%) |
| 15k | 12.8 | – | 14.6 (+14.1%) |
| 16k | – | 13.7 | – |
| 30k | – | 13.7 | – |

### Output bytes per second (B/s, higher is better)

| Context | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 0.5k | 536 | 426 (-20.6%) | 416 (-22.3%) |
| 2k | 520 | 451 (-13.2%) | 455 (-12.3%) |
| 8k | 551 | 387 (-29.7%) | 425 (-22.9%) |
| 15k | 473 | – | 381 (-19.3%) |
| 16k | – | 362 | – |
| 30k | – | 316 | – |

## Concurrency

### Aggregate (tok/s)

| Streams | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 1 | 129 | 104 (-19.4%) | 104 (-19.2%) |
| 2 | 201 | – | 166 (-17.4%) |
| 4 | 281 | – | 243 (-13.2%) |
| 8 | 379 | – | – |

### Per stream (tok/s)

| Streams | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 1 | 131 | 106 (-19.5%) | 106 (-19.3%) |
| 2 | 104 | – | 85.2 (-17.7%) |
| 4 | 72.5 | – | 62.6 (-13.6%) |
| 8 | 48.1 | – | – |

### TTFT p50 (s)

| Streams | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 1 | 0.085 | 0.099 (+15.6%) | 0.097 (+14.1%) |
| 2 | 0.150 | – | 0.165 (+9.8%) |
| 4 | 0.234 | – | 0.243 (+3.5%) |
| 8 | 0.202 | – | – |

### TTFT p95 (s)

| Streams | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 1 | 0.086 | 0.105 (+21.2%) | 0.098 (+12.9%) |
| 2 | 0.158 | – | 0.177 (+12.4%) |
| 4 | 0.247 | – | 0.256 (+3.8%) |
| 8 | 0.233 | – | – |

### TPOT (ms)

| Streams | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 1 | 7.61 | 9.45 (+24.3%) | 9.43 (+23.9%) |
| 2 | 9.65 | – | 11.7 (+21.5%) |
| 4 | 13.8 | – | 16.0 (+15.8%) |
| 8 | 20.8 | – | – |

### Peak memory (GiB)

| Streams | Gemma-4-26B-A4B UD-IQ2_M 16 GiB (8x16k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (1x32k Q8 KV) | Gemma-4-26B-A4B UD-IQ4_XS 16 GiB (4x16k Q8 KV) |
|---|---|---|---|
| 1 | 12.8 | 13.7 (+7.0%) | 14.6 (+14.1%) |
| 2 | 12.8 | – | 14.6 (+14.1%) |
| 4 | 12.8 | – | 14.6 (+14.1%) |
| 8 | 12.8 | – | – |

Produced by `capyctl-bench report`; settings and per-run spread are in report.html.
