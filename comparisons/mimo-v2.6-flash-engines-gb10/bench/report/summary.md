# MiMo-V2.6-Flash on NVIDIA GB10: vLLM 0.34.0 vs SGLang (2× GB10) vs llama.cpp v1.1.0 (1× GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10).

| Series | Model | Measured | Meta |
|---|---|---|---|
| vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | `mimo-v2.6-flash-mxfp4-2xgb10` | 2026-12-12 | keystone=0.2.3, gpu=2xGB10 |
| vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | `mimo-v2.6-flash-vllm-marlin-2xgb10` | 2026-12-12 | keystone=0.2.3, gpu=2xGB10 |
| SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | `mimo-v2.6-flash-sglang-marlin-2xgb10` | 2026-12-12 | keystone=0.2.3, gpu=2xGB10 |
| llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) | `mimo-v2.6-flash-iq2xsm-gb10` | 2026-12-12 | keystone=0.2.3, gpu=1xGB10 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|---|---|---|
| 1k | 36.6 | 28.9 (-21.2%) | 27.1 (-26.1%) | 30.5 (-16.8%) |
| 8k | 37.2 | 28.4 (-23.7%) | 26.6 (-28.4%) | 28.9 (-22.5%) |
| 24k | 36.9 | 27.5 (-25.5%) | 25.6 (-30.8%) | 27.5 (-25.6%) |
| 48k | 35.1 | 26.5 (-24.5%) | 24.2 (-30.9%) | – |

### Prompt processing (tok/s, higher is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|---|---|---|
| 1k | 1,726 | 1,719 (-0.4%) | 1,406 (-18.5%) | 612 (-64.5%) |
| 8k | 2,293 | 2,393 (+4.4%) | 1,846 (-19.5%) | 794 (-65.4%) |
| 24k | 1,985 | 2,071 (+4.3%) | 1,661 (-16.3%) | 775 (-61.0%) |
| 48k | 1,635 | 1,676 (+2.5%) | 1,380 (-15.6%) | – |

### Time to first token (s, lower is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|---|---|---|
| 1k | 0.582 | 0.585 (+0.4%) | 0.713 (+22.5%) | 1.63 (+179.1%) |
| 8k | 3.49 | 3.35 (-3.8%) | 4.35 (+24.7%) | 10.1 (+189.2%) |
| 24k | 12.2 | 11.7 (-4.1%) | 14.5 (+19.5%) | 31.2 (+156.3%) |
| 48k | 29.7 | 28.8 (-3.1%) | 35.0 (+17.6%) | – |

### Time per output token (ms, lower is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|---|---|---|
| 1k | 27.3 | 34.6 (+27.0%) | 36.9 (+35.4%) | 32.8 (+20.2%) |
| 8k | 26.9 | 35.2 (+31.1%) | 37.5 (+39.7%) | 34.7 (+29.0%) |
| 24k | 27.1 | 36.3 (+34.2%) | 39.1 (+44.5%) | 36.4 (+34.4%) |
| 48k | 28.5 | 37.8 (+32.5%) | 41.3 (+44.7%) | – |

### Total time (s, lower is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|---|---|---|
| 1k | 4.05 | 4.98 (+23.0%) | 5.41 (+33.6%) | 5.80 (+43.2%) |
| 8k | 6.90 | 7.82 (+13.3%) | 9.12 (+32.1%) | 14.5 (+110.0%) |
| 24k | 15.6 | 16.3 (+4.3%) | 19.5 (+25.0%) | 35.8 (+129.5%) |
| 48k | 33.4 | 33.6 (+0.7%) | 40.2 (+20.6%) | – |

### Output bytes per second (B/s, higher is better)

| Context | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|---|---|---|
| 1k | 177 | 145 (-17.8%) | 137 (-22.3%) | 156 (-12.1%) |
| 8k | 183 | 144 (-20.9%) | 131 (-28.5%) | 133 (-27.4%) |
| 24k | 185 | 135 (-27.2%) | 128 (-31.2%) | 130 (-30.1%) |
| 48k | 175 | 135 (-23.3%) | 123 (-29.8%) | – |

## Concurrency

### Aggregate (tok/s)

| Streams | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|---|---|---|
| 1 | 36.8 | 27.8 (-24.6%) | 25.6 (-30.6%) | 28.8 (-21.7%) |
| 2 | 53.2 | 42.8 (-19.6%) | 43.4 (-18.4%) | 28.1 (-47.1%) |
| 4 | 73.9 | 61.2 (-17.1%) | 62.1 (-15.9%) | 47.9 (-35.1%) |
| 8 | 102 | 83.7 (-18.3%) | 85.1 (-17.0%) | – |

### Per stream (tok/s)

| Streams | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|---|---|---|
| 1 | 39.9 | 29.2 (-26.7%) | 26.8 (-32.9%) | 31.5 (-21.0%) |
| 2 | 29.6 | 22.7 (-23.1%) | 22.2 (-25.1%) | 15.3 (-48.3%) |
| 4 | 20.6 | 16.3 (-20.7%) | 15.7 (-23.6%) | 13.5 (-34.4%) |
| 8 | 14.1 | 11.0 (-22.2%) | 10.7 (-24.2%) | – |

### TTFT p50 (s)

| Streams | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|---|---|---|
| 1 | 0.263 | 0.262 (-0.2%) | 0.260 (-1.3%) | 0.410 (+55.7%) |
| 2 | 0.412 | 0.373 (-9.5%) | 0.167 (-59.4%) | 0.781 (+89.6%) |
| 4 | 0.537 | 0.612 (+13.8%) | 0.162 (-69.8%) | 1.26 (+135.4%) |
| 8 | 0.707 | 0.687 (-2.9%) | 0.183 (-74.1%) | – |

### TTFT p95 (s)

| Streams | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|---|---|---|
| 1 | 0.286 | 0.264 (-7.6%) | 0.269 (-5.8%) | 0.426 (+49.1%) |
| 2 | 0.544 | 0.492 (-9.6%) | 0.395 (-27.5%) | 0.821 (+50.7%) |
| 4 | 0.640 | 0.616 (-3.7%) | 0.170 (-73.4%) | 1.34 (+109.0%) |
| 8 | 0.731 | 0.697 (-4.6%) | 0.189 (-74.2%) | – |

### TPOT (ms)

| Streams | vLLM 0.34.0 MXFP4 + native MTP k=1 (Marlin MoE, 2× NVIDIA GB10) | vLLM 0.34.0 MXFP4 plain (Marlin MoE, 2× NVIDIA GB10) | SGLang 0.0.0.dev1+g37bc771d2 MXFP4 (Marlin MoE, 2× NVIDIA GB10) | llama.cpp v1.1.0 IQ2_XS_M-v2.1 (1× NVIDIA GB10) |
|---|---|---|---|---|
| 1 | 25.1 | 34.2 (+36.4%) | 37.4 (+48.9%) | 31.7 (+26.5%) |
| 2 | 33.8 | 44.0 (+30.1%) | 45.1 (+33.5%) | 65.4 (+93.5%) |
| 4 | 48.6 | 61.2 (+26.1%) | 63.6 (+30.9%) | 74.1 (+52.5%) |
| 8 | 70.7 | 90.9 (+28.6%) | 93.3 (+32.0%) | – |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
