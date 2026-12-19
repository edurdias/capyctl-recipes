# Qwen3.8-27B NVFP4 on GB10: SGLang DFlash2 (SM121) vs SoloSpec Two-Pass vs Matched AR (Think ON)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Matched AR.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Matched AR | `qwen38-27b-solospec-ar-exp` | 2026-12-18 | gpu=GB10, arm=phase3-ar, thinking=on |
| SGLang DFlash2 (baseline) | `qwen38-27b-sglang-baseline` | 2026-12-18 | gpu=GB10, arm=phase2-sglang-baseline, thinking=on |
| SGLang DFlash2 (SM121) | `qwen38-27b-sglang-sm121` | 2026-12-18 | gpu=GB10, arm=phase2-sglang-sm121, thinking=on |
| SoloSpec two-pass | `qwen38-27b-solospec-sglang-exp` | 2026-12-18 | gpu=GB10, arm=phase3-solospec, thinking=on |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 0.5k | 12.4 | 36.5 (+194.3%) | 36.4 (+193.8%) | 32.6 (+163.0%) |
| 1k | 12.4 | 34.1 (+175.5%) | 34.0 (+174.8%) | 35.1 (+183.5%) |
| 4k | 12.2 | 30.6 (+150.0%) | 30.5 (+149.4%) | 31.5 (+157.1%) |
| 16k | 11.7 | 33.6 (+187.0%) | 33.5 (+186.3%) | 29.7 (+153.5%) |
| 32k | 11.1 | 32.1 (+189.9%) | 32.0 (+189.0%) | 28.9 (+161.4%) |

### Prompt processing (tok/s, higher is better)

| Context | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 0.5k | 1,342 | 2,029 (+51.3%) | 1,987 (+48.1%) | 840 (-37.4%) |
| 1k | 1,337 | 1,835 (+37.3%) | 1,841 (+37.8%) | 1,001 (-25.1%) |
| 4k | 1,259 | 2,105 (+67.2%) | 2,112 (+67.8%) | 1,146 (-9.0%) |
| 16k | 1,152 | 1,930 (+67.5%) | 1,935 (+67.9%) | 1,123 (-2.5%) |
| 32k | 1,096 | 1,742 (+58.9%) | 1,745 (+59.2%) | 1,084 (-1.1%) |

### Time to first token (s, lower is better)

| Context | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 0.5k | 0.431 | 0.293 (-32.0%) | 0.298 (-30.9%) | 0.688 (+59.7%) |
| 1k | 0.767 | 0.560 (-27.1%) | 0.557 (-27.4%) | 1.02 (+33.5%) |
| 4k | 3.10 | 1.85 (-40.2%) | 1.85 (-40.4%) | 3.40 (+9.8%) |
| 16k | 13.8 | 8.22 (-40.3%) | 8.20 (-40.4%) | 14.1 (+2.6%) |
| 32k | 28.8 | 18.1 (-37.1%) | 18.1 (-37.2%) | 29.1 (+1.1%) |

### Time per output token (ms, lower is better)

| Context | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 0.5k | 80.7 | 27.4 (-66.0%) | 27.5 (-66.0%) | 30.7 (-61.9%) |
| 1k | 80.8 | 29.3 (-63.7%) | 29.4 (-63.6%) | 28.6 (-64.6%) |
| 4k | 81.7 | 32.7 (-60.0%) | 32.8 (-59.9%) | 32.2 (-60.5%) |
| 16k | 85.4 | 29.8 (-65.1%) | 29.9 (-65.0%) | 33.7 (-60.6%) |
| 32k | 90.4 | 31.3 (-65.3%) | 31.4 (-65.2%) | 34.7 (-61.6%) |

### Total time (s, lower is better)

| Context | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 0.5k | 21.0 | 7.28 (-65.3%) | 7.30 (-65.2%) | 8.18 (-61.0%) |
| 1k | 21.4 | 8.04 (-62.4%) | 8.06 (-62.3%) | 8.02 (-62.5%) |
| 4k | 23.9 | 10.2 (-57.4%) | 10.2 (-57.4%) | 11.3 (-52.6%) |
| 16k | 35.5 | 15.8 (-55.5%) | 15.8 (-55.5%) | 22.4 (-36.9%) |
| 32k | 51.8 | 26.1 (-49.6%) | 26.1 (-49.6%) | 37.6 (-27.4%) |

### Peak memory (GiB, lower is better)

| Context | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 0.5k | 81.3 | 65.7 (-19.2%) | 67.9 (-16.5%) | 87.1 (+7.1%) |
| 1k | 81.3 | 65.6 (-19.3%) | 67.8 (-16.6%) | 87.1 (+7.2%) |
| 4k | 81.3 | 65.5 (-19.4%) | 67.8 (-16.6%) | 87.1 (+7.2%) |
| 16k | 81.3 | 65.5 (-19.4%) | 67.8 (-16.6%) | 87.2 (+7.2%) |
| 32k | 81.3 | 65.5 (-19.4%) | 67.8 (-16.6%) | 87.2 (+7.3%) |

### Output bytes per second (B/s, higher is better)

| Context | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 0.5k | 58.0 | 161 (+176.7%) | 160 (+176.3%) | 149 (+157.0%) |
| 1k | 58.4 | 152 (+160.2%) | 152 (+159.5%) | 166 (+183.7%) |
| 4k | 55.6 | 142 (+155.6%) | 142 (+155.0%) | 156 (+180.3%) |
| 16k | 54.2 | 161 (+197.2%) | 161 (+196.5%) | 144 (+165.7%) |
| 32k | 51.6 | 149 (+189.1%) | 149 (+188.2%) | 134 (+160.3%) |

## Concurrency

### Aggregate (tok/s)

| Streams | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 1 | 12.4 | 34.5 (+178.7%) | 34.4 (+177.9%) | 29.9 (+141.3%) |
| 4 | – | 79.4 | 82.5 | 26.8 |
| 8 | – | 155 | 146 | – |

### Per stream (tok/s)

| Streams | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 1 | 12.4 | 34.8 (+180.3%) | 34.7 (+179.6%) | 29.9 (+140.4%) |
| 4 | – | 23.6 | 22.3 | 26.1 |
| 8 | – | 22.7 | 22.1 | – |

### TTFT p50 (s)

| Streams | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 1 | 0.151 | 0.172 (+13.5%) | 0.177 (+17.1%) | 0.415 (+173.9%) |
| 4 | – | 0.289 | 0.288 | 27.2 |
| 8 | – | 0.439 | 0.428 | – |

### TTFT p95 (s)

| Streams | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 1 | 0.153 | 0.214 (+39.8%) | 0.217 (+41.4%) | 0.422 (+175.7%) |
| 4 | – | 0.299 | 0.299 | 56.4 |
| 8 | – | 0.440 | 0.439 | – |

### TPOT (ms)

| Streams | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 1 | 80.5 | 29.4 (-63.4%) | 29.5 (-63.3%) | 33.7 (-58.1%) |
| 4 | – | 42.6 | 44.8 | 38.4 |
| 8 | – | 44.0 | 45.2 | – |

### Peak memory (GiB)

| Streams | Matched AR | SGLang DFlash2 (baseline) | SGLang DFlash2 (SM121) | SoloSpec two-pass |
|---|---|---|---|---|
| 1 | 81.3 | 65.5 (-19.4%) | 67.8 (-16.6%) | 87.3 (+7.4%) |
| 4 | – | 65.5 | 67.8 | 87.3 |
| 8 | – | 65.5 | 67.8 | – |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
