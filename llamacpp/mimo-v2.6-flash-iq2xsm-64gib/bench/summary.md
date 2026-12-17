# MiMo-V2.6-Flash IQ2_XS_M-v2.1 on native llamacpp 1.1.1-dev (64 GiB -cmoe)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k).

| Series | Model | Measured | Meta |
|---|---|---|---|
| MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) | `mimo-v2.6-flash-64gib` | 2026-12-15 | keystone=0.4.0, engine=llamacpp-1.1.1-dev+0da2b846c, gpu=A100-SXM4-80GB, model_repo=TrevorJS/MiMo-V2.6-Flash-RL-GGUF, model_revision=dce9d8c8e576159b1e21c849b494fd1e4e550da2 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 0.5k | 12.0 |
| 1k | 11.5 |
| 2k | 14.1 |
| 4k | 15.9 |
| 8k | 14.6 |
| 16k | 14.4 |
| 24k | 14.3 |

### Prompt processing (tok/s, higher is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 0.5k | 65.0 |
| 1k | 102 |
| 2k | 182 |
| 4k | 200 |
| 8k | 204 |
| 16k | 201 |
| 24k | 201 |

### Time to first token (s, lower is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 0.5k | 7.76 |
| 1k | 9.83 |
| 2k | 11.0 |
| 4k | 20.0 |
| 8k | 40.0 |
| 16k | 79.6 |
| 24k | 121 |

### Time per output token (ms, lower is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 0.5k | 83.3 |
| 1k | 87.3 |
| 2k | 70.9 |
| 4k | 62.7 |
| 8k | 68.3 |
| 16k | 69.6 |
| 24k | 69.7 |

### Total time (s, lower is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 0.5k | 18.3 |
| 1k | 20.4 |
| 2k | 21.6 |
| 4k | 27.9 |
| 8k | 48.7 |
| 16k | 88.6 |
| 24k | 129 |

### Peak memory (GiB, lower is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 0.5k | 50.2 |
| 1k | 50.2 |
| 2k | 50.2 |
| 4k | 50.2 |
| 8k | 50.2 |
| 16k | 50.2 |
| 24k | 50.2 |

### Output bytes per second (B/s, higher is better)

| Context | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 0.5k | 57.3 |
| 1k | 57.3 |
| 2k | 63.5 |
| 4k | 69.1 |
| 8k | 64.8 |
| 16k | 69.2 |
| 24k | 59.1 |

## Concurrency

### Aggregate (tok/s)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 1 | 8.48 |
| 2 | 8.40 |

### Per stream (tok/s)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 1 | 9.48 |
| 2 | 4.63 |

### TTFT p50 (s)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 1 | 5.84 |
| 2 | 9.28 |

### TTFT p95 (s)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 1 | 6.40 |
| 2 | 11.5 |

### TPOT (ms)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 1 | 105 |
| 2 | 216 |

### Peak memory (GiB)

| Streams | MiMo-V2.6-Flash IQ2_XS_M-v2.1 llamacpp 0da2b84 (-cmoe 44000 MiB, 2x32k) |
|---|---|
| 1 | 50.2 |
| 2 | 50.2 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
