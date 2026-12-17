# Inkling-2-Mini on stock vLLM 0.35.0 (48 GiB tier, 131k, DSpark-7)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) | `inkling-2-mini-48gib` | 2026-12-15 | keystone=0.4.0, engine=vllm-0.35.0, gpu=A100-SXM4-80GB, drafter=dspark-k7, model_repo=thinkingmachines/Inkling-2-Mini, model_revision=ed40e7da625f594fc9c4990f5f66be24873c22d7 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 0.5k | 184 |
| 1k | 199 |
| 2k | 190 |
| 4k | 194 |
| 8k | 202 |
| 16k | 173 |
| 32k | 179 |
| 60k | 165 |

### Prompt processing (tok/s, higher is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 0.5k | 5,043 |
| 1k | 7,544 |
| 2k | 9,236 |
| 4k | 9,897 |
| 8k | 10,102 |
| 16k | 9,738 |
| 32k | 8,925 |
| 60k | 7,673 |

### Time to first token (s, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 0.5k | 0.103 |
| 1k | 0.131 |
| 2k | 0.221 |
| 4k | 0.408 |
| 8k | 0.789 |
| 16k | 1.64 |
| 32k | 3.62 |
| 60k | 7.91 |

### Time per output token (ms, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 0.5k | 5.42 |
| 1k | 5.02 |
| 2k | 5.26 |
| 4k | 5.16 |
| 8k | 4.94 |
| 16k | 5.78 |
| 32k | 5.59 |
| 60k | 6.06 |

### Total time (s, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 0.5k | 0.800 |
| 1k | 0.793 |
| 2k | 0.889 |
| 4k | 1.06 |
| 8k | 1.41 |
| 16k | 2.39 |
| 32k | 4.33 |
| 60k | 8.64 |

### Peak memory (GiB, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 0.5k | 36.9 |
| 1k | 36.9 |
| 2k | 36.9 |
| 4k | 36.9 |
| 8k | 36.9 |
| 16k | 36.9 |
| 32k | 36.9 |
| 60k | 36.9 |

### Output bytes per second (B/s, higher is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 0.5k | 791 |
| 1k | 921 |
| 2k | 908 |
| 4k | 852 |
| 8k | 869 |
| 16k | 804 |
| 32k | 783 |
| 60k | 736 |

## Concurrency

### Aggregate (tok/s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 1 | 189 |
| 2 | 287 |
| 4 | 473 |
| 8 | 643 |

### Per stream (tok/s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 1 | 193 |
| 2 | 154 |
| 4 | 125 |
| 8 | 97.9 |

### TTFT p50 (s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 1 | 0.048 |
| 2 | 0.062 |
| 4 | 0.094 |
| 8 | 0.147 |

### TTFT p95 (s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 1 | 0.055 |
| 2 | 0.075 |
| 4 | 0.140 |
| 8 | 0.185 |

### TPOT (ms)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 1 | 5.19 |
| 2 | 6.49 |
| 4 | 7.99 |
| 8 | 10.2 |

### Peak memory (GiB)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (48 GiB tier, 131k, 16 GiB KV) |
|---|---|
| 1 | 36.9 |
| 2 | 36.9 |
| 4 | 36.9 |
| 8 | 36.9 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
