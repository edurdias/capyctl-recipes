# Gemma 4 26B-A4B on llama.cpp: 8, 12, and 16 GiB VRAM tiers (QAT Q4_0 vs. PTQ GGUF)

[Benchmark report](bench/report.html) · [Tables](bench/summary.md) · [CSV](bench/data.csv) · [16 GiB 1×32k](../../llamacpp/gemma-4-26b-a4b-qat-16gib/) · [16 GiB 8×16k](../../llamacpp/gemma-4-26b-a4b-qat-16gib-8x16k/) · [12 GiB 1×32k](../../llamacpp/gemma-4-26b-a4b-qat-12gib/) · [12 GiB 8×16k](../../llamacpp/gemma-4-26b-a4b-qat-12gib-8x16k/) · [8 GiB 1×32k](../../llamacpp/gemma-4-26b-a4b-qat-8gib/) · [8 GiB 8×16k](../../llamacpp/gemma-4-26b-a4b-qat-8gib-8x16k/)

Measured through published **Keystone 0.2.3** and **llama.cpp `8b8662c`** on an RTX 4090 Laptop 16 GB (with external CUDA pins enforcing hard `11.28 GiB` and `7.28 GiB` free-VRAM ceilings for the 12 GiB and 8 GiB targets).

## Key finding: `--reasoning off` + official QAT Q4_0 resolves the Wave 1 truncation loop

- **Why Wave 1 PTQ GGUFs failed:** On `llama.cpp 8b8662c`, `--jinja` enables thinking **by default** for Gemma 4, whereas Gemma 4's source Hugging Face chat template (used by our `vLLM`/`SGLang` NVFP4 baseline at 244/250 GSM8K) defaults to **`enable_thinking: false`**. With thinking forced on under greedy decoding (`temperature: 0`), `unsloth/gemma-4-26B-A4B-it-GGUF` `UD-IQ2_M` (9.33 GiB) and `UD-IQ4_XS` (12.66 GiB) hit 24–37% GSM8K truncation caps (even under F16 KV).
- **Official QAT Q4_0 (`google/gemma-4-26B-A4B-it-qat-q4_0-gguf@d1c082be`, 13.45 GiB) with `--reasoning off` clears every quality gate:**
  - **GSM8K:** **242/250 (96.8%, 0 truncated, 0 errors)** — inside the 244/250 NVFP4 r3 no-draft 95% Wilson interval (`94.86%–98.90%`).
  - **Tools:** **30/30 (100%)**, 0 errors.
  - **HumanEval:** **160/164 (97.6%, 1 truncated, 0 errors)**.
- **30 MoE blocks × 408.4 MiB/layer (`1.47 GiB` non-MoE) scale cleanly down to 8 GiB:** `16 GiB` runs `1×32k` **100% GPU-resident** at **126–92 tok/s** (`14.45 GiB`), while selective `--n-cpu-moe` offload delivers `8×16k` C8 at **114.9 / 68.1 / 42.2 tok/s** across `16 / 12 / 8 GiB`.

## Summary across VRAM tiers (`gemma-4-26B_q4_0-it.gguf`, Q8 KV, `--reasoning off`)

| Target | Slots / Offload | Decode 0.5k / 8k / max (tok/s) | C1 / C2 / C4 / **C8** aggregate (tok/s) | Peak `llama-server` GiB |
|---|---|---:|---:|---:|
| **16 GiB** ([C1 recipe](../../llamacpp/gemma-4-26b-a4b-qat-16gib/)) | 1×32k / full GPU | **126 / 116 / 92.1** (30k) | **128** / — / — / — | **14.45** |
| **16 GiB** ([C8 recipe](../../llamacpp/gemma-4-26b-a4b-qat-16gib-8x16k/)) | 8×16k / `--n-cpu-moe 5` | 70.0 / 30.7 / 25.7 (15k) | 37.2 / 87.3 / 106 / **115** | **15.02** |
| **12 GiB** ([C1 recipe](../../llamacpp/gemma-4-26b-a4b-qat-12gib/)) | 1×32k / `--n-cpu-moe 10` | **41.5 / 44.2 / 40.5** (30k) | 23.4* / — / — / — | **10.71** |
| **12 GiB** ([C8 recipe](../../llamacpp/gemma-4-26b-a4b-qat-12gib-8x16k/)) | 8×16k / `--n-cpu-moe 16` | 39.1 / 36.8 / 37.5 (15k) | 37.2 / 44.1 / 51.3 / **68.1** | **10.64** |
| **8 GiB** ([C1 recipe](../../llamacpp/gemma-4-26b-a4b-qat-8gib/)) | 1×32k / `--n-cpu-moe 20` | **31.1 / 29.6 / 28.0** (30k) | **30.3** / — / — / — | **6.72** |
| **8 GiB** ([C8 recipe](../../llamacpp/gemma-4-26b-a4b-qat-8gib-8x16k/)) | 8×16k / `--n-cpu-moe 26` | 27.6 / 26.5 / 25.6 (15k) | 29.6 / 39.9 / 32.7 / **42.2** | **6.65** |

\* `12 GiB 1×32k` C1 512-tok round experienced transient host CPU contention during its concurrency block; context sweep ran clean at `41.5–46.0 tok/s`.

![Concurrency aggregate throughput across 8, 12, and 16 GiB](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed across 8, 12, and 16 GiB](bench/charts/context-decode_tps.png)

## Wave 1 PTQ negative finding (retained)

Before switching to official QAT + `--reasoning off`, both `unsloth/gemma-4-26B-A4B-it-GGUF` PTQ builds failed GSM8K under `llama-server --jinja` default thinking:

| Build | Size | KV dtype | Result |
|---|---:|---|---|
| `UD-IQ2_M` (`0f62d50f`) | 9.33 GiB | `q8_0` | 379 tok/s @ C8, aborted at ~37% (31/~84) 8,192-tok GSM8K truncations |
| `UD-IQ4_XS` (`0f62d50f`) | 12.66 GiB | `q8_0` / `f16` | 243 tok/s @ C4, aborted at ~24% (12/~50) 8,192-tok truncations under Q8 KV and 4/15 (26.7%) 2,048-tok truncations under F16 KV |
