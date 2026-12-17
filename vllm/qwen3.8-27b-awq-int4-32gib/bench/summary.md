# Qwen3.8-27B AWQ-INT4 on vLLM 0.34.0 (32 GiB target, measured on RTX 6000 Ada 48 GB)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) | `qwen3.8-27b-int4-24gib` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 47.7 |
| 2k | 47.6 |
| 8k | 46.9 |
| 16k | 46.3 |
| 30k | 45.3 |

### Prompt processing (tok/s, higher is better)

| Context | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 2,783 |
| 2k | 2,804 |
| 8k | 2,713 |
| 16k | 2,584 |
| 30k | 2,401 |

### Time to first token (s, lower is better)

| Context | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 0.175 |
| 2k | 0.728 |
| 8k | 2.96 |
| 16k | 6.22 |
| 30k | 12.6 |

### Time per output token (ms, lower is better)

| Context | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 21.0 |
| 2k | 21.0 |
| 8k | 21.3 |
| 16k | 21.6 |
| 30k | 22.1 |

### Total time (s, lower is better)

| Context | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 2.84 |
| 2k | 3.40 |
| 8k | 5.66 |
| 16k | 8.96 |
| 30k | 15.4 |

### Peak memory (GiB, lower is better)

| Context | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 21.8 |
| 2k | 21.8 |
| 8k | 21.8 |
| 16k | 21.8 |
| 30k | 21.8 |

### Output bytes per second (B/s, higher is better)

| Context | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 248 |
| 2k | 215 |
| 8k | 216 |
| 16k | 191 |
| 30k | 203 |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 47.3 |
| 2 | 89.6 |
| 4 | 175 |
| 8 | 341 |

### Per stream (tok/s)

| Streams | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 47.6 |
| 2 | 45.5 |
| 4 | 44.5 |
| 8 | 43.8 |

### TTFT p50 (s)

| Streams | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 0.099 |
| 2 | 0.200 |
| 4 | 0.220 |
| 8 | 0.353 |

### TTFT p95 (s)

| Streams | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 0.115 |
| 2 | 0.205 |
| 4 | 0.233 |
| 8 | 0.372 |

### TPOT (ms)

| Streams | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 21.0 |
| 2 | 22.0 |
| 4 | 22.5 |
| 8 | 22.8 |

### Peak memory (GiB)

| Streams | Qwen3.8-27B AWQ-INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 21.8 |
| 2 | 21.8 |
| 4 | 21.8 |
| 8 | 21.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
