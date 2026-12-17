# GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) vs GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) vs GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) vs GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) vs GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | `gpt-oss-20b-16gib` | 2026-12-08 | – |
| GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | `gpt-oss-20b-12gib` | 2026-12-08 | – |
| GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | `gpt-oss-20b-12gib-8x16k` | 2026-12-08 | – |
| GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | `gpt-oss-20b-8gib` | 2026-12-08 | – |
| GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) | `gpt-oss-20b-8gib-8x16k` | 2026-12-08 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 0.5k | 151 | 86.9 (-42.3%) | 63.6 (-57.8%) | 31.5 (-79.1%) | 31.0 (-79.4%) |
| 2k | 148 | 85.7 (-42.2%) | 64.8 (-56.2%) | 30.8 (-79.2%) | 31.9 (-78.5%) |
| 8k | 139 | 84.3 (-39.5%) | 55.9 (-59.9%) | 30.7 (-77.9%) | 28.2 (-79.7%) |
| 15k | 130 | – | 53.1 (-59.1%) | – | 26.3 (-79.7%) |
| 16k | – | 78.5 | – | 32.2 | – |
| 30k | – | 72.6 | – | 29.6 | – |

### Prompt processing (tok/s, higher is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 0.5k | 4,239 | 2,085 (-50.8%) | 1,310 (-69.1%) | 649 (-84.7%) | 574 (-86.5%) |
| 2k | 5,349 | 2,862 (-46.5%) | 1,464 (-72.6%) | 897 (-83.2%) | 668 (-87.5%) |
| 8k | 6,162 | 3,143 (-49.0%) | 1,747 (-71.7%) | 1,018 (-83.5%) | 840 (-86.4%) |
| 15k | 5,986 | – | 1,829 (-69.4%) | – | 856 (-85.7%) |
| 16k | – | 3,108 | – | 1,034 | – |
| 30k | – | 2,969 | – | 1,032 | – |

### Time to first token (s, lower is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 0.5k | 0.119 | 0.242 (+103.3%) | 0.385 (+223.5%) | 0.779 (+553.7%) | 0.873 (+633.0%) |
| 2k | 0.386 | 0.719 (+86.2%) | 1.40 (+262.0%) | 2.25 (+483.0%) | 3.04 (+687.4%) |
| 8k | 1.30 | 2.56 (+97.7%) | 4.57 (+252.8%) | 7.92 (+511.2%) | 9.61 (+641.5%) |
| 15k | 2.53 | – | 8.22 (+224.7%) | – | 17.7 (+598.4%) |
| 16k | – | 5.15 | – | 15.6 | – |
| 30k | – | 10.2 | – | 29.3 | – |

### Time per output token (ms, lower is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 0.5k | 6.64 | 11.5 (+73.3%) | 15.7 (+136.9%) | 31.8 (+379.0%) | 32.3 (+386.4%) |
| 2k | 6.75 | 11.7 (+72.9%) | 15.4 (+128.5%) | 32.5 (+381.2%) | 31.5 (+366.2%) |
| 8k | 7.18 | 11.9 (+65.2%) | 17.9 (+149.2%) | 32.6 (+353.5%) | 35.6 (+395.7%) |
| 15k | 7.70 | – | 18.8 (+144.4%) | – | 38.0 (+393.8%) |
| 16k | – | 12.7 | – | 31.1 | – |
| 30k | – | 13.8 | – | 33.7 | – |

### Total time (s, lower is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 0.5k | 0.962 | 1.71 (+78.1%) | 2.39 (+148.9%) | 4.79 (+398.1%) | 4.97 (+416.8%) |
| 2k | 1.25 | 2.20 (+76.7%) | 3.36 (+169.4%) | 6.38 (+411.7%) | 7.04 (+464.7%) |
| 8k | 2.21 | 4.07 (+84.3%) | 6.85 (+210.1%) | 12.1 (+446.9%) | 14.1 (+540.0%) |
| 15k | 3.51 | – | 10.6 (+202.5%) | – | 22.5 (+541.8%) |
| 16k | – | 6.77 | – | 19.6 | – |
| 30k | – | 11.9 | – | 33.5 | – |

### Peak memory (GiB, lower is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 0.5k | 13.0 | 10.8 (-16.3%) | 11.0 (-15.1%) | 6.89 (-46.8%) | 7.05 (-45.6%) |
| 2k | 13.0 | 10.8 (-16.3%) | 11.0 (-15.1%) | 6.89 (-46.8%) | 7.05 (-45.6%) |
| 8k | 13.0 | 10.8 (-16.3%) | 11.0 (-15.1%) | 6.90 (-46.8%) | 7.05 (-45.6%) |
| 15k | 13.0 | – | 11.0 (-15.1%) | – | 7.05 (-45.5%) |
| 16k | – | 10.8 | – | 6.90 | – |
| 30k | – | 10.8 | – | 6.90 | – |

