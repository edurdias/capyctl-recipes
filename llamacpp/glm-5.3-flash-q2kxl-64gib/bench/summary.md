# GLM-5.3-Flash UD-Q2_K_XL on native llamacpp 1.1.1-dev (64 GiB -cmoe)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k).

| Series | Model | Measured | Meta |
|---|---|---|---|
| GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) | `glm-5.3-flash-64gib` | 2026-12-15 | keystone=0.4.0, engine=llamacpp-1.1.1-dev+0da2b846c, gpu=A100-SXM4-80GB, model_repo=unsloth/GLM-5.3-Flash-GGUF, model_revision=a38483c8cd5df544f53d70fb281afe97369d5ab6 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 0.5k | 6.43 |
| 1k | 7.85 |
| 2k | 6.50 |
| 4k | 7.66 |
| 8k | 7.37 |
| 16k | 6.75 |
| 24k | 7.81 |

### Prompt processing (tok/s, higher is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 0.5k | 45.3 |
| 1k | 81.1 |
| 2k | 90.4 |
| 4k | 98.6 |
| 8k | 102 |
| 16k | 103 |
| 24k | 104 |

### Time to first token (s, lower is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 0.5k | 11.1 |
| 1k | 12.2 |
| 2k | 22.3 |
| 4k | 41.0 |
| 8k | 79.9 |
| 16k | 156 |
| 24k | 232 |

### Time per output token (ms, lower is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 0.5k | 156 |
| 1k | 127 |
| 2k | 154 |
| 4k | 131 |
| 8k | 136 |
| 16k | 148 |
| 24k | 128 |

### Total time (s, lower is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 0.5k | 30.6 |
| 1k | 28.4 |
| 2k | 41.8 |
| 4k | 57.9 |
| 8k | 96.5 |
| 16k | 174 |
| 24k | 253 |

### Peak memory (GiB, lower is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 0.5k | 50.2 |
| 1k | 50.2 |
| 2k | 50.2 |
| 4k | 50.2 |
| 8k | 50.2 |
| 16k | 50.2 |
| 24k | 50.2 |

### Output bytes per second (B/s, higher is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 0.5k | 31.9 |
| 1k | 31.1 |
| 2k | 30.9 |
| 4k | 34.3 |
| 8k | 33.8 |
| 16k | 29.8 |
| 24k | 32.6 |

## Concurrency

### Aggregate (tok/s)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 1 | 5.17 |
| 2 | 5.12 |

### Per stream (tok/s)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 1 | 5.54 |
| 2 | 2.71 |

### TTFT p50 (s)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 1 | 6.84 |
| 2 | 12.6 |

### TTFT p95 (s)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 1 | 7.30 |
| 2 | 14.1 |

### TPOT (ms)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 1 | 180 |
| 2 | 369 |

### Peak memory (GiB)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 42000 MiB, 2x32k) |
|---|---|
| 1 | 50.2 |
| 2 | 50.2 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
