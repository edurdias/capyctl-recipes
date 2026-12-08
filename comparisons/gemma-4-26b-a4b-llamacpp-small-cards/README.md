# Gemma 4 26B-A4B GGUF on llama.cpp (16 GiB): fast throughput, failed greedy truncation gate

[Benchmark report](bench/report.html) · [Tables](bench/summary.md) · [CSV](bench/data.csv)

**No recipe published.** Both `UD-IQ2_M` (9.33 GiB) and `UD-IQ4_XS` (12.66 GiB) from [`unsloth/gemma-4-26B-A4B-it-GGUF`](https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF) (`c099eb48e663fd284577b04978a94ffccb261841`) run quickly on a 16 GB RTX 4090 Laptop GPU through published **CapyCTL 0.2.3** and **llama.cpp `8b8662c`** (2026-12-08), but **both fail the GSM8K greedy truncation gate**, even with F16 KV cache.

## Measured throughput (16 GiB, Q8 KV, full GPU)

| Quant / Slots | Decode 0.5k / 8k / max (tok/s) | C1 / C2 / C4 / C8 aggregate (tok/s) | Peak `llama-server` GiB | GSM8K truncation screen (`temp=0`) |
|---|---:|---:|---:|---|
| `UD-IQ2_M` / 8×16k | 132 / 122 / 113 (15k) | 129 / 201 / 281 / **379** | 12.78 | **31 / ~84 (~37%)** hit 8,192-tok cap (stopped early) |
| `UD-IQ4_XS` / 1×32k | 107 / 101 / 80.9 (30k) | 105 / — / — / — | 13.64 | — |
| `UD-IQ4_XS` / 4×16k | 107 / 101 / 93.9 (15k) | 104 / 166 / **243** / — | 14.58 | **12 / ~50 (~24%)** hit 8,192-tok cap (stopped early) |
| `UD-IQ4_XS` / 1×32k (F16 KV diagnostic) | — | — | 14.01 | **4 / 15 (26.7%)** hit 2,048-tok cap (`Q1, Q3, Q11, Q12`) |

## Why no recipe is published

In our [Gemma 4 26B-A4B NVFP4 comparison](../gemma-4-26b-a4b-nvfp4-builds-gb10/), the same model scores **244/250 (97.6%)** on GSM8K at a 2,048-token cap (`temperature: 0`, 95% Wilson lower bound **94.86%**) and **30/30** on tools. Here, `UD-IQ2_M` truncated ~37% of GSM8K prompts at 8,192 tokens and `UD-IQ4_XS` truncated ~24% at 8,192 tokens under `q8_0` KV — and still truncated **4/15 (26.7%)** at 2,048 tokens when switching to **F16 KV**, isolating the failure to the GGUF / `llama.cpp 8b8662c` Gemma 4 greedy decoding path rather than KV quantization.

Both `UD-IQ2_M` and `UD-IQ4_XS` also loaded under 12 GiB (`UD-IQ2_M` `1×32k` full GPU at 10.31 GiB; `8×16k` `--n-cpu-moe 8` at 10.83 GiB) and 8 GiB (`UD-IQ2_M` `1×32k` `--n-cpu-moe 14` at 6.86 GiB; `8×16k` `--n-cpu-moe 24` at 6.76 GiB), but none is promoted until a GGUF / `llama.cpp` revision clears the full GSM8K + Tools + HumanEval truncation gate. For 24–48 GiB cards, use the qualified NVFP4 recipes instead.

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)