### Output bytes per second (B/s, higher is better)

| Context | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 0.5k | 724 | 435 (-39.9%) | 305 (-57.8%) | 158 (-78.2%) | 142 (-80.4%) |
| 2k | 693 | 410 (-40.8%) | 303 (-56.2%) | 148 (-78.7%) | 159 (-77.1%) |
| 8k | 683 | 391 (-42.8%) | 260 (-62.0%) | 148 (-78.3%) | 133 (-80.6%) |
| 15k | 600 | – | 240 (-60.0%) | – | 123 (-79.5%) |
| 16k | – | 372 | – | 158 | – |
| 30k | – | 363 | – | 139 | – |

## Concurrency

### Aggregate (tok/s)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 1 | 146 | 83.2 (-43.0%) | 53.4 (-63.5%) | 30.1 (-79.4%) | 27.1 (-81.4%) |
| 2 | 201 | – | 66.6 (-66.8%) | – | 26.8 (-86.7%) |
| 4 | 253 | – | 74.0 (-70.8%) | – | 35.4 (-86.0%) |
| 8 | 324 | – | 89.1 (-72.5%) | – | 38.2 (-88.2%) |

### Per stream (tok/s)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 1 | 150 | 86.3 (-42.3%) | 55.3 (-63.1%) | 31.2 (-79.1%) | 28.3 (-81.1%) |
| 2 | 103 | – | 34.6 (-66.5%) | – | 14.0 (-86.4%) |
| 4 | 65.3 | – | 19.2 (-70.6%) | – | 9.35 (-85.7%) |
| 8 | 41.0 | – | 11.3 (-72.5%) | – | 4.83 (-88.2%) |

### TTFT p50 (s)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 1 | 0.079 | 0.214 (+170.3%) | 0.348 (+338.9%) | 0.669 (+744.4%) | 0.786 (+892.3%) |
| 2 | 0.134 | – | 0.637 (+375.9%) | – | 1.75 (+1205.8%) |
| 4 | 0.206 | – | 1.06 (+413.3%) | – | 3.12 (+1412.8%) |
| 8 | 0.164 | – | 0.696 (+325.0%) | – | 1.42 (+768.0%) |

### TTFT p95 (s)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 1 | 0.087 | 0.225 (+159.1%) | 0.371 (+326.1%) | 1.00 (+1054.9%) | 0.823 (+845.8%) |
| 2 | 0.144 | – | 0.662 (+359.9%) | – | 1.94 (+1246.1%) |
| 4 | 0.244 | – | 1.19 (+385.2%) | – | 3.66 (+1397.2%) |
| 8 | 0.222 | – | 0.729 (+228.5%) | – | 1.55 (+596.4%) |

### TPOT (ms)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 1 | 6.69 | 11.6 (+73.4%) | 18.1 (+170.7%) | 32.0 (+378.9%) | 35.4 (+429.3%) |
| 2 | 9.70 | – | 28.9 (+198.1%) | – | 73.2 (+655.1%) |
| 4 | 15.3 | – | 52.1 (+240.3%) | – | 108 (+601.7%) |
| 8 | 24.4 | – | 88.5 (+263.1%) | – | 207 (+748.7%) |

### Peak memory (GiB)

| Streams | GPT-OSS-20B MXFP4 16 GiB (8x16k Q8 KV) | GPT-OSS-20B MXFP4 12 GiB (1x32k, --n-cpu-moe 2) | GPT-OSS-20B MXFP4 12 GiB (8x16k, --n-cpu-moe 5) | GPT-OSS-20B MXFP4 8 GiB (1x32k, --n-cpu-moe 12) | GPT-OSS-20B MXFP4 8 GiB (8x16k, --n-cpu-moe 15) |
|---|---|---|---|---|---|
| 1 | 13.0 | 10.8 (-16.3%) | 11.0 (-15.1%) | 6.90 (-46.8%) | 7.05 (-45.5%) |
| 2 | 13.0 | – | 11.0 (-15.1%) | – | 7.05 (-45.5%) |
| 4 | 13.0 | – | 11.0 (-15.1%) | – | 7.05 (-45.5%) |
| 8 | 13.0 | – | 11.0 (-15.1%) | – | 7.05 (-45.6%) |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
