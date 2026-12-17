# Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) | `qwen4-35b-a3b-8gib` | 2026-12-08 | keystone=0.2.3, engine=llamacpp-1.1.1-dev+8b8662c, gpu=RTX 4090 Laptop GPU 16GB (8.00 GiB pinned, 7.28 GiB available), quant=UD-IQ1_S, cpu_moe_layers=16, kv_cache_dtype=q8_0, revision=400b9113d44de8dfb8541a690aebbeaf8f597d3b |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 42.5 |
| 2k | 41.3 |
| 8k | 40.5 |
| 16k | 42.6 |
| 30k | 42.9 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 977 |
| 2k | 1,375 |
| 8k | 1,588 |
| 16k | 1,679 |
| 30k | 1,697 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 0.520 |
| 2k | 1.47 |
| 8k | 5.02 |
| 16k | 9.53 |
| 30k | 17.8 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 23.5 |
| 2k | 24.2 |
| 8k | 24.7 |
| 16k | 23.5 |
| 30k | 23.3 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 3.50 |
| 2k | 4.57 |
| 8k | 8.16 |
| 16k | 12.5 |
| 30k | 20.8 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 6.81 |
| 2k | 6.81 |
| 8k | 6.81 |
| 16k | 6.81 |
| 30k | 6.81 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 199 |
| 2k | 193 |
| 8k | 201 |
| 16k | 214 |
| 30k | 209 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 37.0 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 38.0 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 0.333 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 0.516 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 26.3 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B UD-IQ1_S 1x32k --n-cpu-moe 16 (Keystone 0.2.3, llama.cpp 8b8662c, 8 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 6.81 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
