# Clef-Flash on llama.cpp: 8 GiB (Q4_K_M) and 12 GiB (Q8_0) discrete GPUs

[Benchmark report](bench/report.html) · [Tables](bench/summary.md) · [CSV](bench/data.csv) · [API-Bank gold scores](bench/api-bank-gold.json) · [`--ubatch-size` probe](bench/ubatch-vram-probe.json) · [8 GiB Q4_K_M recipe](../../llamacpp/clef-flash-q4km-8gib/) · [12 GiB Q8_0 recipe](../../llamacpp/clef-flash-q8-12gib/)

Measured through Keystone `0.2.1` and llama.cpp `1.1.1-dev` (`8b8662c`) on a discrete RTX 4090 Laptop 16 GB GPU (Ada SM89; another workload's engine at 2.5 GiB was resident, and each Clef-Flash process's own GPU memory was sampled directly via `nvidia-smi`). Both checkpoints come from [`ggml-org/Clef-Flash-GGUF`](https://huggingface.co/ggml-org/Clef-Flash-GGUF) at revision `c3d925454595d792d5333da8b35f3c09911f7568`. Every recipe is sized to admit and stay strictly within Keystone standalone's discrete GPU managed limit (`total - max(1 GiB, 8%)` computed from the driver-reported total: ~`7,164 MiB` on an `8,188 MiB` card, ~`11,258 MiB` on a `12,282 MiB` card).

- **12 GiB (`Q8_0` default, 9.83 GiB peak, 100% GPU, `resources.gpu: 10GiB`):** Answers 1q 200-token requests in **84.7 ms** p50 and sustains **2.14–2.16 req/s** (**6.41–6.47 q/s**) across C1–C8 with zero errors. Evaluated across all 2,192 held-out requests (5,294 questions, up to 7,389 tokens) in a separate 8k 8-block CPU-offload run (`11.54 GiB` peak), `Q8_0` clears the **≥99%** BF16 agreement target at **99.263%** (`5,255/5,294`, mean KL `0.000459`, mean TV `0.00587`) — ahead of every SGLang quantized build in [clef-flash-builds-gb10](../clef-flash-builds-gb10/) — and scores **472/508 (92.91%)** on API-Bank (equal gold score to BF16's `472/508`; `503/508` top-1 agreement).
- **12 GiB 8k companion (`Q8_0` + 12-layer CPU offload, 10.78 GiB peak, `resources.gpu: 11200MiB`):** Covers up to **8,192-token** inputs (including full API-Bank tool catalogs) inside standalone's managed limit at **1.33–1.35 req/s** (**3.98–4.05 q/s**) across C1–C8 and **2,344 ms** p50 at 7.2k tokens (performance rerun only; accuracy was measured on the earlier 8-block 8k run).
- **8 GiB (`Q4_K_M` + 5-layer CPU offload, 6.79 GiB peak, `resources.gpu: 7100MiB`):** Fits standalone's managed limit on driver-reported 8 GiB cards while retaining full 4,096-token coverage (including all 88 Home appliances cases), answering 1q 200-token requests in **171 ms** p50 and sustaining **1.76–1.78 req/s** (**5.28–5.33 q/s**) across C1–C8. Evaluated across the full 5,294-question held-out cohort in a separate 8k full-GPU run (`11.28 GiB`), `Q4_K_M` reaches **97.677%** BF16 agreement (`5,171/5,294`) — below the 99% target and essentially tied with published SGLang NVFP4 (`97.696%`, `5,172/5,294`) — and **470/508 (92.52%)** on API-Bank.

## Why discrete cards cap `--ubatch-size`

`llama.cpp` processes a decision request in a single physical batch and reserves an `O(ubatch²)` F32 attention compute buffer inside the Clef decision head during `sched_reserve`. Direct `llama-server` startup probes ([bench/ubatch-vram-probe.json](bench/ubatch-vram-probe.json)):

| `--ubatch-size` | `CUDA0` compute buffer | `Q4_K_M` VRAM (33/33 GPU) | `Q8_0` VRAM (33/33 GPU) |
|---:|---:|---:|---:|
| 2,048 | 0.56 GiB (`570 MiB`) | 6.56 GiB (`6,716 MiB`) | 8.81 GiB (`9,020 MiB`) |
| 3,072 | 0.89 GiB (`908 MiB`) | 6.89 GiB idle / 6.93 GiB peak (`7,100 MiB`) | 9.14 GiB (`9,358 MiB`) |
| **4,096** | **1.52 GiB (`1,554 MiB`)** | 7.52 GiB (`7,700 MiB`; **6.79 GiB** with 5 blocks on CPU) | **9.83 GiB** measured peak (`10,070 MiB`) |
| 6,144 | 3.12 GiB (`3,194 MiB`) | 9.12 GiB (`9,340 MiB`) | 11.37 GiB (`11,644 MiB`) |
| 8,192 | 5.17 GiB (`5,298 MiB`) | 11.18 GiB (`11,444 MiB`) | 13.47 GiB (`13,794 MiB`; **10.78 GiB** with 12 blocks on CPU) |
| 16,384 | 19.55 GiB (`20,018 MiB`) | OOM on ≤16 GiB discrete | OOM on ≤16 GiB discrete |

On a unified-memory GB10 (`llamacpp/clef-flash-gb10/`), `ubatch=16384` can reserve 19.55 GiB virtually and demand-page only touched memory. On discrete 8–16 GiB cards, physical `cudaMalloc` enforces the reserve up front.

## Summary

All three series ran with uniform `shardiolabs-bench 0.3.1` sample counts (`50` runs/point, `50` cache runs, `100` throughput requests/level across C1/C2/C4/C8, `0.0%` errors). Held-out BF16 agreement (2,192 requests / 5,294 questions, longest request 7,389 tokens) and API-Bank gold scores (`508` rows, [bench/api-bank-gold.json](bench/api-bank-gold.json)) were measured using `--ubatch-size 8192` on the same pinned checkpoints (marked `†`).

| Recipe | Quant / layers | Max input | `resources.gpu` / Peak GiB | 1q 200t / 2k / max p50 ms | C1–C8 req/s (q/s) | Held-out BF16 agreement `†` | Mean / Max TV `†` | API-Bank gold `†` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [8 GiB Q4_K_M](../../llamacpp/clef-flash-q4km-8gib/) | `Q4_K_M` (28/33 GPU, 5 CPU) | 4,096 | `7100MiB` / **6.79** | 171 / 537 / 840 (3.2k) | 1.76–1.78 (5.28–5.33) | 97.677% (`5,171/5,294`) | 0.0181 / 0.5379 | 92.52% (`470/508`) |
| [12 GiB Q8_0](../../llamacpp/clef-flash-q8-12gib/) | `Q8_0` (33/33 GPU) | 4,096 | `10GiB` / **9.83** | **84.7 / 437 / 735** (3.2k) | **2.14–2.16 (6.41–6.47)** | **99.263%** (`5,255/5,294`) | **0.0059 / 0.2192** | **92.91%** (`472/508`) |
| [12 GiB Q8_0 8k](../../llamacpp/clef-flash-q8-12gib/deployment-8k.yaml) | `Q8_0` (21/33 GPU, 12 CPU) | 8,192 | `11200MiB` / **10.78** | 361 / 709 / 2,344 (7.2k) | 1.33–1.35 (3.98–4.05) | *(see `†` — not rerun on 12-block)* | *(see `†`)* | *(see `†`)* |

`†` Held-out BF16 agreement and API-Bank gold scores (`bench/api-bank-gold.json`) were measured at `--ubatch-size 8192` on the same pinned GGUF checkpoints because API-Bank prompts reach 7,389 tokens: `Q4_K_M` ran full-GPU (`11.28 GiB` peak) and `Q8_0` ran with 8 blocks on CPU (`11.54 GiB` peak). The published 12-block `Q8_0` 8k companion (`10.78 GiB` peak) uses the same `Q8_0` checkpoint and `--ubatch-size 8192` with 4 additional blocks on CPU; its rerun covered performance only and did not rerun the held-out accuracy cohort. `Q8_0`'s `472/508` API-Bank gold score equals BF16's `472/508` (`503/508` top-1 agreement: `470` both correct, `2` `Q8_0`-only, `2` BF16-only).

For comparison against SGLang quantized builds on the exact same 2,192-request / 5,294-question held-out cohort ([clef-flash-builds-gb10](../clef-flash-builds-gb10/)): published FP8/Ada achieves `98.451%` (mean TV `0.01171`, mean KL `0.001674`), Keystone mixed NVFP4/FP8 achieves `98.224%` (mean TV `0.01509`, mean KL `0.002427`), and published NVFP4/GB10 achieves `97.696%` (mean TV `0.01790`, mean KL `0.003443`). `Q8_0` GGUF (`99.263%`, mean TV `0.00587`, mean KL `0.000459`) is the only quantized build in the repository above 99% BF16 agreement.

![Latency 1 question](bench/charts/latency-1q.png)

![Concurrency throughput](bench/charts/concurrency-requests_per_s.png)
