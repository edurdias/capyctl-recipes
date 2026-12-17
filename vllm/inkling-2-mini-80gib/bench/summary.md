# Inkling-2-Mini on stock vLLM 0.35.0 (80 GiB+ tier, 262k, DSpark-7)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) | `inkling-2-mini-80gib` | 2026-12-15 | keystone=0.4.0, engine=vllm-0.35.0, gpu=A100-SXM4-80GB, drafter=dspark-k7, model_repo=thinkingmachines/Inkling-2-Mini, model_revision=ed40e7da625f594fc9c4990f5f66be24873c22d7 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 0.5k | 184 |
| 1k | 199 |
| 2k | 190 |
| 4k | 194 |
| 8k | 202 |
| 16k | 173 |
| 32k | 179 |
| 64k | 155 |
| 110k | 169 |

### Prompt processing (tok/s, higher is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 0.5k | 5,173 |
| 1k | 7,593 |
| 2k | 9,244 |
| 4k | 9,895 |
| 8k | 10,054 |
| 16k | 9,709 |
| 32k | 8,906 |
| 64k | 7,533 |
| 110k | 6,145 |

### Time to first token (s, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 0.5k | 0.101 |
| 1k | 0.131 |
| 2k | 0.220 |
| 4k | 0.408 |
| 8k | 0.810 |
| 16k | 1.64 |
| 32k | 3.63 |
| 64k | 8.57 |
| 110k | 18.0 |

### Time per output token (ms, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 0.5k | 5.42 |
| 1k | 5.02 |
| 2k | 5.26 |
| 4k | 5.17 |
| 8k | 4.94 |
| 16k | 5.77 |
| 32k | 5.60 |
| 64k | 6.47 |
| 110k | 5.93 |

### Total time (s, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 0.5k | 0.798 |
| 1k | 0.792 |
| 2k | 0.889 |
| 4k | 1.06 |
| 8k | 1.41 |
| 16k | 2.40 |
| 32k | 4.34 |
| 64k | 9.35 |
| 110k | 18.8 |

### Peak memory (GiB, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 0.5k | 62.9 |
| 1k | 62.9 |
| 2k | 62.9 |
| 4k | 62.9 |
| 8k | 62.9 |
| 16k | 62.9 |
| 32k | 62.9 |
| 64k | 62.9 |
| 110k | 62.9 |

### Output bytes per second (B/s, higher is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 0.5k | 790 |
| 1k | 921 |
| 2k | 908 |
| 4k | 852 |
| 8k | 868 |
| 16k | 806 |
| 32k | 782 |
| 64k | 717 |
| 110k | 728 |

## Concurrency

### Aggregate (tok/s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 1 | 189 |
| 2 | 286 |
| 4 | 477 |
| 8 | 646 |

### Per stream (tok/s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 1 | 192 |
| 2 | 154 |
| 4 | 127 |
| 8 | 97.9 |

### TTFT p50 (s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 1 | 0.048 |
| 2 | 0.062 |
| 4 | 0.091 |
| 8 | 0.152 |

### TTFT p95 (s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 1 | 0.058 |
| 2 | 0.076 |
| 4 | 0.145 |
| 8 | 0.158 |

### TPOT (ms)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 1 | 5.20 |
| 2 | 6.49 |
| 4 | 7.85 |
| 8 | 10.2 |

### Peak memory (GiB)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (80 GiB+ tier, 262k, 42 GiB KV) |
|---|---|
| 1 | 62.9 |
| 2 | 62.9 |
| 4 | 62.9 |
| 8 | 62.9 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
