# Qwen4-35B-A3B: measured recipes from 8 GiB to 100 GiB

Seven verified [Keystone](https://github.com/shardiolabs/keystone) `0.2.3` recipes covering every GPU memory tier from **8 GiB to 100 GiB**, plus three deep-dive comparisons ([Atomic Engine r5 vs. llama.cpp (+MTP)](../qwen4-35b-a3b-atomic-vs-llamacpp/) · [llama.cpp 8–16 GiB](../qwen4-35b-a3b-llamacpp/) · [SGLang NVFP4 + DFlash2](../qwen4-35b-a3b-sglang/)).

Because Qwen4-35B-A3B's per-layer embedding (PLE) table (`10.73 GiB` GGUF / `19.1 GiB` FP8) can live in host RAM (or file-backed offload), **every VRAM tier from 8 GiB upward sustains 8 concurrent streams**, while a single-stream 8 GiB profile keeps more MoE layers on GPU for interactive speed.

![Qwen4-35B-A3B measured recipes from 8 GiB to 100 GiB](../qwen4-35b-a3b-llamacpp/bench/summary/all-tiers-wide-dark.png)

*Charts: [all-tiers (dark)](../qwen4-35b-a3b-llamacpp/bench/summary/all-tiers-wide-dark.png) / [(light)](../qwen4-35b-a3b-llamacpp/bench/summary/all-tiers-wide.png) · [Atomic r5 vs. llama.cpp +MTP (dark)](../qwen4-35b-a3b-atomic-vs-llamacpp/bench/summary/summary-wide-dark.png) / [(light)](../qwen4-35b-a3b-atomic-vs-llamacpp/bench/summary/summary-wide.png) · [llama.cpp 8–16 GiB (dark)](../qwen4-35b-a3b-llamacpp/bench/summary/summary-wide-dark.png) / [(light)](../qwen4-35b-a3b-llamacpp/bench/summary/summary-wide.png) · [SGLang NVFP4 (dark)](../qwen4-35b-a3b-sglang/bench/summary/summary-wide-dark.png) / [(light)](../qwen4-35b-a3b-sglang/bench/summary/summary-wide.png).*

## All recipes at a glance

| VRAM tier | Recipe | Engine & quant | Slots / KV | C1 (tok/s) | **C8 aggregate (tok/s)** | GPU VRAM | GSM8K (250) | Tools (30) | Test hardware |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| **8 GiB (fast C1)** | [llamacpp/qwen4-35b-a3b-iq1s-8gib](../../llamacpp/qwen4-35b-a3b-iq1s-8gib/) | llama.cpp `UD-IQ1_S`, 16 CPU MoE | 1×32k / Q8 | **40.5–42.9** | — | **6.81 GiB** | 243/250 (97.2%)* | 29/30* | RTX 4090 Laptop (7.28 GiB cap) |
| **8 GiB (C8)** | [llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k](../../llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k/) | llama.cpp `UD-IQ1_S`, 26 CPU MoE | 8×16k / Q8 | 29.2–31.2 | **47.5** | **7.02 GiB** | 243/250 (97.2%)* | 29/30* | RTX 4090 Laptop (7.28 GiB cap) |
| **12 GiB** | [llamacpp/qwen4-35b-a3b-iq1s-12gib](../../llamacpp/qwen4-35b-a3b-iq1s-12gib/) | llama.cpp `UD-IQ1_S` | 8×16k / Q8 (or 1×32k F16) | 109–115 | **350** | **11.20 GiB** | **243/250** (244 F16) | 29/30 | RTX 4090 Laptop (11.28 GiB cap) |
| **16 GiB** | [llamacpp/qwen4-35b-a3b-iq2s-16gib](../../llamacpp/qwen4-35b-a3b-iq2s-16gib/) | llama.cpp `UD-IQ1_S` / `UD-IQ2_S` | 8×32k (`IQ1_S`) / 8×16k (`IQ2_S`), Q8 | 110 / 90–104 | **345** / 297 | **13.18** / 15.17 GiB | **243/250** / 239/250 | 29/30 | RTX 4090 Laptop 16 GB |
| **24 GiB** | [llamacpp/qwen4-35b-a3b-iq4xs-24gib](../../llamacpp/qwen4-35b-a3b-iq4xs-24gib/) | llama.cpp `UD-IQ4_XS` | 8×16k (or 8×32k) / Q8 | 58.5–60.3 | **192** | ~21 GiB† (39.8 unified) | 242/250 (96.8%) | 29/30 | NVIDIA GB10 128 GB |
| **48 GiB** | [sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib](../../sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib/) | SGLang NVFP4 + DFlash2 + PLE offload | 8×64k / BF16 | 60.2 | **162** | **41.5 GiB** (54.1 unified) | **245/250 (98.0%)** | 29/30 | NVIDIA GB10 128 GB |
| **Full (100 GiB)** | [sglang/qwen4-35b-a3b-nvfp4-dflash2](../../sglang/qwen4-35b-a3b-nvfp4-dflash2/) | SGLang NVFP4 + DFlash2 (resident PLE) | 8×131k / BF16 | **74.9** | **205** | 79.6 GiB (83.8 unified) | 244/250 (97.6%) | 29/30 | NVIDIA GB10 128 GB |

\* 8 GiB recipes serve the same `UD-IQ1_S` checkpoint (`400b9113`) and `q8_0` KV setting evaluated in the 12 GiB C8 run (only MoE layer CPU/GPU placement differs).  
† 24 GiB discrete GPU VRAM estimated from the `19.11 GiB` non-PLE shard (`~18.5 GiB` active after skipped unused `blk.40` MTP tensors) plus `~2.1 GiB` `8×16k` Q8 KV/state/compute overhead; measured on unified-memory GB10 (`39.8 GiB` total unified memory).  
Every tested tier scored **29/30** on the pinned tool-call suite, missing the same single `schedule_meeting` case (0 HTTP errors across all runs).

## Which recipe to pick

- **8 GiB GPU:** Pick [qwen4-35b-a3b-iq1s-8gib](../../llamacpp/qwen4-35b-a3b-iq1s-8gib/) for single-user interactive speed (`40.5–42.9 tok/s` flat to 30k context, `6.81 GiB` VRAM), or [qwen4-35b-a3b-iq1s-8gib-8x16k](../../llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k/) when you need 8 concurrent slots (`47.5 tok/s` aggregate, `7.02 GiB`).
- **12 GiB GPU:** Pick [qwen4-35b-a3b-iq1s-12gib](../../llamacpp/qwen4-35b-a3b-iq1s-12gib/) — `deployment-mtp2.yaml` for fastest single-stream (`141.6` diverse C1 / `157.9–171.0` coding, `10.12 GiB`), `deployment.yaml` for 1×32k F16 KV (`111–115 tok/s`, `9.70 GiB`), or `deployment-8x16k.yaml` for C8 (`350 tok/s`, `11.20 GiB`).
- **16 GiB GPU:** Pick [qwen4-35b-a3b-iq2s-16gib](../../llamacpp/qwen4-35b-a3b-iq2s-16gib/) — for C8 serving, `deployment-iq1s-8x32k.yaml` (`UD-IQ1_S` + Q8 KV, no MTP) gives max C8 (`345 tok/s`, `13.18 GiB`, GSM8K `243/250`), while `deployment-iq1s-8x32k-mtp2.yaml` (`+MTP n=2`) gives much faster C1/C2 (`162–183` C1 / `198` C2 / `275` C8, `14.70 GiB`, GSM8K `246/250`).
- **24 GiB GPU:** Pick [qwen4-35b-a3b-iq4xs-24gib](../../llamacpp/qwen4-35b-a3b-iq4xs-24gib/) — `deployment-mtp2.yaml` (`+MTP n=2`, `22.07 GiB` GPU, `91.4` C1 / `210.9` C8 on GB10) improves every concurrency level over baseline `deployment.yaml` (`58.5` C1 / `192` C8, GSM8K `242/250`).
- **48 GiB GPU:** Pick [qwen4-35b-a3b-nvfp4-dflash2-48gib](../../sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib/) (`41.5 GiB` GPU alloc, GSM8K `245/250`). On discrete 48 GiB cards with separate host RAM, switch `--ple-offload-backend file` to `pinned` to avoid SSD page faults on long prefills.
- **96–128+ GiB GPU / unified memory:** Pick [qwen4-35b-a3b-nvfp4-dflash2](../../sglang/qwen4-35b-a3b-nvfp4-dflash2/) for full resident PLE + DFlash2 (`+122%` C1 and `+15%` C8 over drafts-off, flat `62.0 tok/s` at 64k context).

## Deep-dive comparisons

### Atomic Engine `v0.1.66-r5` vs. `llama.cpp` (+MTP) across 8–24 GiB

Full report, concurrency breakdown, GB10 MTP sweep, and pinned GSM8K (250) + tool-call (30) scores: [comparisons/qwen4-35b-a3b-atomic-vs-llamacpp/](../qwen4-35b-a3b-atomic-vs-llamacpp/).

![Qwen4-35B-A3B: Atomic Engine r5 vs. llama.cpp (+MTP)](../qwen4-35b-a3b-atomic-vs-llamacpp/bench/summary/summary-wide-dark.png)

### llama.cpp GGUF across 8, 12, and 16 GiB

Full report, failure logs, and per-run JSONs: [comparisons/qwen4-35b-a3b-llamacpp/](../qwen4-35b-a3b-llamacpp/).

![Qwen4-35B-A3B on 8, 12, and 16 GiB GPUs](../qwen4-35b-a3b-llamacpp/bench/summary/summary-wide-dark.png)

### SGLang NVFP4: DFlash2 vs. 48 GiB PLE offload vs. drafts-off baseline

Full report, baseline manifest, and per-run JSONs: [comparisons/qwen4-35b-a3b-sglang/](../qwen4-35b-a3b-sglang/).

![Qwen4-35B-A3B NVFP4 on SGLang](../qwen4-35b-a3b-sglang/bench/summary/summary-wide-dark.png)
