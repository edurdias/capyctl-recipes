# Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) vs Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) vs Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10)

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10).

| Series | Model | Measured | Meta |
|---|---|---|---|
| Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | `qwen4-35b-a3b-gb10-nodraft` | 2026-12-08 | keystone=0.2.3, engine=sglang-0.0.0.dev1+gb69214f35, gpu=NVIDIA GB10 128GB, quant=NVFP4, drafter=none, revision=b5e5f103d0413640b83981af5b9cb932fd0e6d53 |
| Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | `qwen4-35b-a3b-gb10` | 2026-12-08 | keystone=0.2.3, engine=sglang-0.0.0.dev1+gb69214f35, gpu=NVIDIA GB10 128GB, quant=NVFP4, drafter=RadixArk/Qwen4-35B-A3B-Dflash2@162f0a55c9d0649a91eaf7d4514df15f6c5c95c8, revision=b5e5f103d0413640b83981af5b9cb932fd0e6d53 |
| Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) | `qwen4-35b-a3b-48gib` | 2026-12-08 | keystone=0.2.3, engine=sglang-0.0.0.dev1+gb69214f35, gpu=NVIDIA GB10 128GB (PLE file offload, 48 GiB target), quant=NVFP4, drafter=RadixArk/Qwen4-35B-A3B-Dflash2@162f0a55c9d0649a91eaf7d4514df15f6c5c95c8, revision=b5e5f103d0413640b83981af5b9cb932fd0e6d53 |

## Context sweep

### Generation (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 0.5k | 34.1 | 63.8 (+87.2%) | 44.8 (+31.4%) |
| 2k | 33.2 | 61.6 (+85.6%) | 46.4 (+39.8%) |
| 8k | 33.0 | 59.0 (+78.4%) | 44.2 (+33.8%) |
| 16k | 32.7 | 56.7 (+73.6%) | 45.6 (+39.4%) |
| 32k | 33.0 | 59.5 (+80.4%) | 45.5 (+37.8%) |
| 64k | 32.8 | 62.0 (+89.0%) | – |

### Prompt processing (tok/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 0.5k | 3,224 | 2,844 (-11.8%) | 1,293 (-59.9%) |
| 2k | 4,632 | 4,382 (-5.4%) | 2,394 (-48.3%) |
| 8k | 4,678 | 4,045 (-13.5%) | 2,654 (-43.3%) |
| 16k | 4,873 | 4,819 (-1.1%) | 715 (-85.3%) |
| 32k | 4,827 | 4,807 (-0.4%) | 204 (-95.8%) |
| 64k | 4,655 | 4,166 (-10.5%) | – |

### Time to first token (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 0.5k | 0.156 | 0.180 (+15.3%) | 0.433 (+177.4%) |
| 2k | 0.439 | 0.464 (+5.9%) | 0.849 (+93.5%) |
| 8k | 1.73 | 2.07 (+20.1%) | 3.04 (+76.2%) |
| 16k | 3.31 | 3.34 (+1.1%) | 28.4 (+759.6%) |
| 32k | 6.69 | 6.72 (+0.4%) | 169 (+2424.5%) |
| 64k | 13.9 | 15.7 (+13.4%) | – |

### Time per output token (ms, lower is better)

| Context | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 0.5k | 29.3 | 15.8 (-46.2%) | 22.3 (-23.9%) |
| 2k | 30.1 | 16.2 (-46.1%) | 21.6 (-28.3%) |
| 8k | 30.3 | 17.1 (-43.4%) | 22.9 (-24.3%) |
| 16k | 30.6 | 17.7 (-42.0%) | 22.0 (-28.1%) |
| 32k | 30.3 | 16.8 (-44.6%) | 22.0 (-27.4%) |
| 64k | 30.5 | 16.3 (-46.5%) | – |

### Total time (s, lower is better)

| Context | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 0.5k | 3.88 | 2.19 (-43.7%) | 3.27 (-15.8%) |
| 2k | 4.27 | 2.53 (-40.8%) | 3.59 (-15.7%) |
| 8k | 5.57 | 4.25 (-23.7%) | 5.95 (+6.9%) |
| 16k | 7.19 | 5.60 (-22.2%) | 31.2 (+334.1%) |
| 32k | 10.5 | 8.86 (-16.0%) | 172 (+1529.3%) |
| 64k | 17.7 | 17.8 (+0.3%) | – |

