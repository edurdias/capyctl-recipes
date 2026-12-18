# Mistral 5 Nano (95B-A7B) Engine, Quantization & VRAM Tier Comparison

Structured evaluation of **Mistral 5 Nano** (`mistralai/NemoChonk-Nano-95B-A7B-Preview`, `95.2B` total / `7.2B` active hybrid Gated Delta Product + sparse top-k `2048` attention MoE, `1M` native context) across **`1× NVIDIA DGX Spark GB10 (128 GB)`** and **`1× NVIDIA RTX 4090 Laptop (16 GB)`** on `2026-12-17`, comparing **`llama.cpp` PR `#35025` (`c6d7b7c1b`)**, **`chonkengine` (`b47b7fe1`, 6 configurations)**, **`vLLM` PR `#75326`**, and four quantization/offload tiers from **`8 GiB` to `128 GiB`**.

> **Mistral 5 Flash (`422B-A24B`, `240.57 GiB`)** was screened and excluded from `1×` and `2× GB10`: `2× GB10` provides `243.4 GiB` combined usable unified memory, leaving `<3 GiB` for OS, CUDA context, and KV cache before any runtime overhead.

## Shipped Keystone `0.5.0` Recipes (8 GiB → 128 GiB Ladder)

| VRAM Tier | Shipped Recipe | Checkpoint & Split | GPU VRAM / Host RAM | C1 decode | Multi-stream agg | Quality |
|---|---|---|---:|---:|---:|---|
| **1× GB10 (`80+ GiB`)** | [custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-gb10](../../custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-gb10/) | `Q8Trunk-MXFP4 + MTP-1`, `8×32k` `Q8_0` KV, all-GPU | **`54.21 GiB`** (`62.0 GiB` peak) | **`46.8–40.7 tok/s`** (`0.5k–30k`, `44.3` 512-tok) | **`121.8 tok/s` C8** (`143.1` 256-tok) | **GSM8K `245/250` (`98.0%`), Tools `30/30`, PPL `6.081`, 6/6 contract** |
| **48 GiB Discrete** *(projected)* | [custom/nemochonk-nano-95b-a7b-llamacpp-iq3s-48gib](../../custom/nemochonk-nano-95b-a7b-llamacpp-iq3s-48gib/) | `Q8Trunk-IQ3S-imatrix + MTP-1`, `8×16k`, all-GPU | **`44.71 GiB`** (all VRAM) | **`42.4 tok/s`** (`256`-tok) | **`156.6 tok/s` C8** (`105.8` C4) | **GSM8K `240/250` (`96.0%`), Tools `30/30`, PPL `6.677`** (`-2%` margin) |
| **16 GiB Discrete** | [custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-16gib](../../custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-16gib/) | `Q8Trunk-MXFP4`, `--n-cpu-moe 33 --load-mode none`, `4×32k` | **`12.95 GiB`** + `40.0 GiB` RAM | **`20.13 tok/s`** | **`33.93 tok/s` C4** | **Zero loss (`PPL 6.081`, GSM8K `245/250`, Tools `30/30`), 6/6 contract (`28k` needle)** |
| **8 GiB Discrete** | [custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-8gib](../../custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-8gib/) | `Q8Trunk-MXFP4`, `--cpu-moe --load-mode none`, `4×16k` | **`6.15 GiB`** + `46.3 GiB` RAM | **`17.98 tok/s`** (`5.82 GiB` @ `1×32k`) | **`30.34 tok/s` C4** | **Zero loss (`PPL 6.081`, GSM8K `245/250`, Tools `30/30`)** |

## 1× GB10 Engine Head-to-Head (`256`-Token Low-Effort Probe, `temperature: 0`)

All configurations were measured directly on the same `1× NVIDIA DGX Spark GB10` host (`121.7 GiB` unified memory, CUDA `13.0`):

