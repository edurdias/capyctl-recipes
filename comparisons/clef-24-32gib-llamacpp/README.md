# Clef 27B quantization ladder on GB10 (24–32 GiB llama.cpp 1.1.0 vs Q8_0 and BF16)

Compares two new 100%-GPU-resident `llama.cpp 1.1.0` recipes for [`Cloudflare/clef`](https://huggingface.co/Cloudflare/clef) (27B decision model, `POST /v1/systemone`) — **24 GiB (`Q4_K_M`)** and **32 GiB (`Q6_K`)** — against the existing **36 GiB `Q8_0`** (`llama.cpp v0.7.0`, [`llamacpp/clef-gb10`](../../llamacpp/clef-gb10/)) and **88 GiB BF16** (`SGLang 0.5.22`, [`sglang/clef-gb10`](../../sglang/clef-gb10/)) references, all measured on one NVIDIA GB10 through Keystone. All latency and throughput numbers were measured on GB10; discrete 24 GiB and 32 GiB card fits are **projected** from the GB10 `nvidia-smi` observations (recorded outside `bench/`).

*TVD means and maxima cover the 3,000 scored decisions with probability distributions (AG News, BoolQ, Typed Decisions); 5-suite BF16 top-1 covers 3,704 prediction decisions (Home appliances is reported separately for gold accuracy only).*

| Recipe | Quant / Engine | Observed GPU VRAM *(GB10)* | GB10 1q 200t p50 | GB10 1q 2k p50 | AG News | BoolQ | Typed Dec. | API-Bank | GPQA | Home app. | 5-suite BF16 top-1 | Mean / Max TVD *(3,000)* |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [`sglang/clef-gb10`](../../sglang/clef-gb10/) | BF16 / SGLang 0.5.22 | 87.5 GiB | 395 ms | 1,581 ms | 90.4% | 92.4% | 72.4% | 91.5% | 48.0% | 79.5% | reference | reference |
| [`llamacpp/clef-gb10`](../../llamacpp/clef-gb10/) | Q8_0 / llama.cpp 0.7.0 | 35.4 GiB | 560 ms | 2,202 ms | 90.0% | 92.6% | 72.1% | 91.9% | 46.4% | 81.8% | **99.00%** (`3,667/3,704`) | 0.0071 / 0.0832 |
| [`llamacpp/clef-q6k-32gib`](../../llamacpp/clef-q6k-32gib/) | **Q6_K** / llama.cpp 1.1.0 | **29.30 GiB** (`30100MiB` req) | 491 ms | 2,578 ms | 90.0% | **92.6%** | **72.5%** | **91.5%** | **48.0%** | **81.8%** | **98.79%** (`3,659/3,704`) | **0.0093 / 0.1048** |
| [`llamacpp/clef-q4km-24gib`](../../llamacpp/clef-q4km-24gib/) | **Q4_K_M** / llama.cpp 1.1.0 | **19.38 GiB** @ 4k (`20GiB` req) / **23.45 GiB** @ 8k* | **399 ms** | **2,149 ms** | 90.0% | **92.8%** | 72.2% | **91.7%** | **49.0%** | **80.7%** | 97.68% (`3,618/3,704`) | 0.0181 / 0.2053 |

*\*Q4_K_M full-suite accuracy and 7k-token latency were recorded in a separate GB10 run at `--ubatch-size 8192` (`23.45 GiB`) to cover API-Bank's 6,428–7,389 token inputs; the shipped 24 GiB manifest defaults to `--ubatch-size 4096` (`19.38 GiB`, `resources.gpu: 20GiB`) to clear Keystone 0.2.3's default 8% standalone reserve (~`22,600 MiB`).*

## Takeaways

- **32 GiB projected pick (`llamacpp/clef-q6k-32gib`)**: Cuts observed GPU allocation from `35.4 GiB` (`Q8_0`) to **29.30 GiB** (`30,008 MiB`, `resources.gpu: 30100MiB`, leaving ~`138 MiB` below a nominal 32 GiB card's `30,146 MiB` default standalone managed limit while covering 8k-state 5-question inputs up to 8,680 archived tokens at `--ubatch-size 10240`). Matches `Q8_0`'s exact BF16 top-1 agreement rates on AG News (**99.60%**), BoolQ (**99.80%**), API-Bank (**99.41%**), and GPQA Diamond (**97.96%**), with **8 fewer matches to BF16** overall (`98.79%`, `3,659/3,704`, 95% Wilson `98.38–99.09%`, `mean TVD 0.0093`, `max TVD 0.1048`; Q6 and Q8 differ from each other on `48/3,704` rows). Note: `98.79%` is slightly below 99%; workloads strictly requiring ≥99% five-suite BF16 top-1 agreement should use `Q8_0` (`99.00%`) or BF16.
- **24 GiB projected pick (`llamacpp/clef-q4km-24gib`)**: Fits Clef 27B 100% GPU-resident under a 24 GiB card's default standalone reserve at `--ubatch-size 4096` (**19.38 GiB** observed on GB10, `resources.gpu: 20GiB`, inputs ≤ 4,096 tokens). In the separate GB10 `--ubatch-size 8192` evaluation (`23.45 GiB`), it achieves **399 ms p50** at 1q 200-token state (29% faster than `v0.7.0` Q8_0, matching SGLang BF16's 395 ms) and beats BF16 gold accuracy on **four of six** suites (trails on AG News and Typed Decisions). Trade-off: five-suite BF16 top-1 agreement is `97.68%` (`3,618/3,704`, `mean TVD 0.0181`, `max TVD 0.2053`, below the 99% target), though AG News (`99.20%`) and BoolQ (`99.60%`) stay above 99%.

## Combined benchmark report

Combined `shardiolabs-bench 0.3.1` comparison across all four configurations (measured on 1× NVIDIA GB10; discrete 24/32 GiB fits projected): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv).

![Latency 1 question](bench/charts/latency-1q.png)

![Typed Decisions reliability](bench/charts/reliability-typed_decisions.png)
