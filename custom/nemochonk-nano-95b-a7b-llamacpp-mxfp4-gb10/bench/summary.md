# Mistral 5 Nano (95B-A7B) Q8Trunk-MXFP4 + MTP-1 on 1× GB10

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1.

| Series | Model | Measured | Meta |
|---|---|---|---|
| llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 | `nemochonk-nano-q8trunk-mxfp4-mtp1-gb10` | 2026-12-18 | engine_peak_gib=62.0, gpu_process_gib=54.21 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 0.5k | 46.3 |
| 1k | 46.8 |
| 2k | 44.1 |
| 4k | 44.8 |
| 8k | 42.2 |
| 16k | 43.0 |
| 30k | 40.7 |

### Prompt processing (tok/s, higher is better)

| Context | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 0.5k | 728 |
| 1k | 891 |
| 2k | 974 |
| 4k | 1,013 |
| 8k | 1,032 |
| 16k | 1,026 |
| 30k | 999 |

### Time to first token (s, lower is better)

| Context | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 0.5k | 0.712 |
| 1k | 1.11 |
| 2k | 2.07 |
| 4k | 3.97 |
| 8k | 7.85 |
| 16k | 15.5 |
| 30k | 30.2 |

### Time per output token (ms, lower is better)

| Context | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 0.5k | 21.6 |
| 1k | 21.4 |
| 2k | 22.7 |
| 4k | 22.3 |
| 8k | 23.7 |
| 16k | 23.2 |
| 30k | 24.6 |

### Total time (s, lower is better)

| Context | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 0.5k | 3.43 |
| 1k | 3.86 |
| 2k | 4.94 |
| 4k | 6.79 |
| 8k | 10.9 |
| 16k | 18.5 |
| 30k | 33.2 |

### Output bytes per second (B/s, higher is better)

| Context | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 0.5k | 232 |
| 1k | 235 |
| 2k | 236 |
| 4k | 236 |
| 8k | 217 |
| 16k | 230 |
| 30k | 208 |

## Concurrency

### Aggregate (tok/s)

| Streams | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 1 | 44.3 |
| 2 | 64.4 |
| 3 | 78.6 |
| 4 | 87.1 |
| 5 | 103 |
| 6 | 107 |
| 7 | 114 |
| 8 | 122 |

### Per stream (tok/s)

| Streams | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 1 | 45.4 |
| 2 | 34.2 |
| 3 | 27.9 |
| 4 | 23.1 |
| 5 | 21.6 |
| 6 | 19.0 |
| 7 | 17.6 |
| 8 | 16.3 |

### TTFT p50 (s)

| Streams | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 1 | 0.294 |
| 2 | 0.467 |
| 3 | 0.686 |
| 4 | 0.868 |
| 5 | 1.14 |
| 6 | 1.11 |
| 7 | 1.07 |
| 8 | 0.498 |

### TTFT p95 (s)

| Streams | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 1 | 0.300 |
| 2 | 0.491 |
| 3 | 0.718 |
| 4 | 0.872 |
| 5 | 1.24 |
| 6 | 1.23 |
| 7 | 1.44 |
| 8 | 0.748 |

### TPOT (ms)

| Streams | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 1 | 22.0 |
| 2 | 29.2 |
| 3 | 35.8 |
| 4 | 43.2 |
| 5 | 46.2 |
| 6 | 52.7 |
| 7 | 56.7 |
| 8 | 61.3 |

### Draft acceptance (%)

| Streams | llama.cpp PR35025 Q8Trunk-MXFP4 MTP-1 |
|---|---|
| 1 | 67.1% |
| 2 | 63.0% |
| 3 | 62.2% |
| 4 | 61.2% |
| 5 | 61.5% |
| 6 | 58.7% |
| 7 | 64.0% |
| 8 | 60.8% |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
