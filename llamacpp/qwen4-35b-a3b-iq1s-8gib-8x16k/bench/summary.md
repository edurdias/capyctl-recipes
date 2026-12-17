# Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) | `qwen4-35b-a3b-8gib` | 2026-12-08 | keystone=0.2.3, engine=llamacpp-1.1.1-dev+8b8662c, gpu=RTX 4090 Laptop GPU 16GB (8.00 GiB pinned, 7.28 GiB available), quant=UD-IQ1_S, cpu_moe_layers=26, kv_cache_dtype=q8_0, revision=400b9113d44de8dfb8541a690aebbeaf8f597d3b |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 31.2 |
| 2k | 29.8 |
| 8k | 27.5 |
| 16k | 29.4 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 590 |
| 2k | 1,078 |
| 8k | 1,320 |
| 16k | 1,331 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 0.852 |
| 2k | 1.89 |
| 8k | 6.12 |
| 16k | 12.1 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 32.1 |
| 2k | 33.6 |
| 8k | 36.5 |
| 16k | 34.0 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 4.93 |
| 2k | 6.15 |
| 8k | 10.7 |
| 16k | 16.4 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 7.02 |
| 2k | 7.02 |
| 8k | 7.02 |
| 16k | 7.02 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 139 |
| 2k | 145 |
| 8k | 134 |
| 16k | 150 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 29.2 |
| 2 | 35.6 |
| 4 | 32.1 |
| 8 | 47.5 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 30.4 |
| 2 | 18.8 |
| 4 | 8.98 |
| 8 | 6.07 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 0.403 |
| 2 | 0.805 |
| 4 | 1.91 |
| 8 | 0.998 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 0.408 |
| 2 | 0.895 |
| 4 | 3.82 |
| 8 | 1.34 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 32.8 |
| 2 | 53.3 |
| 4 | 111 |
| 8 | 165 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B UD-IQ1_S --n-cpu-moe 26 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 7.02 |
| 2 | 7.02 |
| 4 | 7.02 |
| 8 | 7.02 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
