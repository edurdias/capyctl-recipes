# Nemotron 3.5 Lightning 30B-A3B Q4_0 on llama.cpp: 8, 12, and 16 GiB VRAM tiers

[Benchmark report](bench/report.html) · [Tables](bench/summary.md) · [CSV](bench/data.csv) · [16 GiB 1×32k](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-16gib/) · [16 GiB 8×16k](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-16gib-8x16k/) · [12 GiB 1×32k](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-12gib/) · [12 GiB 8×16k](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-12gib-8x16k/) · [8 GiB 1×32k](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-8gib/) · [8 GiB 8×16k](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-8gib-8x16k/)

All six recipes serve [`ggml-org/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF`](https://huggingface.co/ggml-org/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF) (`75d8aba6`, `NVIDIA-Nemotron-3.5-Lightning-30B-A3B-Q4_0.gguf`, 17.60 GiB: hybrid Mamba-2 + 23 MoE blocks × 685.1 MiB + 2.20 GiB non-MoE) through published **Keystone 0.2.3** and **llama.cpp `8b8662c`** on an RTX 4090 Laptop 16 GB (with external CUDA pins enforcing hard `11.28 GiB` and `7.28 GiB` ceilings for 12 GiB and 8 GiB).

- **Full quality gates pass cleanly (C8, Q8 KV, default thinking, `max_tokens: 12288`):** **Tools 30/30**, **HumanEval 158/164 (96.3%, 2 truncated — exact match to the NVIDIA NVFP4 baseline)**, **GSM8K 233/250 (93.2%, 6 truncated at 12k cap vs. baseline's 32k cap)**, 0 errors.
- **Hybrid Mamba-2 keeps decode virtually flat through 30k context and adds minimal VRAM for 8 slots:** `8×16k` requires offloading only **one additional MoE layer** compared to `1×32k` at every tier (`16 GiB`: 6 vs. 5 MoE layers offloaded; `12 GiB`: 12 vs. 11; `8 GiB`: 18 vs. 17).
- **Even on 8 GiB, `Q4_0` stays fast:** **39.8 tok/s** flat from 0.5k to 30k (`6.79 GiB` peak) and **59.4 tok/s** aggregate at C8 (`6.72 GiB` peak).

## Summary across VRAM tiers

| Target | Slots / Offload (MoE layers on CPU) | Decode 0.5k / 8k / max (tok/s) | C1 / C2 / C4 / **C8** aggregate (tok/s) | Peak `llama-server` GiB |
|---|---|---:|---:|---:|
| **16 GiB** ([C1 recipe](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-16gib/)) | 1×32k / `--n-cpu-moe 11` (5/23) | **76.1 / 77.9 / 69.7** (30k) | **72.4** / — / — / — | **14.82** |
| **16 GiB** ([C8 recipe](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-16gib-8x16k/)) | 8×16k / `--n-cpu-moe 14` (6/23) | 72.0 / 68.8 / 67.3 (15k) | 68.7 / 81.3 / 99.6 / **130** | **14.75** |
| **12 GiB** ([C1 recipe](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-12gib/)) | 1×32k / `--n-cpu-moe 25` (11/23) | **52.4 / 53.5 / 49.8** (30k) | **49.3** / — / — / — | **10.80** |
| **12 GiB** ([C8 recipe](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-12gib-8x16k/)) | 8×16k / `--n-cpu-moe 28` (12/23) | 50.0 / 48.9 / 48.7 (15k) | 46.8 / 59.3 / 64.1 / **81.7** | **10.74** |
| **8 GiB** ([C1 recipe](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-8gib/)) | 1×32k / `--n-cpu-moe 39` (17/23) | **39.8 / 39.2 / 39.8** (30k) | **39.1** / — / — / — | **6.79** |
| **8 GiB** ([C8 recipe](../../llamacpp/nemotron-3.5-lightning-30b-a3b-q4-8gib-8x16k/)) | 8×16k / `--n-cpu-moe 41` (18/23) | 41.4 / 38.1 / 39.6 (15k) | 36.9 / 45.1 / 47.7 / **59.4** | **6.72** |

![Concurrency aggregate throughput across 8, 12, and 16 GiB](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed across 8, 12, and 16 GiB](bench/charts/context-decode_tps.png)
