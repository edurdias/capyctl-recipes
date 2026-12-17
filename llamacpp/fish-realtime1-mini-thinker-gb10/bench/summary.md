# Fish Audio Realtime1-Mini-Thinker on llama.cpp 1.1.1-dev (1x GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k).

| Series | Model | Measured | Meta |
|---|---|---|---|
| llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | `fish-rt-thinker-q4km-mtpq4-k1` | 2026-12-15 | keystone=0.3.2, engine=llamacpp-1.1.1-dev+557d166, gpu=GB10, drafter=mtp-Q4_0-k1, model_repo=ggml-org/Realtime1-Mini-Thinker-GGUF, model_revision=06902aba731361f593257b4497de1952aa096f28 |
| llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | `fish-rt-thinker-q4km-plain` | 2026-12-15 | keystone=0.3.2, engine=llamacpp-1.1.1-dev+557d166, gpu=GB10, model_repo=ggml-org/Realtime1-Mini-Thinker-GGUF, model_revision=06902aba731361f593257b4497de1952aa096f28 |
| llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) | `fish-rt-thinker-q8-mtp-k1` | 2026-12-15 | keystone=0.3.2, engine=llamacpp-1.1.1-dev+557d166, gpu=GB10, drafter=mtp-Q8_0-k1, model_repo=ggml-org/Realtime1-Mini-Thinker-GGUF, model_revision=06902aba731361f593257b4497de1952aa096f28 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 0.5k | 95.0 | 71.0 (-25.3%) | 74.8 (-21.3%) |
| 1k | 98.3 | 70.4 (-28.3%) | 73.1 (-25.6%) |
| 2k | 93.1 | 70.5 (-24.3%) | 72.7 (-21.9%) |
| 4k | 91.0 | 69.1 (-24.1%) | 70.5 (-22.5%) |
| 8k | 87.0 | 67.5 (-22.4%) | 68.9 (-20.8%) |
| 16k | 84.8 | 64.4 (-24.1%) | 66.8 (-21.2%) |
| 24k | 81.6 | 62.2 (-23.7%) | 61.8 (-24.3%) |
| 30k | 78.6 | 60.1 (-23.5%) | 61.7 (-21.5%) |

### Prompt processing (tok/s, higher is better)

| Context | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 0.5k | 1,901 | 2,163 (+13.8%) | 1,496 (-21.3%) |
| 1k | 2,580 | 2,870 (+11.2%) | 2,145 (-16.9%) |
| 2k | 3,064 | 3,296 (+7.6%) | 2,686 (-12.4%) |
| 4k | 3,200 | 3,423 (+7.0%) | 2,809 (-12.2%) |
| 8k | 3,270 | 3,496 (+6.9%) | 2,859 (-12.6%) |
| 16k | 3,203 | 3,440 (+7.4%) | 2,818 (-12.0%) |
| 24k | 3,099 | 3,341 (+7.8%) | 2,734 (-11.8%) |
| 30k | 3,018 | 3,263 (+8.1%) | 2,674 (-11.4%) |

### Time to first token (s, lower is better)

| Context | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 0.5k | 0.268 | 0.239 (-10.8%) | 0.345 (+28.7%) |
| 1k | 0.384 | 0.344 (-10.3%) | 0.461 (+20.0%) |
| 2k | 0.662 | 0.610 (-7.8%) | 0.756 (+14.1%) |
| 4k | 1.26 | 1.18 (-6.5%) | 1.43 (+13.1%) |
| 8k | 2.44 | 2.29 (-6.4%) | 2.80 (+14.5%) |
| 16k | 5.03 | 4.71 (-6.4%) | 5.68 (+12.9%) |
| 24k | 7.78 | 7.23 (-7.1%) | 8.86 (+13.9%) |
| 30k | 10.0 | 9.24 (-7.7%) | 11.3 (+12.9%) |

### Time per output token (ms, lower is better)

| Context | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 0.5k | 10.5 | 14.1 (+33.8%) | 13.4 (+27.0%) |
| 1k | 10.2 | 14.2 (+39.6%) | 13.7 (+34.4%) |
| 2k | 10.7 | 14.2 (+32.0%) | 13.8 (+28.1%) |
| 4k | 11.0 | 14.5 (+31.7%) | 14.2 (+29.1%) |
| 8k | 11.5 | 14.8 (+28.9%) | 14.5 (+26.2%) |
| 16k | 11.8 | 15.5 (+31.7%) | 15.0 (+26.9%) |
| 24k | 12.3 | 16.1 (+31.1%) | 16.2 (+32.0%) |
| 30k | 12.7 | 16.6 (+30.7%) | 16.2 (+27.4%) |

### Total time (s, lower is better)

| Context | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 0.5k | 1.61 | 2.03 (+26.5%) | 2.03 (+26.4%) |
| 1k | 1.68 | 2.15 (+28.1%) | 2.19 (+30.8%) |
| 2k | 2.03 | 2.41 (+19.1%) | 2.50 (+23.6%) |
| 4k | 2.66 | 3.01 (+13.1%) | 3.22 (+21.1%) |
| 8k | 3.91 | 4.16 (+6.3%) | 4.66 (+19.2%) |
| 16k | 6.53 | 6.68 (+2.2%) | 7.58 (+16.0%) |
| 24k | 9.34 | 9.28 (-0.7%) | 10.9 (+16.4%) |
| 30k | 11.6 | 11.4 (-2.4%) | 13.4 (+14.8%) |

