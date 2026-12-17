# Inkling-2-Mini on stock vLLM 0.35.0 (32 GiB tier, 32k, DSpark-7)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) | `inkling-2-mini-32gib` | 2026-12-15 | keystone=0.4.0, engine=vllm-0.35.0, gpu=A100-SXM4-80GB, drafter=dspark-k7, model_repo=thinkingmachines/Inkling-2-Mini, model_revision=ed40e7da625f594fc9c4990f5f66be24873c22d7 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 0.5k | 184 |
| 1k | 199 |
| 2k | 190 |
| 4k | 194 |
| 8k | 202 |
| 16k | 173 |
| 24k | 175 |
| 30k | 172 |

### Prompt processing (tok/s, higher is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 0.5k | 5,154 |
| 1k | 7,617 |
| 2k | 9,211 |
| 4k | 9,883 |
| 8k | 10,033 |
| 16k | 9,709 |
| 24k | 9,335 |
| 30k | 8,993 |

### Time to first token (s, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 0.5k | 0.100 |
| 1k | 0.130 |
| 2k | 0.221 |
| 4k | 0.409 |
| 8k | 0.809 |
| 16k | 1.64 |
| 24k | 2.58 |
| 30k | 3.35 |

### Time per output token (ms, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 0.5k | 5.42 |
| 1k | 5.02 |
| 2k | 5.26 |
| 4k | 5.16 |
| 8k | 4.94 |
| 16k | 5.77 |
| 24k | 5.71 |
| 30k | 5.82 |

### Total time (s, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 0.5k | 0.788 |
| 1k | 0.795 |
| 2k | 0.890 |
| 4k | 1.06 |
| 8k | 1.42 |
| 16k | 2.39 |
| 24k | 3.34 |
| 30k | 4.10 |

### Peak memory (GiB, lower is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 0.5k | 27.8 |
| 1k | 27.8 |
| 2k | 27.8 |
| 4k | 27.8 |
| 8k | 27.8 |
| 16k | 27.8 |
| 24k | 27.8 |
| 30k | 27.8 |

### Output bytes per second (B/s, higher is better)

| Context | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 0.5k | 790 |
| 1k | 921 |
| 2k | 908 |
| 4k | 853 |
| 8k | 868 |
| 16k | 805 |
| 24k | 833 |
| 30k | 741 |

## Concurrency

### Aggregate (tok/s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 1 | 189 |
| 2 | 276 |
| 4 | 445 |
| 8 | 646 |

### Per stream (tok/s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 1 | 192 |
| 2 | 154 |
| 4 | 127 |
| 8 | 97.8 |

### TTFT p50 (s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 1 | 0.050 |
| 2 | 0.067 |
| 4 | 0.095 |
| 8 | 0.146 |

### TTFT p95 (s)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 1 | 0.055 |
| 2 | 0.198 |
| 4 | 0.411 |
| 8 | 0.158 |

### TPOT (ms)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 1 | 5.20 |
| 2 | 6.51 |
| 4 | 7.85 |
| 8 | 10.2 |

### Peak memory (GiB)

| Streams | Inkling-2-Mini vLLM 0.35.0 + DSpark-7 (32 GiB tier, 32k, 7 GiB KV) |
|---|---|
| 1 | 27.8 |
| 2 | 27.8 |
| 4 | 27.8 |
| 8 | 27.8 |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
