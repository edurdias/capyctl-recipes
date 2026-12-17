# MiMo-V2.6-Flash IQ2_XS_M-v2.1 on native llamacpp 1.1.1-dev (48 GiB -cmoe)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k).

| Series | Model | Measured | Meta |
|---|---|---|---|
| MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) | `mimo-v2.6-flash-48gib` | 2026-12-15 | keystone=0.4.0, engine=llamacpp-1.1.1-dev+0da2b846c, gpu=A100-SXM4-80GB, model_repo=TrevorJS/MiMo-V2.6-Flash-RL-GGUF, model_revision=dce9d8c8e576159b1e21c849b494fd1e4e550da2 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 0.5k | 6.82 |
| 1k | 5.98 |
| 2k | 7.30 |
| 4k | 8.12 |
| 8k | 7.95 |
| 16k | 7.37 |
| 24k | 7.91 |

### Prompt processing (tok/s, higher is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 0.5k | 48.7 |
| 1k | 81.2 |
| 2k | 136 |
| 4k | 160 |
| 8k | 162 |
| 16k | 160 |
| 24k | 162 |

### Time to first token (s, lower is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 0.5k | 10.4 |
| 1k | 12.2 |
| 2k | 15.0 |
| 4k | 25.3 |
| 8k | 49.8 |
| 16k | 99.9 |
| 24k | 149 |

### Time per output token (ms, lower is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 0.5k | 147 |
| 1k | 167 |
| 2k | 137 |
| 4k | 123 |
| 8k | 126 |
| 16k | 136 |
| 24k | 126 |

### Total time (s, lower is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 0.5k | 29.2 |
| 1k | 33.3 |
| 2k | 33.1 |
| 4k | 41.4 |
| 8k | 65.4 |
| 16k | 117 |
| 24k | 168 |

### Peak memory (GiB, lower is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 0.5k | 38.4 |
| 1k | 38.4 |
| 2k | 38.4 |
| 4k | 38.4 |
| 8k | 38.4 |
| 16k | 38.4 |
| 24k | 38.4 |

### Output bytes per second (B/s, higher is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 0.5k | 32.9 |
| 1k | 31.5 |
| 2k | 34.9 |
| 4k | 35.4 |
| 8k | 35.2 |
| 16k | 34.6 |
| 24k | 32.6 |

## Concurrency

### Aggregate (tok/s)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 1 | 5.52 |
| 2 | 5.33 |

### Per stream (tok/s)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 1 | 6.03 |
| 2 | 2.84 |

### TTFT p50 (s)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 1 | 7.99 |
| 2 | 11.4 |

### TTFT p95 (s)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 1 | 8.28 |
| 2 | 13.5 |

### TPOT (ms)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 1 | 166 |
| 2 | 353 |

### Peak memory (GiB)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 32000 MiB, 2x32k) |
|---|---|
| 1 | 38.4 |
| 2 | 38.4 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
