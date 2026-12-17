# Qwen3.5-9B UD-Q4_K_XL on llama.cpp: 8 GiB and 12–16 GiB tiers (full GPU)

[Benchmark report](bench/report.html) · [Tables](bench/summary.md) · [CSV](bench/data.csv) · [8 GiB 4×16k recipe](../../llamacpp/qwen3.5-9b-q4kxl-8gib/) · [12 GiB 8×16k / 8×32k recipe](../../llamacpp/qwen3.5-9b-q4kxl-12gib/)

All three configurations serve [`unsloth/Qwen3.5-9B-GGUF`](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF) (`3885219b`, `Qwen3.5-9B-UD-Q4_K_XL.gguf`, 5.56 GiB) with `kv_cache_dtype: q8_0` **100% on the GPU (zero CPU offload)** through published **Keystone 0.2.3** and **llama.cpp `8b8662c`** on an RTX 4090 Laptop 16 GB (with external CUDA pins enforcing hard `7.28 GiB` and `11.28 GiB` free-VRAM ceilings).

- **8 GiB (`4×16k`, 6.90 GiB peak):** Sustains **81.7–76.6 tok/s** across `0.5k–15k` context and scales to **236 tok/s** aggregate at 4 concurrent streams (**61.3 tok/s/stream**). Each slot reserves DeltaNet recurrent state, so `4×16k` (or `2×32k` at 6.79 GiB / `1×32k` at 6.09 GiB) is the maximum full-GPU concurrency under 8 GiB.
- **12–16 GiB (`8×16k` at 8.41 GiB; `8×32k` at 11.05 GiB):** Both sustain **378–379 tok/s** aggregate at 8 concurrent streams (**49 tok/s/stream**). `8×16k` leaves 2.86 GiB headroom on a 12 GB card; `8×32k` fits under 11.28 GiB (and leaves >4 GiB free on a 16 GB card) while decoding **72.5 tok/s** at 30k context.
- **Quality gate (C8, Q8 KV, `max_tokens: 4096`):** **Tools 30/30**, **HumanEval 152/164 (92.7%, 5 truncated = 3.05%)** — clearing our [Qwen3.5-9B AWQ incumbent](../qwen3.5-9b-builds-gb10/)'s 95% Wilson accuracy lower bound (89.14%) and truncation upper bound (5.24%); **GSM8K 148/250** at the 4,096-token cap (`148/150 = 98.7%` on finished answers; 100 truncated under default thinking, vs. 80/250 truncated on AWQ at a 32,768-token cap).

## Summary

| Target | Slots (Q8 KV, full GPU) | Decode 0.5k / 8k / max (tok/s) | C1 / C2 / C4 / **C8** aggregate (tok/s) | Peak `llama-server` GiB |
|---|---|---:|---:|---:|
| **8 GiB** ([recipe](../../llamacpp/qwen3.5-9b-q4kxl-8gib/)) | 4×16k | 81.7 / 78.7 / 76.6 (15k) | 80.9 / 72.8 / **236** / — | **6.90** |
| **12 GiB** ([default](../../llamacpp/qwen3.5-9b-q4kxl-12gib/)) | 8×16k | 81.1 / 79.2 / 77.3 (15k) | 80.9 / 141 / 240 / **379** | **8.41** |
| **12–16 GiB** ([8×32k](../../llamacpp/qwen3.5-9b-q4kxl-12gib/deployment-8x32k.yaml)) | 8×32k | 81.4 / 78.8 / 72.5 (30k) | 80.6 / 140 / 131 / **378** | **11.05** |

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)
