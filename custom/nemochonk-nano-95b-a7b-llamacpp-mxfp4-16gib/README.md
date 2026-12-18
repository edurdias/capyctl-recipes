# Mistral 5 Nano (95B-A7B) Q8Trunk-MXFP4 on llama.cpp PR #35025 (16 GiB Discrete GPU)

Zero-quality-loss `16 GiB` discrete GPU deployment of **Mistral 5 Nano** (`mistralai/NemoChonk-Nano-95B-A7B-Preview`, `95.2B` total / `7.2B` active) using the exact same `Q8Trunk-MXFP4` GGUF (`50 GiB`, WikiText-2 PPL `6.081`, GSM8K `245/250`, Tools `30/30`) served on `1× GB10`.

Because **`94.7%` of Nano's weights (`90.19B / 95.2B` params = `44.6 GiB`) live in the 28 routed MXFP4 MoE layers**, keeping the `~3.4B` `Q8_0` text trunk, `4 × 32k` `Q8_0` KV cache (`131,072` tokens), and the top `5` full MXFP4 MoE layers resident on GPU while offloading the remaining `23` routed-expert layers to host RAM (`--n-cpu-moe 33 --load-mode none`) fits in **`12.95 GiB` VRAM** (`13,262 MiB`) + `40.0 GiB` host RAM, delivering **`20.13 tok/s` C1 / `33.93 tok/s` C4 aggregate** and passing **`6/6` serving contract checks** (including `27,835`-token needle retrieval and `14.74×` prefix-cache speedup) on a single `16 GiB` RTX 4090 Laptop GPU.

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.5.0` (`custom` engine profile running `llama-server` directly) |
| Engine | `llama.cpp` PR `#35025` (commit `c6d7b7c1bd1352b054218084e1d097fd0950590a`, stacked on merged upstream `#35028` `80ca635e1`, CUDA `13.5`, `sm_89`) |
| Local GGUF | `NemoChonk-Nano-Q8Trunk-MXFP4.gguf` (`50 GiB`, built locally via [`../nemochonk-nano-95b-a7b-llamacpp-mxfp4-gb10/convert/convert_nano_q8trunk_mxfp4.sh`](../nemochonk-nano-95b-a7b-llamacpp-mxfp4-gb10/convert/convert_nano_q8trunk_mxfp4.sh)) |
| Hardware measured | 1× NVIDIA RTX 4090 Laptop `16 GB` (`12.95 GiB` / `13,262 MiB` VRAM + `40.0 GiB` DDR5 host RAM; requires `48–64 GB` system RAM) |
| Offload split | `-ngl 999 --n-cpu-moe 33 --load-mode none` (trunk + `4×32k` KV + `5` MoE blocks on GPU; `23` MoE blocks in host RAM) |
| Context & concurrency | `32,768` tokens/slot × `4` slots (`131,072` total KV, `--no-kv-unified`, `Q8_0` KV cache, `--flash-attn on`) |
| Measured | `2026-12-17` |

> [!NOTE]
> **Why `--n-cpu-moe 33 --load-mode none` instead of `--moe-cache-mib`?** On PCIe discrete GPUs, small GPU expert LRU caches (`--moe-cache-mib 8500`) incurred miss-copy overhead over PCIe and ran slower (`14.3–17.3 tok/s`) than pin-splitting whole layers with `--n-cpu-moe 33 --load-mode none` (`20.13 tok/s` C1 / `33.93 tok/s` C4). Note that Nano has `40` total layers (`12` dense/GDP + `28` MoE), and `--n-cpu-moe` counts block indices `0..N-1`; `--n-cpu-moe 33` keeps the final `5` MoE blocks on GPU within `12.95 GiB` VRAM.

## Quickstart

```bash
keystone engine add --custom ~/llama.cpp-nemochonk/build/bin/llama-server \
  --name llamacpp-nemochonk-16gib \
  --manifest custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-16gib/manifest.yaml --yes

keystone deploy model \
  --file custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-16gib/deployment.yaml --activate --wait
```

## Measured Performance & Serving Contract (RTX 4090 Laptop 16 GB)

From [bench/rtx4090-16gib-ncmoe33-4x32k.perf.json](bench/rtx4090-16gib-ncmoe33-4x32k.perf.json) and [bench/contract/deployment.json](bench/contract/deployment.json):

| Metric | Measured |
|---|---|
| GPU VRAM (`nvidia-smi`) | **`12.95 GiB`** (`13,262 MiB`) |
| Host RAM | `40.0 GiB` |
| Fixed 3-prompt decode (`256` tok, `reasoning_effort: low`, `temp: 0`) | `21.09 / 20.05 / 20.08 tok/s` (mean **`20.41 tok/s`**) |
| Concurrency `C1` (`256` tok) | **`20.13 tok/s`** (`12.72 s`) |
| Concurrency `C4` (`4 × 256 = 1,024` tok) | **`33.93 tok/s`** aggregate (`8.48 tok/s/stream`, `30.18 s`) |
| Serving contract (`6/6` checks) | **PASS** — Thinking ON (`391`, `2.17 s`), LOW (`399`, `1.86 s`), Tool call (`get_weather`, `4.57 s`), JSON Schema (`6.07 s`), Prefix cache (**`99.11%`** hit, **`14.74×`** TTFT speedup: `10.41 s → 0.706 s`), **`27,835`-tok needle PASS** (`ORBIT-9481-COBALT`, `106.5 s` TTFT) |
| Quality (identical `Q8Trunk-MXFP4` weights) | WikiText-2 PPL **`6.081`**, GSM8K-250 **`245/250 (98.0%)`**, Tools-30 **`30/30 (100.0%)`** (qualified on `1× GB10`) |