### Peak memory (GiB, lower is better)

| Context | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 0.5k | 63.4 | 82.8 (+30.6%) | 53.6 (-15.5%) |
| 2k | 63.4 | 82.7 (+30.5%) | 53.6 (-15.4%) |
| 8k | 63.6 | 84.1 (+32.3%) | 54.5 (-14.3%) |
| 16k | 63.1 | 84.0 (+33.0%) | 54.2 (-14.1%) |
| 32k | 63.1 | 83.8 (+32.8%) | 54.3 (-13.9%) |
| 64k | 63.6 | 84.0 (+32.1%) | – |

### Output bytes per second (B/s, higher is better)

| Context | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 0.5k | 165 | 312 (+89.3%) | 218 (+32.2%) |
| 2k | 161 | 300 (+86.0%) | 230 (+42.3%) |
| 8k | 164 | 288 (+74.9%) | 215 (+30.5%) |
| 16k | 167 | 285 (+71.3%) | 221 (+32.8%) |
| 32k | 166 | 306 (+84.4%) | 227 (+37.1%) |
| 64k | 160 | 283 (+76.5%) | – |

## Concurrency

### Aggregate (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 1 | 33.8 | 74.9 (+121.7%) | 60.2 (+78.3%) |
| 2 | 67.2 | 92.1 (+37.1%) | 79.5 (+18.3%) |
| 4 | 115 | 135 (+18.1%) | 102 (-11.4%) |
| 8 | 178 | 205 (+15.2%) | 162 (-9.2%) |

### Per stream (tok/s)

| Streams | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 1 | 33.9 | 76.1 (+124.5%) | 62.1 (+83.2%) |
| 2 | 33.9 | 52.3 (+54.2%) | 40.5 (+19.6%) |
| 4 | 28.9 | 39.1 (+35.2%) | 28.2 (-2.5%) |
| 8 | 22.4 | 28.0 (+24.7%) | 21.5 (-4.1%) |

### TTFT p50 (s)

| Streams | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 1 | 0.099 | 0.128 (+29.5%) | 0.219 (+120.9%) |
| 2 | 0.167 | 0.155 (-7.4%) | 0.169 (+1.0%) |
| 4 | 0.166 | 0.437 (+163.7%) | 0.159 (-3.9%) |
| 8 | 0.195 | 0.183 (-6.3%) | 0.197 (+0.8%) |

### TTFT p95 (s)

| Streams | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 1 | 0.107 | 0.130 (+20.7%) | 0.276 (+157.3%) |
| 2 | 0.181 | 0.239 (+32.1%) | 0.183 (+1.0%) |
| 4 | 0.169 | 0.732 (+334.1%) | 0.168 (-0.5%) |
| 8 | 0.199 | 0.201 (+0.7%) | 0.217 (+8.8%) |

### TPOT (ms)

| Streams | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 1 | 29.5 | 13.1 (-55.5%) | 16.1 (-45.4%) |
| 2 | 29.5 | 19.2 (-34.8%) | 24.7 (-16.4%) |
| 4 | 34.6 | 25.6 (-26.0%) | 35.5 (+2.6%) |
| 8 | 44.6 | 35.7 (-19.8%) | 46.5 (+4.3%) |

### Peak memory (GiB)

| Streams | Qwen4-35B-A3B NVFP4 baseline, no drafts (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 (Keystone 0.2.3, SGLang b69214f35, GB10) | Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload (Keystone 0.2.3, SGLang b69214f35, 48 GiB target on GB10) |
|---|---|---|---|
| 1 | 63.0 | 83.8 (+33.0%) | 54.0 (-14.3%) |
| 2 | 63.0 | 83.8 (+32.9%) | 54.1 (-14.2%) |
| 4 | 63.1 | 83.8 (+32.8%) | 54.0 (-14.4%) |
| 8 | 63.0 | 83.8 (+33.0%) | 54.1 (-14.1%) |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
