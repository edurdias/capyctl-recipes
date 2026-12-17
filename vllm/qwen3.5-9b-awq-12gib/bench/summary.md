# Qwen3.5-9B AWQ-4bit on vLLM 0.35.0 (projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) | `qwen35-9b-awq-vllm` | 2026-12-11 | keystone=0.2.3, engine=vllm-0.35.0, gpu=RTX-4090-Laptop-16GB, model_revision=e4d2d39cede8c5d1716d824cd843e2889c648083 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 0.5k | 84.0 |
| 1k | 84.0 |
| 2k | 83.8 |
| 4k | 83.2 |
| 8k | 82.4 |
| 16k | 80.8 |
| 30k | 78.3 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 0.5k | 3,575 |
| 1k | 4,646 |
| 2k | 4,970 |
| 4k | 4,998 |
| 8k | 4,917 |
| 16k | 4,685 |
| 30k | 4,389 |

### Time to first token (s, lower is better)

| Context | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 0.5k | 0.145 |
| 1k | 0.213 |
| 2k | 0.408 |
| 4k | 0.808 |
| 8k | 1.65 |
| 16k | 3.42 |
| 30k | 6.88 |

### Time per output token (ms, lower is better)

| Context | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 0.5k | 11.9 |
| 1k | 11.9 |
| 2k | 11.9 |
| 4k | 12.0 |
| 8k | 12.1 |
| 16k | 12.4 |
| 30k | 12.8 |

### Total time (s, lower is better)

| Context | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 0.5k | 1.66 |
| 1k | 1.72 |
| 2k | 1.92 |
| 4k | 2.34 |
| 8k | 3.19 |
| 16k | 5.04 |
| 30k | 8.50 |

### Peak memory (GiB, lower is better)

| Context | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 0.5k | 10.7 |
| 1k | 10.7 |
| 2k | 10.8 |
| 4k | 10.8 |
| 8k | 10.8 |
| 16k | 10.8 |
| 30k | 10.8 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 0.5k | 342 |
| 1k | 337 |
| 2k | 349 |
| 4k | 339 |
| 8k | 336 |
| 16k | 309 |
| 30k | 321 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 1 | 82.7 |
| 2 | 158 |
| 4 | 306 |
| 8 | 570 |

### Per stream (tok/s)

| Streams | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 1 | 83.7 |
| 2 | 80.6 |
| 4 | 78.0 |
| 8 | 73.9 |

### TTFT p50 (s)

| Streams | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 1 | 0.076 |
| 2 | 0.141 |
| 4 | 0.142 |
| 8 | 0.262 |

### TTFT p95 (s)

| Streams | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 1 | 0.152 |
| 2 | 0.178 |
| 4 | 0.162 |
| 8 | 0.310 |

### TPOT (ms)

| Streams | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 1 | 12.0 |
| 2 | 12.4 |
| 4 | 12.8 |
| 8 | 13.5 |

### Peak memory (GiB)

| Streams | Qwen3.5-9B AWQ-4bit (vLLM 0.35.0, projected 12 GiB fit, measured on RTX 4090 Laptop 16 GB) |
|---|---|
| 1 | 10.8 |
| 2 | 10.8 |
| 4 | 10.8 |
| 8 | 10.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
