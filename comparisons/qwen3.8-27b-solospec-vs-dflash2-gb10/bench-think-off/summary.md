# Qwen3.8-27B NVFP4 on GB10: SGLang DFlash2 (SM121) vs SoloSpec Two-Pass (Think OFF, T=1)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with SGLang DFlash2 (baseline).

| Series | Model | Measured | Meta |
|---|---|---|---|
| SGLang DFlash2 (baseline) | `qwen38-27b-sglang-baseline` | 2026-12-18 | gpu=GB10, arm=phase2-sglang-baseline, thinking=off |
| SGLang DFlash2 (SM121) | `qwen38-27b-sglang-sm121` | 2026-12-18 | gpu=GB10, arm=phase2-sglang-sm121, thinking=off |
| SoloSpec two-pass | `qwen38-27b-solospec-sglang-exp` | 2026-12-18 | gpu=GB10, arm=phase3-solospec, thinking=off |

## Context sweep

### Generation (tok/s, higher is better)

| Context | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 0.5k | 39.8 | 48.8 (+22.8%) | 38.3 (-3.6%) |
| 4k | 41.2 | 40.1 (-2.7%) | 31.3 (-24.0%) |
| 16k | 36.9 | 40.5 (+9.8%) | 28.3 (-23.3%) |
| 32k | 36.6 | 36.7 (+0.1%) | 40.9 (+11.6%) |

### Prompt processing (tok/s, higher is better)

| Context | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 0.5k | 1,617 | 1,624 (+0.5%) | 798 (-50.7%) |
| 4k | 2,080 | 2,126 (+2.2%) | 1,140 (-45.2%) |
| 16k | 1,931 | 1,924 (-0.3%) | 1,120 (-42.0%) |
| 32k | 1,740 | 1,743 (+0.2%) | 1,083 (-37.8%) |

### Time to first token (s, lower is better)

| Context | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 0.5k | 0.333 | 0.331 (-0.5%) | 0.674 (+102.6%) |
| 4k | 1.86 | 1.82 (-2.1%) | 3.39 (+82.4%) |
| 16k | 8.19 | 8.22 (+0.3%) | 14.1 (+72.4%) |
| 32k | 18.2 | 18.2 (-0.2%) | 29.3 (+60.7%) |

### Time per output token (ms, lower is better)

| Context | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 0.5k | 25.1 | 20.6 (-18.1%) | 26.1 (+3.7%) |
| 4k | 24.3 | 25.0 (+2.9%) | 32.1 (+32.4%) |
| 16k | 27.3 | 24.7 (-9.3%) | 35.9 (+31.5%) |
| 32k | 27.9 | 27.5 (-1.2%) | 28.4 (+1.9%) |

### Total time (s, lower is better)

| Context | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 0.5k | 6.75 | 5.58 (-17.3%) | 7.26 (+7.6%) |
| 4k | 8.05 | 8.19 (+1.8%) | 11.4 (+41.1%) |
| 16k | 15.1 | 14.5 (-4.1%) | 23.2 (+53.2%) |
| 32k | 25.3 | 25.2 (-0.5%) | 36.4 (+43.7%) |

### Peak memory (GiB, lower is better)

| Context | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 0.5k | 65.8 | 68.0 (+3.2%) | 87.2 (+32.4%) |
| 4k | 65.8 | 67.9 (+3.2%) | 87.2 (+32.5%) |
| 16k | 65.8 | 67.9 (+3.3%) | 87.2 (+32.5%) |
| 32k | 65.8 | 68.0 (+3.3%) | 87.2 (+32.4%) |

### Output bytes per second (B/s, higher is better)

| Context | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 0.5k | 175 | 194 (+10.9%) | 150 (-14.2%) |
| 4k | 171 | 163 (-4.7%) | 130 (-24.1%) |
| 16k | 151 | 166 (+9.8%) | 121 (-20.0%) |
| 32k | 153 | 147 (-4.0%) | 161 (+5.0%) |

## Concurrency

### Aggregate (tok/s)

| Streams | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 1 | 40.3 | 40.1 (-0.5%) | 38.9 (-3.5%) |

### Per stream (tok/s)

| Streams | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 1 | 40.9 | 40.6 (-0.8%) | 39.7 (-3.0%) |

### TTFT p50 (s)

| Streams | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 1 | 0.213 | 0.171 (-19.7%) | 0.365 (+71.2%) |

### TTFT p95 (s)

| Streams | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 1 | 0.215 | 0.217 (+0.9%) | 0.596 (+176.9%) |

### TPOT (ms)

| Streams | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 1 | 24.5 | 24.7 (+1.1%) | 25.2 (+3.2%) |

### Peak memory (GiB)

| Streams | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|
| 1 | 65.7 | 68.0 (+3.5%) | 87.2 (+32.7%) |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
