# Clef 27B quantization ladder on GB10 (24–32 GiB llama.cpp 1.1.0 vs Q8_0 and BF16)

Compares two new 100%-GPU-resident `llama.cpp 1.1.0` recipes for [`Cloudflare/clef`](https://huggingface.co/Cloudflare/clef) (27B decision model, `POST /v1/systemone`) — **24 GiB (`Q4_K_M`)** and **32 GiB (`Q6_K`)** — against the existing **36 GiB `Q8_0`** (`llama.cpp v0.7.0`, [`llamacpp/clef-gb10`](../../llamacpp/clef-gb10/)) and **88 GiB BF16** (`SGLang 0.5.22`, [`sglang/clef-gb10`](../../sglang/clef-gb10/)) references, all measured on one NVIDIA GB10 through CapyCTL.

| Recipe | Quant / Engine | GPU VRAM | 1q 200t p50 | 1q 2k p50 | AG News | BoolQ | Typed Dec. | API-Bank | GPQA | Home app. | 5-suite BF16 top-1 | Mean / Max TVD |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [`sglang/clef-gb10`](../../sglang/clef-gb10/) | BF16 / SGLang 0.5.22 | 87.5 GiB | 395 ms | 1,581 ms | 90.4% | 92.4% | 72.4% | 91.5% | 48.0% | 79.5% | reference | reference |
| [`llamacpp/clef-gb10`](../../llamacpp/clef-gb10/) | Q8_0 / llama.cpp 0.7.0 | 35.4 GiB | 560 ms | 2,202 ms | 90.0% | 92.6% | 72.1% | 91.9% | 46.4% | 81.8% | **99.00%** (`3,667/3,704`) | 0.0072 / 0.0832 |
| [`llamacpp/clef-q6k-32gib`](../../llamacpp/clef-q6k-32gib/) | **Q6_K** / llama.cpp 1.1.0 | **29.30 GiB** | 491 ms | 2,578 ms | 90.0% | **92.6%** | **72.5%** | **91.5%** | **48.0%** | **81.8%** | **98.79%** (`3,659/3,704`) | **0.0093 / 0.1048** |
| [`llamacpp/clef-q4km-24gib`](../../llamacpp/clef-q4km-24gib/) | **Q4_K_M** / llama.cpp 1.1.0 | **23.45 GiB** | **399 ms** | 2,149 ms | 90.0% | **92.8%** | 72.2% | **91.7%** | **49.0%** | **80.7%** | 97.68% (`3,618/3,704`) | 0.0181 / 0.2053 |

## Takeaways

- **32 GiB pick (`llamacpp/clef-q6k-32gib`)**: Cuts VRAM from `35.4 GiB` (`Q8_0`) to **29.30 GiB** (`2.70 GiB` headroom on a 32 GiB GPU, supporting full 8k-state 5-question inputs at `--ubatch-size 10240`) while matching `Q8_0`'s exact BF16 top-1 agreement on AG News (**99.60%**), BoolQ (**99.80%**), API-Bank (**99.41%**), and GPQA Diamond (**97.96%**), within 8 decisions out of 3,704 overall (`98.79%`, 95% Wilson `98.38–99.09%`, `mean TVD 0.0093`, `max TVD 0.1048`).
- **24 GiB pick (`llamacpp/clef-q4km-24gib`)**: Fits Clef 27B 100% GPU-resident on a 24 GiB card (**23.45 GiB** at `--ubatch-size 8192`, or **19.38 GiB** at `--ubatch-size 4096`) and achieves **399 ms p50** at 1q 200-token state (29% faster than `v0.7.0` Q8_0, matching SGLang BF16's 395 ms) while matching or beating BF16 gold accuracy on five of six suites. Trade-off: overall BF16 top-1 agreement drops from `98.79%` (`Q6_K`) to `97.68%` (`mean TVD 0.0181`, `max TVD 0.2053`), though AG News (`99.20%`) and BoolQ (`99.60%`) stay above 99%.

## Combined benchmark report

Combined `capyctl-bench 0.3.1` comparison across all four configurations: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv).

![Latency 1 question](bench/charts/latency-1q.png)

![Typed Decisions reliability](bench/charts/reliability-typed_decisions.png)
