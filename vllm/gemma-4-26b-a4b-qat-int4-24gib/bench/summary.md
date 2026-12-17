# Gemma 4 26B-A4B QAT INT4 on vLLM 0.34.0 (projected 24 GiB fit, measured on RTX 6000 Ada 48 GB)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) | `gemma-4-26b-a4b-int4-24gib` | 2026-12-11 | – |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 162 |
| 2k | 158 |
| 8k | 149 |
| 16k | 143 |
| 30k | 135 |

### Prompt processing (tok/s, higher is better)

| Context | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 9,424 |
| 2k | 15,443 |
| 8k | 13,962 |
| 16k | 12,629 |
| 30k | 10,814 |

### Time to first token (s, lower is better)

| Context | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 0.051 |
| 2k | 0.132 |
| 8k | 0.573 |
| 16k | 1.27 |
| 30k | 2.80 |

### Time per output token (ms, lower is better)

| Context | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 6.16 |
| 2k | 6.32 |
| 8k | 6.70 |
| 16k | 7.01 |
| 30k | 7.41 |

### Total time (s, lower is better)

| Context | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 0.835 |
| 2k | 0.936 |
| 8k | 1.42 |
| 16k | 2.17 |
| 30k | 3.74 |

### Peak memory (GiB, lower is better)

| Context | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 20.6 |
| 2k | 20.6 |
| 8k | 20.6 |
| 16k | 20.6 |
| 30k | 20.6 |

### Output bytes per second (B/s, higher is better)

| Context | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 0.5k | 862 |
| 2k | 854 |
| 8k | 794 |
| 16k | 698 |
| 30k | 665 |

## Concurrency

### Aggregate (tok/s)

| Streams | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 161 |
| 2 | 267 |
| 4 | 434 |
| 8 | 694 |

### Per stream (tok/s)

| Streams | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 163 |
| 2 | 136 |
| 4 | 111 |
| 8 | 88.1 |

### TTFT p50 (s)

| Streams | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 0.047 |
| 2 | 0.083 |
| 4 | 0.086 |
| 8 | 0.093 |

### TTFT p95 (s)

| Streams | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 0.049 |
| 2 | 0.091 |
| 4 | 0.096 |
| 8 | 0.094 |

### TPOT (ms)

| Streams | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 6.12 |
| 2 | 7.33 |
| 4 | 9.04 |
| 8 | 11.3 |

### Peak memory (GiB)

| Streams | Gemma 4 26B-A4B QAT INT4 (vLLM 0.34.0, measured on RTX 6000 Ada 48 GB) |
|---|---|
| 1 | 20.6 |
| 2 | 20.6 |
| 4 | 20.6 |
| 8 | 20.6 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
