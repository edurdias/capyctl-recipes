# Mistral 5 Nano (95B-A7B) Q8Trunk-MXFP4 on llama.cpp PR #35025 (8 GiB Discrete GPU)

Zero-quality-loss `8 GiB` discrete GPU deployment of **Mistral 5 Nano** (`mistralai/NemoChonk-Nano-95B-A7B-Preview`, `95.2B` total / `7.2B` active) using the untouched `Q8Trunk-MXFP4` GGUF (`50 GiB`, WikiText-2 PPL `6.081`, GSM8K `245/250`, Tools `30/30`).

With `--cpu-moe --load-mode none`, `llama-server` keeps the entire `~3.4B` `Q8_0` text trunk, attention/GDP projections, and **`4 × 16k` `Q8_0` KV cache (`65,536` tokens)** on GPU in just **`6.15 GiB` VRAM** (`6,296 MiB`) while streaming the `28` routed MXFP4 expert layers from `64 GB` DDR5 host RAM (`46.3 GiB` RAM). Measured on an RTX 4090 Laptop GPU (VRAM-bounded `≤ 6.2 GiB`), it reaches **`17.98 tok/s` C1** and **`30.34 tok/s` C4 aggregate** with zero quantization loss.

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.5.0` (`custom` engine profile running `llama-server` directly) |
| Engine | `llama.cpp` PR `#35025` (commit `c6d7b7c1bd1352b054218084e1d097fd0950590a`, stacked on merged upstream `#35028` `80ca635e1`, CUDA `13.5`) |
| Local GGUF | `NemoChonk-Nano-Q8Trunk-MXFP4.gguf` (`50 GiB`, built locally via [`../nemochonk-nano-95b-a7b-llamacpp-mxfp4-gb10/convert/convert_nano_q8trunk_mxfp4.sh`](../nemochonk-nano-95b-a7b-llamacpp-mxfp4-gb10/convert/convert_nano_q8trunk_mxfp4.sh)) |
| Target hardware | `8 GiB` discrete NVIDIA GPU + `64 GB` system RAM (`6.15 GiB` / `6,296 MiB` VRAM + `46.3 GiB` RAM observed on RTX 4090 Laptop) |
| Offload split | `-ngl 999 --cpu-moe --load-mode none` (trunk + `4×16k` KV on GPU; all `28` MoE layers in host RAM) |
| Context & concurrency | `16,384` tokens/slot × `4` slots (`65,536` total KV, `--no-kv-unified`, `Q8_0` KV cache, `--flash-attn on`) |
| Measured | `2026-12-17` |

> [!TIP]
> **6 GiB VRAM single-stream (`1×32k`) or `1×16k`:** Dropping `-np 4` to `-np 1` (`context_length: 32768`) lowers VRAM to **`5.82 GiB`** (`5,958 MiB`) at **`17.48 tok/s` C1** ([bench/rtx4090-6gib-cmoe-none-1x32k.perf.json](bench/rtx4090-6gib-cmoe-none-1x32k.perf.json)); `1×16k` fits in **`4.88 GiB`** VRAM at **`19.20 tok/s`**. Avoid small `--moe-cache-mib 1500` on discrete cards (measured slower at `13.07 tok/s` due to PCIe miss copies).

## Quickstart

```bash
keystone engine add --custom ~/llama.cpp-nemochonk/build/bin/llama-server \
  --name llamacpp-nemochonk-8gib \
  --manifest custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-8gib/manifest.yaml --yes

keystone deploy model \
  --file custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-8gib/deployment.yaml --activate --wait
```

## Measured Performance (VRAM-Bounded ≤ 6.2 GiB on RTX 4090 Laptop + 64 GB DDR5)

| Profile | GPU VRAM | Host RAM | Fixed 3-prompt mean | C1 decode | C4 aggregate | Source |
|---|---:|---:|---:|---:|---:|---|
| **`4 × 16k` (`deployment.yaml`)** | **`6.15 GiB`** (`6,296 MiB`) | `46.3 GiB` | `18.32 tok/s` | **`17.98 tok/s`** | **`30.34 tok/s`** (`7.59`/stream) | [bench/rtx4090-8gib-cmoe-none-4x16k.perf.json](bench/rtx4090-8gib-cmoe-none-4x16k.perf.json) |
| `1 × 32k` (6 GiB fit) | `5.82 GiB` (`5,958 MiB`) | `46.3 GiB` | `17.09 tok/s` | `17.48 tok/s` | — | [bench/rtx4090-6gib-cmoe-none-1x32k.perf.json](bench/rtx4090-6gib-cmoe-none-1x32k.perf.json) |

Quality is governed by the identical zero-loss `Q8Trunk-MXFP4` weights qualified on `1× GB10`: WikiText-2 PPL **`6.081`**, GSM8K-250 **`245/250 (98.0%)`**, Tools-30 **`30/30 (100.0%)`**.
