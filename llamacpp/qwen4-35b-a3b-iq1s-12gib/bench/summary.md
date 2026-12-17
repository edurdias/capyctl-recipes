# Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) | `qwen4-35b-a3b-12gib` | 2026-12-08 | keystone=0.2.3, engine=llamacpp-1.1.1-dev+8b8662c, gpu=RTX 4090 Laptop GPU 16GB (4.00 GiB pinned, <=11.9 GiB available), quant=UD-IQ1_S, revision=400b9113d44de8dfb8541a690aebbeaf8f597d3b |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 115 |
| 2k | 113 |
| 8k | 113 |
| 16k | 111 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 2,028 |
| 2k | 3,070 |
| 8k | 3,646 |
| 16k | 3,670 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 0.252 |
| 2k | 0.663 |
| 8k | 2.20 |
| 16k | 4.39 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 8.73 |
| 2k | 8.84 |
| 8k | 8.88 |
| 16k | 8.98 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 1.36 |
| 2k | 1.81 |
| 8k | 3.33 |
| 16k | 5.54 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 9.70 |
| 2k | 9.70 |
| 8k | 9.70 |
| 16k | 9.70 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 0.5k | 557 |
| 2k | 560 |
| 8k | 544 |
| 16k | 557 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 111 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 114 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 0.148 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 0.149 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 8.77 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B UD-IQ1_S (Keystone 0.2.3, llama.cpp 8b8662c, 12 GiB cap on RTX 4090 Laptop) |
|---|---|
| 1 | 9.70 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
