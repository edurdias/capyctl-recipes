# GLM-5.3-Flash UD-Q2_K_XL on native llamacpp 1.1.1-dev (48 GiB -cmoe)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k).

| Series | Model | Measured | Meta |
|---|---|---|---|
| GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) | `glm-5.3-flash-48gib` | 2026-12-15 | keystone=0.4.0, engine=llamacpp-1.1.1-dev+0da2b846c, gpu=A100-SXM4-80GB, model_repo=unsloth/GLM-5.3-Flash-GGUF, model_revision=a38483c8cd5df544f53d70fb281afe97369d5ab6 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 0.5k | 3.89 |
| 1k | 4.85 |
| 2k | 4.18 |
| 4k | 4.79 |
| 8k | 4.41 |
| 16k | 4.08 |
| 24k | 4.75 |

### Prompt processing (tok/s, higher is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 0.5k | 35.2 |
| 1k | 61.4 |
| 2k | 71.9 |
| 4k | 77.1 |
| 8k | 81.0 |
| 16k | 82.9 |
| 24k | 83.3 |

### Time to first token (s, lower is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 0.5k | 14.4 |
| 1k | 16.3 |
| 2k | 28.0 |
| 4k | 52.1 |
| 8k | 98.6 |
| 16k | 194 |
| 24k | 290 |

### Time per output token (ms, lower is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 0.5k | 257 |
| 1k | 206 |
| 2k | 239 |
| 4k | 209 |
| 8k | 227 |
| 16k | 245 |
| 24k | 211 |

### Total time (s, lower is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 0.5k | 47.2 |
| 1k | 44.0 |
| 2k | 58.4 |
| 4k | 79.3 |
| 8k | 128 |
| 16k | 229 |
| 24k | 322 |

### Peak memory (GiB, lower is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 0.5k | 36.5 |
| 1k | 36.5 |
| 2k | 36.5 |
| 4k | 36.5 |
| 8k | 36.5 |
| 16k | 36.5 |
| 24k | 36.5 |

### Output bytes per second (B/s, higher is better)

| Context | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 0.5k | 18.8 |
| 1k | 18.6 |
| 2k | 18.9 |
| 4k | 21.2 |
| 8k | 19.8 |
| 16k | 18.4 |
| 24k | 19.8 |

## Concurrency

### Aggregate (tok/s)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 1 | 3.53 |
| 2 | 3.36 |

### Per stream (tok/s)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 1 | 3.75 |
| 2 | 1.78 |

### TTFT p50 (s)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 1 | 8.95 |
| 2 | 18.0 |

### TTFT p95 (s)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 1 | 9.90 |
| 2 | 19.8 |

### TPOT (ms)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 1 | 267 |
| 2 | 561 |

### Peak memory (GiB)

| Streams | GLM-5.3-Flash UD-Q2_K_XL llamacpp 0da2b84 (-cmoe 28000 MiB, 2x32k) |
|---|---|
| 1 | 36.5 |
| 2 | 36.5 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