| Engine | Variant | Context / Slots | GPU Memory | C1 (tok/s) | C4 agg (tok/s) | C8 agg (tok/s) | Outcome |
|---|---|---|---:|---:|---:|---:|---|
| **`llama.cpp` PR `#35025`** | **`Q8Trunk-MXFP4 + MTP-1`** | **`8 × 32k` (`Q8_0` KV)** | **`54.2 GiB`** | **`43.2`** (`46.8` bench) | **`99.1`** | **`143.1`** (`121.8` 512-tok) | **Winner & shipped (1× GB10)** |
| `llama.cpp` PR `#35025` | `Q8Trunk-MXFP4 + MTP-2` | `8 × 32k` (`Q8_0` KV) | `54.2 GiB` | `44.6` | `95.5` | `142.9` | `+3.2%` C1, `-3.6%` C4 vs `MTP-1` |
| `llama.cpp` PR `#35025` | `Q8Trunk-MXFP4 + MTP-3` | `8 × 32k` (`Q8_0` KV) | `54.3 GiB` | `37.9` | `93.2` | `115.9` | Regresses (single-layer draft decay) |
| `llama.cpp` PR `#35025` | `Q8Trunk-MXFP4` (`MTP-0`) | `8 × 32k` (`Q8_0` KV) | `51.3 GiB` | `34.9` | `94.6` | `135.0` | `6/6` contract PASS (`99.11%` cache, `11.6×` TTFT) |
| **`llama.cpp` PR `#35025`** | **`Q8Trunk-IQ3S-imatrix + MTP-1`** | **`8 × 16k` (`Q8_0` KV)** | **`44.7 GiB`** | **`42.4`** | **`105.8`** | **`156.6`** | **Winner & shipped (48 GiB tier)** |
| `llama.cpp` PR `#35025` | `Q8Trunk-MXFP4 + MTP-1 + mmproj` | `1 × 64k` (vision ON) | `56.4 GiB` | `43.1` | — | — | `6/6` contract PASS @ `59.6k` needle (`65.2 s` TTFT) |
| `chonkengine` (`b47b7fe1`) | `exact-nomtp` (BF16 dense, no MTP) | `64k` (`2048` KV pages) | `58.5 GiB` | `26.5` | `76.3` | `115.1` | Slower than `llama.cpp` at all concurrencies |
| `chonkengine` (`b47b7fe1`) | `exact-mtp3` (`--spec mtp --mtp-drafts 3`) | `64k` | `60.4 GiB` | `29.3` | `43.0` | `54.6` | `6/6` contract PASS, but serial `B=1` MTP cuts C8 in half |
| `chonkengine` (`b47b7fe1`) | `exact-auto3` (`--spec auto`) | `64k` | `60.4 GiB` | `29.4` | `43.7` | `55.2` | Same serial MTP bottleneck |
| `chonkengine` (`b47b7fe1`) | `fp8gdp-mtp3` (FP8 GDP) | `64k` | `58.6 GiB` | `32.9` | `44.1` | `57.9` | Same serial MTP bottleneck |
| `chonkengine` (`b47b7fe1`) | `fp8both-mtp3` (FP8 GDP + FP8 head) | `64k` | `57.9 GiB` | `37.6` | `58.0` | `80.2` | Still slower than `llama.cpp` at C1/C4/C8 |
| `chonkengine` (`b47b7fe1`) | `fp8both-nomtp` (FP8 GDP + head, no MTP) | `64k` | `56.0 GiB` | `38.9` | `98.6` | `129.3` | Best `chonkengine` config; still trails `llama.cpp` MTP-1 |
| `vLLM` PR `#75326` | Official safetensors | — | — | — | — | — | **Blocked on GB10 (`SM121`):** FlashInfer sparse-MQA, CuTe-DSL MXFP4 MoE, and routed-expert kernels all hard-gate on `SM100`/`SM103` |

## Quantization Quality Screen (WikiText-2 PPL, `32 × 512` Chunks)

| Quantization | Size | Trunk | Routed Experts (`90.19B`) | WikiText-2 PPL | GSM8K-250 | Tools-30 | Verdict |
|---|---:|---|---|---:|---:|---:|---|
| Official `BF16Trunk-MXFP4` | `55 GiB` | `BF16` | Untouched `MXFP4` | `6.0872 ± 0.0826` | — | — | Reference baseline |
| **`Q8Trunk-MXFP4`** | **`50 GiB`** | **`Q8_0`** | **Untouched `MXFP4`** | **`6.0809 ± 0.0824`** | **`245/250 (98.0%)`** | **`30/30 (100%)`** | **Zero loss, `-5 GiB` — used for 128 / 16 / 8 GiB** |
| **`Q8Trunk-IQ3S-imatrix`** | **`42 GiB`** | **`Q8_0`** | `IQ3_S` (`40`-chunk imatrix) | **`6.6767 ± 0.0931`** | **`240/250 (96.0%)`** | **`30/30 (100%)`** | **Shipped for 48 GiB all-VRAM (`-2%` margin)** |
| `Q8Trunk-IQ2S-imatrix` | `32 GiB` | `Q8_0` | `IQ2_S` (`40`-chunk imatrix) | `14.2068 ± 0.2229` | — | — | **Rejected (perplexity collapse)** |

