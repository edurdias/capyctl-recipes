# Inkling 2 Mini on llama.cpp: 8, 12, and 16 GiB VRAM tiers (ISTA IQ3_S & Ora 2.6bpw)

[Benchmark report](bench/report.html) · [Tables](bench/summary.md) · [CSV](bench/data.csv) · [16 GiB 8×16k](../../llamacpp/inkling-2-mini-iq3s-16gib/) · [12 GiB 1×32k](../../llamacpp/inkling-2-mini-ora-12gib/) · [12 GiB 8×16k](../../llamacpp/inkling-2-mini-ora-12gib-8x16k/) · [8 GiB 1×32k](../../llamacpp/inkling-2-mini-ora-8gib/) · [8 GiB 4×16k](../../llamacpp/inkling-2-mini-ora-8gib-4x16k/)

Measured through published **Keystone 0.2.3** and **llama.cpp `8b8662c`** on an RTX 4090 Laptop 16 GB (with external CUDA pins enforcing hard `11.28 GiB` and `7.28 GiB` ceilings for 12 GiB and 8 GiB). Because 5 of every 6 layers use 1,024-token sliding-window attention, KV cache stays tiny across long contexts and high concurrency.

- **Both small GGUFs beat the 104 GiB GB10 baseline on full quality (`--reasoning-effort none`, `max_tokens: 4096`, C8):**
  - **ISTA `IQ3_S` (`10.64 GiB`):** GSM8K **242/250 (96.8%, 1 trunc)**, Tools **28/30** (matches baseline), HumanEval **155/164 (94.5%, 7 trunc)**.
  - **Ora `2.6bpw` (`7.87 GiB`):** GSM8K **243/250 (97.2%, 2 trunc)**, Tools **28/30**, HumanEval **155/164 (94.5%, 7 trunc)**.
  - Compare against the 104 GiB standard baseline (241/250 GSM8K, 28/30 Tools, 154/164 HumanEval) and SGLang FP8 DSpark (240/250, 28/30, 149/164).
- **16 GiB (`ISTA IQ3_S`, full GPU `8×16k`) hits 231.4 tok/s at C8** inside **13.96 GiB** (1.6× faster than the 104 GiB GB10 SGLang FP8 recipe's 141.2 tok/s).
- **Key architectural finding on 8 GiB (`inkling2_loop` loop-preserving offload):** Inkling 2 Mini loops 3× over blocks `6–18`. Using naive `--n-cpu-moe > 6` splits the recurrent loop across CPU and GPU, causing `ggml_gallocr` to balloon the CUDA compute buffer to **4.0–5.6 GiB** (OOM on 8 GiB), while `--cpu-moe` drops decode to **11–12 tok/s**. Using `--override-tensor` to offload **only pre-loop (`0–5`) and post-loop (`18–23` or `20–23`) blocks** keeps the entire recurrent loop on GPU, holding peak VRAM to **6.44–6.67 GiB** and tripling decode speed to **32.8–30.2 tok/s** (**41.0 tok/s** at C4).

## Summary across VRAM tiers

| Target | Quant | Slots / Offload | Decode 0.5k / 8k / max (tok/s) | C1 / C2 / C4 / **C8** aggregate (tok/s) | Peak `llama-server` GiB |
|---|---|---|---:|---:|---:|
| **16 GiB** ([C8 recipe](../../llamacpp/inkling-2-mini-iq3s-16gib/)) | ISTA `IQ3_S` | 8×16k / full GPU | **91.3 / 88.7 / 85.7** (15k) | **89.4 / 136 / 178 / 231** | **13.96** |
| **12 GiB** ([C1 recipe](../../llamacpp/inkling-2-mini-ora-12gib/)) | Ora `2.6bpw` | 1×32k / full GPU | **94.1 / 90.4 / 82.4** (30k) | **89.3** / — / — / — | **8.87** |
| **12 GiB** ([C8 recipe](../../llamacpp/inkling-2-mini-ora-12gib-8x16k/)) | Ora `2.6bpw` | 8×16k / `--n-cpu-moe 3` | 60.0 / 57.6 / 59.4 (15k) | 60.8 / 87.7 / 109 / **112** | **10.94** |
| **8 GiB** ([C1 recipe](../../llamacpp/inkling-2-mini-ora-8gib/)) | Ora `2.6bpw` | 1×32k / pre+post loop CPU | **32.8 / 32.5 / 30.2** (30k) | 22.7 / — / — / — | **6.44** |
| **8 GiB** ([C4 recipe](../../llamacpp/inkling-2-mini-ora-8gib-4x16k/)) | Ora `2.6bpw` | 4×16k / pre+post loop CPU | 31.1 / 29.5 / 30.3 (15k) | 29.4 / 37.3 / **41.0** / — | **6.67** |

![Concurrency aggregate throughput across 8, 12, and 16 GiB](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed across 8, 12, and 16 GiB](bench/charts/context-decode_tps.png)
