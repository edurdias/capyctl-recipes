# GPT-OSS-20B MXFP4 on llama.cpp: 8, 12, and 16 GiB VRAM tiers (C1 vs. C8)

[Benchmark report](bench/report.html) · [Tables](bench/summary.md) · [CSV](bench/data.csv) · [16 GiB 8×16k](../../llamacpp/gpt-oss-20b-mxfp4-16gib/) · [12 GiB 1×32k](../../llamacpp/gpt-oss-20b-mxfp4-12gib/) · [12 GiB 8×16k](../../llamacpp/gpt-oss-20b-mxfp4-12gib-8x16k/) · [8 GiB 1×32k](../../llamacpp/gpt-oss-20b-mxfp4-8gib/) · [8 GiB 8×16k](../../llamacpp/gpt-oss-20b-mxfp4-8gib-8x16k/)

All five recipes serve the same pinned [`ggml-org/gpt-oss-20b-GGUF`](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF) (`41e8a94d`, `gpt-oss-20b-MXFP4.gguf`, 11.28 GiB: native MXFP4 experts + Q8_0 attention/head/embedding) with `kv_cache_dtype: q8_0` through published **Keystone 0.2.3** and **llama.cpp `8b8662c`** on an RTX 4090 Laptop 16 GB (with external CUDA pins enforcing hard `11.28 GiB` and `7.28 GiB` free-VRAM ceilings for the 12 GiB and 8 GiB targets).

- **16 GiB needs no compromise between C1 and C8:** All 24 layers and `8×16k` Q8 KV fit entirely on the GPU at **12.95 GiB** peak VRAM (2.56 GiB free), hitting **151 tok/s** at 0.5k context and **324 tok/s** aggregate at 8 streams (**41.0 tok/s/stream**).
- **12 GiB and 8 GiB benefit from separate C1 and C8 recipes:** On 12 GiB, moving from `1×32k` (`--n-cpu-moe 2`) to `8×16k` (`--n-cpu-moe 5`) trades single-stream speed (**86.9 → 63.6 tok/s** at 0.5k; **83.2 → 53.4 tok/s** on 512-tok prompts) to reach **89.1 tok/s** aggregate at C8 inside **11.00 GiB**. On 8 GiB, `1×32k` (`--n-cpu-moe 12`, **6.90 GiB**) sustains **31.5–29.6 tok/s** across 0.5k–30k, while `8×16k` (`--n-cpu-moe 15`, **7.05 GiB**) reaches **38.2 tok/s** aggregate at C8.
- **Full quality gates pass cleanly on `8b8662c` (C8, Q8 KV, `reasoning_effort: low`, `max_tokens: 8192`):** **GSM8K 239/250 (95.6%, 0 truncated)**, **Tools 30/30**, **HumanEval 153/164 (93.3%, 0 truncated)**, 0 HTTP errors.

## Summary across VRAM tiers

| Target | Slots / Offload | Decode 0.5k / 8k / max (tok/s) | C1 / C2 / C4 / **C8** aggregate (tok/s) | Per stream @ max | Peak `llama-server` GiB |
|---|---|---:|---:|---:|---:|
| **16 GiB** ([recipe](../../llamacpp/gpt-oss-20b-mxfp4-16gib/)) | 8×16k / full GPU | **151 / 139 / 130** (15k) | **146 / 201 / 253 / 324** | **41.0** | **12.95** |
| **12 GiB** ([C1 recipe](../../llamacpp/gpt-oss-20b-mxfp4-12gib/)) | 1×32k / `--n-cpu-moe 2` | **86.9 / 84.3 / 72.6** (30k) | **83.2** / — / — / — | **86.3** | **10.85** |
| **12 GiB** ([C8 recipe](../../llamacpp/gpt-oss-20b-mxfp4-12gib-8x16k/)) | 8×16k / `--n-cpu-moe 5` | 63.6 / 55.9 / 53.1 (15k) | 53.4 / 66.6 / 74.0 / **89.1** | 11.3 | **11.00** |
| **8 GiB** ([C1 recipe](../../llamacpp/gpt-oss-20b-mxfp4-8gib/)) | 1×32k / `--n-cpu-moe 12` | **31.5 / 30.7 / 29.6** (30k) | **30.1** / — / — / — | **31.2** | **6.90** |
| **8 GiB** ([C8 recipe](../../llamacpp/gpt-oss-20b-mxfp4-8gib-8x16k/)) | 8×16k / `--n-cpu-moe 15` | 31.0 / 28.2 / 26.3 (15k) | 27.1 / 26.8 / 35.4 / **38.2** | 4.83 | **7.05** |

![Concurrency aggregate throughput across 8, 12, and 16 GiB](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed across 8, 12, and 16 GiB](bench/charts/context-decode_tps.png)
