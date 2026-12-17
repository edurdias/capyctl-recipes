# Qwen3.6-35B-A3B AWQ-4bit on vLLM 0.34.0 (32 GiB target, measured on RTX 6000 Ada 48 GB)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) | `qwen3.6-35b-a3b-awq-24gib` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 150 |
| 2k | 150 |
| 8k | 149 |
| 16k | 145 |
| 30k | 143 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 5,134 |
| 2k | 10,350 |
| 8k | 13,143 |
| 16k | 13,313 |
| 30k | 12,184 |

### Time to first token (s, lower is better)

| Context | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 0.101 |
| 2k | 0.196 |
| 8k | 0.620 |
| 16k | 1.20 |
| 30k | 2.48 |

### Time per output token (ms, lower is better)

| Context | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 6.65 |
| 2k | 6.66 |
| 8k | 6.73 |
| 16k | 6.87 |
| 30k | 6.98 |

### Total time (s, lower is better)

| Context | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 0.945 |
| 2k | 1.04 |
| 8k | 1.48 |
| 16k | 2.08 |
| 30k | 3.37 |

### Peak memory (GiB, lower is better)

| Context | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 25.4 |
| 2k | 25.4 |
| 8k | 25.4 |
| 16k | 25.4 |
| 30k | 25.4 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 604 |
| 2k | 530 |
| 8k | 558 |
| 16k | 537 |
| 30k | 544 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 146 |
| 2 | 244 |
| 4 | 427 |

### Per stream (tok/s)

| Streams | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 150 |
| 2 | 127 |
| 4 | 111 |

### TTFT p50 (s)

| Streams | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 0.088 |
| 2 | 0.174 |
| 4 | 0.177 |

### TTFT p95 (s)

| Streams | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 0.092 |
| 2 | 0.181 |
| 4 | 0.194 |

### TPOT (ms)

| Streams | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 6.67 |
| 2 | 7.88 |
| 4 | 9.03 |

### Peak memory (GiB)

| Streams | Qwen3.6-35B-A3B AWQ-4bit (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 25.4 |
| 2 | 25.4 |
| 4 | 25.4 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
