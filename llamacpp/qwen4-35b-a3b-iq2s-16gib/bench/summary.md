# Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) | `qwen4-35b-a3b-16gib` | 2026-12-08 | keystone=0.2.3, engine=llamacpp-1.1.1-dev+8b8662c, gpu=RTX 4090 Laptop GPU 16GB, quant=UD-IQ2_S, revision=400b9113d44de8dfb8541a690aebbeaf8f597d3b |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 0.5k | 107 |
| 2k | 104 |
| 8k | 103 |
| 16k | 103 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 0.5k | 2,186 |
| 2k | 3,472 |
| 8k | 4,221 |
| 16k | 4,181 |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 0.5k | 0.226 |
| 2k | 0.582 |
| 8k | 1.90 |
| 16k | 3.84 |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 0.5k | 9.32 |
| 2k | 9.60 |
| 8k | 9.69 |
| 16k | 9.75 |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 0.5k | 1.42 |
| 2k | 1.81 |
| 8k | 3.13 |
| 16k | 5.08 |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 0.5k | 13.8 |
| 2k | 13.8 |
| 8k | 13.8 |
| 16k | 13.8 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 0.5k | 535 |
| 2k | 527 |
| 8k | 519 |
| 16k | 518 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 1 | 104 |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 1 | 107 |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 1 | 0.145 |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 1 | 0.153 |

### TPOT (ms)

| Streams | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 1 | 9.34 |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B UD-IQ2_S (Keystone 0.2.3, llama.cpp 8b8662c, RTX 4090 Laptop 16GB) |
|---|---|
| 1 | 13.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