### Peak memory (GiB, lower is better)

| Context | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 0.5k | 32.7 | 32.4 (-1.2%) | 46.8 (+43.0%) |
| 1k | 32.8 | 32.4 (-1.4%) | 46.7 (+42.2%) |
| 2k | 32.8 | 32.4 (-1.2%) | 46.7 (+42.1%) |
| 4k | 33.1 | 32.7 (-1.4%) | 46.9 (+41.5%) |
| 8k | 33.4 | 32.3 (-3.5%) | 46.9 (+40.3%) |
| 16k | 33.8 | 32.0 (-5.3%) | 47.0 (+38.9%) |
| 24k | 34.2 | 29.6 (-13.3%) | 46.9 (+37.3%) |
| 30k | 34.6 | 30.3 (-12.5%) | 46.9 (+35.4%) |

### Output bytes per second (B/s, higher is better)

| Context | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 0.5k | 479 | 357 (-25.4%) | 388 (-19.0%) |
| 1k | 488 | 352 (-27.9%) | 348 (-28.7%) |
| 2k | 468 | 358 (-23.5%) | 346 (-26.0%) |
| 4k | 449 | 350 (-22.1%) | 348 (-22.5%) |
| 8k | 431 | 321 (-25.5%) | 347 (-19.3%) |
| 16k | 426 | 319 (-25.1%) | 332 (-22.0%) |
| 24k | 378 | 298 (-21.2%) | 294 (-22.4%) |
| 30k | 359 | 287 (-20.0%) | 271 (-24.5%) |

## Concurrency

### Aggregate (tok/s)

| Streams | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 1 | 91.7 | 70.1 (-23.6%) | 69.7 (-24.0%) |
| 2 | 137 | 65.0 (-52.4%) | 66.5 (-51.3%) |
| 3 | 164 | 85.6 (-47.8%) | 112 (-31.6%) |
| 4 | 187 | 159 (-15.1%) | 130 (-30.4%) |

### Per stream (tok/s)

| Streams | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 1 | 94.2 | 71.3 (-24.4%) | 71.4 (-24.2%) |
| 2 | 70.7 | 32.9 (-53.5%) | 34.1 (-51.7%) |
| 3 | 57.2 | 29.1 (-49.2%) | 40.5 (-29.2%) |
| 4 | 48.7 | 40.9 (-16.0%) | 34.3 (-29.6%) |

### TTFT p50 (s)

| Streams | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 1 | 0.152 | 0.135 (-11.4%) | 0.191 (+25.0%) |
| 2 | 0.233 | 0.233 (+0.0%) | 0.332 (+42.5%) |
| 3 | 0.371 | 0.334 (-10.0%) | 0.448 (+20.9%) |
| 4 | 0.444 | 0.408 (-8.0%) | 0.572 (+29.0%) |

### TTFT p95 (s)

| Streams | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 1 | 0.160 | 0.152 (-5.3%) | 0.197 (+22.9%) |
| 2 | 0.296 | 0.257 (-13.2%) | 0.359 (+21.5%) |
| 3 | 0.411 | 0.376 (-8.6%) | 0.533 (+29.8%) |
| 4 | 0.473 | 0.478 (+1.2%) | 0.658 (+39.3%) |

### TPOT (ms)

| Streams | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 1 | 10.6 | 14.0 (+32.2%) | 14.0 (+31.9%) |
| 2 | 14.1 | 30.4 (+115.0%) | 29.3 (+107.2%) |
| 3 | 17.5 | 34.4 (+96.7%) | 24.7 (+41.2%) |
| 4 | 20.5 | 24.4 (+19.1%) | 29.2 (+42.1%) |

### Draft acceptance (%)

| Streams | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 1 | 77.4% | – | 78.0% (+0.7%) |
| 2 | 77.0% | – | 80.2% (+4.2%) |
| 3 | 77.4% | – | 78.4% (+1.3%) |
| 4 | 77.8% | – | 79.1% (+1.7%) |

### Peak memory (GiB)

| Streams | llama.cpp 1.1.1-dev Q4_K_M + MTP Q4_0 (k=1, 4x32k) | llama.cpp 1.1.1-dev Q4_K_M (plain, 4x32k) | llama.cpp 1.1.1-dev Q8_0 + MTP Q8_0 (k=1, 4x32k) |
|---|---|---|---|
| 1 | 33.1 | 30.6 (-7.5%) | 46.7 (+41.4%) |
| 2 | 31.1 | 31.7 (+2.1%) | 46.7 (+50.2%) |
| 3 | 32.3 | 31.6 (-2.1%) | 46.7 (+44.6%) |
| 4 | 33.1 | 29.6 (-10.6%) | 46.7 (+40.8%) |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
