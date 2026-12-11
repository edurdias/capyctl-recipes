# Clef-Flash on llama.cpp: 8 GiB (Q4_K_M) and 12 GiB (Q8_0) discrete GPUs

[Benchmark report](bench/report.html) · [Tables](bench/summary.md) · [CSV](bench/data.csv) · [8 GiB Q4_K_M recipe](../../llamacpp/clef-flash-q4km-8gib/) · [12 GiB Q8_0 recipe](../../llamacpp/clef-flash-q8-12gib/)

Measured through CapyCTL `0.2.1` and llama.cpp `1.1.1-dev` (`8b8662c`) on a discrete RTX 4090 Laptop 16 GB GPU (Ada SM89; another workload's engine at 2.5 GiB was resident, and each Clef-Flash process's own GPU memory was sampled directly via `nvidia-smi`). Both checkpoints come from [`ggml-org/Clef-Flash-GGUF`](https://huggingface.co/ggml-org/Clef-Flash-GGUF) at revision `c3d925454595d792d5333da8b35f3c09911f7568`.

- **12 GiB (`Q8_0` default, 9.83 GiB peak, 100% GPU):** Clears the **≥99%** held-out BF16 agreement target at **99.263%** (`5,255/5,294`, mean KL `0.000459`, mean TV `0.00587`) — ahead of every SGLang quantized build in [clef-flash-builds-gb10](../clef-flash-builds-gb10/) — and matches BF16 on API-Bank (**472/508 = 92.91%**). Answers 1q 200-token requests in **84.7 ms** p50 and sustains **2.14–2.16 req/s** (**6.41–6.47 q/s**) across C1–C8 with zero errors.
- **12 GiB 8k companion (`Q8_0` + 8-layer CPU offload, 11.54 GiB peak):** Covers up to **8,192-token** inputs (including full API-Bank tool catalogs) inside a 12 GiB card at **1.53 req/s** (**4.59 q/s**) C8 and **2,387 ms** p50 at 7.5k tokens.
- **8 GiB (`Q4_K_M`, 7.59 GiB peak, 100% GPU):** Fits an 8 GiB discrete card with all 33/33 layers on GPU, answering 1q 200-token requests in **87.4 ms** p50 and sustaining **2.08 req/s** (**6.23 q/s**) at C8. Held-out BF16 agreement is **97.677%** (`5,171/5,294`) — below the 99% target and essentially tied with published SGLang NVFP4 (`97.696%`, `5,172/5,294`).

## Why discrete cards cap `--ubatch-size`

`llama.cpp` processes a decision request in a single physical batch and reserves an `O(ubatch²)` F32 attention compute buffer inside the Clef decision head during `sched_reserve`:

| `--ubatch-size` | `CUDA0` compute buffer | `Q4_K_M` total VRAM (all 33 layers GPU) | `Q8_0` total VRAM (all 33 layers GPU) |
|---:|---:|---:|---:|
| 2,048 | 0.56 GiB (`570 MiB`) | 6.56 GiB (`6,716 MiB`) | 8.81 GiB (`9,020 MiB`) |
| 3,072 | 0.89 GiB (`908 MiB`) | 6.89 GiB (`7,054 MiB`) | 9.14 GiB (`9,358 MiB`) |
| **4,096** | **1.52 GiB (`1,554 MiB`)** | **7.59 GiB (measured peak)** | **9.83 GiB (measured peak)** |
| 6,144 | 3.12 GiB (`3,194 MiB`) | 9.12 GiB (`9,340 MiB`) | 11.37 GiB (`11,644 MiB`) |
| 8,192 | 5.17 GiB (`5,298 MiB`) | 11.28 GiB (`11,550 MiB`) | 13.47 GiB (`13,794 MiB`) *(11.54 GiB with 8 layers on CPU)* |
| 16,384 | 19.55 GiB (`20,018 MiB`) | OOM on ≤16 GiB discrete | OOM on ≤16 GiB discrete |

On a unified-memory GB10 (`llamacpp/clef-flash-gb10/`), `ubatch=16384` can reserve 20 GiB virtually and demand-page only touched memory. On discrete 8–16 GiB cards, physical `cudaMalloc` enforces the reserve up front.

## Summary

| Recipe | Quant / layers | Max input | Peak GPU GiB | 1q 200t / 2k / max p50 ms | C8 req/s (q/s) | Held-out BF16 agreement (5,294 q) | Mean / Max TV | API-Bank |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [8 GiB Q4_K_M](../../llamacpp/clef-flash-q4km-8gib/) | `Q4_K_M` (33/33 GPU) | 4,096 | **7.59** | 87.4 / 455 / 760 (3.2k) | 2.08 (6.23) | 97.677% (`5,171/5,294`) | 0.0181 / 0.5379 | 92.52% (`470/508`) |
| [12 GiB Q8_0](../../llamacpp/clef-flash-q8-12gib/) | `Q8_0` (33/33 GPU) | 4,096 | **9.83** | **84.7 / 437 / 735** (3.2k) | **2.14 (6.41)** | **99.263%** (`5,255/5,294`) | **0.0059 / 0.2192** | **92.91%** (`472/508`) |
| [12 GiB Q8_0 8k](../../llamacpp/clef-flash-q8-12gib/deployment-8k.yaml) | `Q8_0` (25/33 GPU, 8 CPU) | 8,192 | **11.54** | 265 / 621 / 2,387 (7.5k) | 1.53 (4.59) | **99.263%** (`5,255/5,294`) | **0.0059 / 0.2192** | **92.91%** (`472/508`) |

For comparison against SGLang quantized builds on the exact same 2,192-request / 5,294-question held-out cohort ([clef-flash-builds-gb10](../clef-flash-builds-gb10/)): published FP8/Ada achieves `98.451%` (mean TV `0.01171`, mean KL `0.001674`), CapyCTL mixed NVFP4/FP8 achieves `98.224%` (mean TV `0.01509`, mean KL `0.002427`), and published NVFP4/GB10 achieves `97.696%` (mean TV `0.01790`, mean KL `0.003443`). `Q8_0` GGUF (`99.263%`, mean TV `0.00587`, mean KL `0.000459`) is the only quantized build in the repository above 99% BF16 agreement.

![Latency 1 question](bench/charts/latency-1q.png)

![Concurrency throughput](bench/charts/concurrency-requests_per_s.png)