## Key Engineering Findings

1. **Why `llama.cpp` PR `#35025` beat `chonkengine` at every concurrency:** Source inspection and live sweeps revealed that `chonkengine` drafts MTP in a serial `B=1` CPU loop per active slot with `cudaStreamSynchronize`, causing `C8` aggregate throughput to collapse from `115.1 → 54.6 tok/s` whenever `--spec mtp` is enabled (and `CHONKENGINE_SPEC_SCHEDULE=8:1` still runs the serial 3-depth draft graphs). In addition, `chonkengine` currently passes `--api-key` in process `argv`, skips Prometheus gauge updates when the last active request is cancelled, and requires manual `--kv-pages` / `--gdp-checkpoints` caps to avoid pool over-allocation. `llama.cpp` PR `#35025` (`c6d7b7c1b`) beats every `chonkengine` configuration at C1, C4, and C8 while supporting `LLAMA_API_KEY` env auth, Keystone `idle` gauges, and 8–128 GiB portability.
2. **The `Q8Trunk-MXFP4` unlock (`94.7%` routed experts):** Because `90.19B` of Nano's `95.2B` parameters are MXFP4 routed experts (`44.6 GiB`, `3.34 MB` per expert), dropping the optional `3.2 GiB` vision encoder leaves only a `~3.4B` text trunk. Quantizing that trunk from BF16 to `Q8_0` saves `5 GiB` with **zero PPL degradation** (`6.081` vs `6.087`), and lets the entire trunk + `4×16k` KV live on an `8 GiB` GPU (`6.15 GiB` VRAM) or `4×32k` KV + `5` MoE layers on a `16 GiB` GPU (`12.95 GiB` VRAM) with zero weight quality loss.
3. **Why `MTP-1` beats `MTP-2` and `MTP-3` in `llama.cpp`:** Just like single-layer MTP on MiMo-V2.6-Flash, single-step `MTP-1` (`--spec-draft-n-max 1`) sustains `60.8–67.1%` acceptance (`80.3%` on structured GSM8K/Tools) with minimal verification overhead, lifting `1× GB10` C1 from `34.9 → 43.2–46.8 tok/s` (`+24–34%`) and C8 from `135.0 → 143.1 tok/s`. `MTP-2` edges C1 by `+3.2%` (`44.6`) at the cost of C4 (`95.5`), while `MTP-3` regresses across the board (`37.9` C1 / `115.9` C8).
4. **Discrete PCIe offload beats small GPU MoE caches:** On the `16 GiB` RTX 4090 Laptop, `--n-cpu-moe 33 --load-mode none` (`20.13` C1 / `33.93` C4) outperformed `--cpu-moe --moe-cache-mib 8500` (`14.3–17.3 tok/s`), and at `8 GiB` pure `--cpu-moe --load-mode none` (`17.98` C1 / `30.34` C4) outperformed `--moe-cache-mib 1500` (`13.07 tok/s`), because PCIe cache-miss copies stall decode more than direct DDR5 CPU MoE execution.
5. **1× GB10 peer positioning:** At `46.8–40.7 tok/s` C1, `121.8 tok/s` C8, `54.21 GiB` GPU memory (`~60 GiB` free), GSM8K `245/250`, and Tools `30/30` (official AA II `35.6` on unmodified MXFP4 experts), Mistral 5 Nano fills the sweet spot on `1× GB10` between `Qwen4-35B-A3B` (`74.9` C1 / `205` C8, AA II `24.7`) and `DeepSeek-V4.1-Flash-1214` (`18.0` C1 / `47.0` C4, `119.4 GiB` peak).
