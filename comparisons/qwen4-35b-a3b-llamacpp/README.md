# Qwen4-35B-A3B on llama.cpp: weight, KV precision, and VRAM-tier choices (8–16 GiB)

[Benchmark report](bench/report.html) · [Tables](bench/summary.md) · [CSV](bench/data.csv) · [8 GiB 1×32k recipe](../../llamacpp/qwen4-35b-a3b-iq1s-8gib/) · [8 GiB 8×16k recipe](../../llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k/) · [12 GiB recipe](../../llamacpp/qwen4-35b-a3b-iq1s-12gib/) · [16 GiB recipe](../../llamacpp/qwen4-35b-a3b-iq2s-16gib/) · [Summary cards (dark)](bench/summary/summary-wide-dark.png) · [(all tiers)](bench/summary/all-tiers-wide-dark.png)

![Qwen4-35B-A3B on 8, 12, and 16 GiB GPUs summary card](bench/summary/summary-wide-dark.png)

![Qwen4-35B-A3B measured recipes from 8 GiB to 100 GiB](bench/summary/all-tiers-wide-dark.png)

At four streams, IQ1_S/F16 reached 247.6 tok/s at 12.34 GiB, versus 232.1 tok/s at 15.13 GiB for IQ2_S/Q8. With IQ2_S weights, Q8 KV made four 32k slots possible but barely changed two-stream throughput (166.3 vs 167.7 tok/s). None of the three configurations started at eight slots.

| Weights / KV | Streams | Aggregate tok/s | vs own 1-stream run | Decode tok/s per stream | First token p50 / p95 (s) | Peak card GiB |
|---|---:|---:|---:|---:|---:|---:|
| IQ1_S / F16 | 1 | 109.6 | 1.00× | 113.2 | .156 / .159 | 9.77 |
| IQ1_S / F16 | 2 | 177.3 | 1.62× | 92.9 | .269 / .303 | 10.63 |
| IQ1_S / F16 | 4 | 247.6 | 2.26× | 66.0 | .534 / .552 | 12.34 |
| IQ1_S / F16 | 8 | — | — | — | — | Compute buffer OOM |
| IQ2_S / F16 | 1 | 102.5 | 1.00× | 105.5 | .151 / .157 | 13.75 |
| IQ2_S / F16 | 2 | 167.7 | 1.64× | 87.4 | .250 / .294 | 14.60 |
| IQ2_S / F16 | 4 | — | — | — | — | KV cache OOM |
| IQ2_S / F16 | 8 | — | — | — | — | KV cache OOM |
| IQ2_S / Q8 KV | 1 | 100.1 | 1.00× | 102.7 | .142 / .146 | 13.41 |
| IQ2_S / Q8 KV | 2 | 166.3 | 1.66× | 86.6 | .258 / .293 | 13.99 |
| IQ2_S / Q8 KV | 4 | 232.1 | 2.32× | 61.1 | .504 / .510 | 15.13 |
| IQ2_S / Q8 KV | 8 | — | — | — | — | RS cache OOM |

[Per-configuration JSON and engine failure excerpts](bench/runs/) · [Baseline chart](bench/charts/concurrency-baseline.png). All 85 measured requests completed. A dash means the engine ran out of GPU memory before serving, not zero throughput.

Keystone 0.2.3, llama.cpp `8b8662c`, Unsloth GGUF `400b9113`. Each deployment reserved 32,768 tokens per slot. The benchmark used short prompts from the same eight-prompt pool, one warmup round and five measured rounds with 512 generated tokens per request. Repeated prompts can hit the prefix cache. Throughput is the median across rounds; memory is the largest sampled whole-card reading. Four slots do not imply four full windows were prefilled. The IQ1_S four-stream run exceeded 12 GiB; IQ2_S/Q8 exceeded its 14.5 GiB reservation on this dedicated 16 GB card.

**Quality:** single-stream F16 KV scored 244/250 GSM8K for IQ1_S and 242/250 for IQ2_S; both passed 29/30 tool-call checks.

## Follow-up C8 screening with Q8 KV (2026-12-08)

Using `kv_cache_dtype: q8_0` (`q4_0` KV failed engine init under Qwen4 FlashAttention), **both 12 GiB (hard-capped to 11.28 GiB free VRAM via external 4,334 MiB CUDA pin) and 16 GiB sustained C8** (2 rounds, 512 output tokens, Keystone 0.2.3):

| Target | Weights / Slots / KV | C1 / C2 / C4 / **C8** aggregate (tok/s) | Per stream @ max | Peak `llama-server` GiB | GSM8K (C8, Q8 KV) | Tool calls |
|---|---|---:|---:|---:|---:|---:|
| **8 GiB** (capped, `--n-cpu-moe 26`) | `UD-IQ1_S` / 8×16k / Q8 | 29.2 / 35.6 / 32.1 / **47.5** | 6.07 | **7.02** | 243/250 (97.2%)* | 29/30* |
| **8 GiB** (capped, `--n-cpu-moe 16`) | `UD-IQ1_S` / 1×32k / Q8 | **40.5–42.9** (37.0 @ 512t / 41.9 @ 256t) / — / — / — | **42.9** (44.0 burst) | **6.81** | 243/250 (97.2%)* | 29/30* |
| **12 GiB** (capped) | `UD-IQ1_S` / 8×16k / Q8 | 109.2 / 179.4 / 248.8 / **350.2** | **44.9** | **11.20** | 243/250 (97.2%) | 29/30 |
| **12 GiB** (capped) | `UD-IQ1_S` / 4×32k / Q8 | 109.9 / 172.2 / **243.2** / — | 66.1 | **11.04** | 243/250 (97.2%) | 29/30 |
| **16 GiB** | `UD-IQ1_S` / 8×32k / Q8 | 110.1 / 175.7 / 244.3 / **344.8** | **44.8** | **13.18** | **243/250 (97.2%)** | 29/30 |
| **16 GiB** | `UD-IQ2_S` / 8×16k / Q8 | 89.7 / 133.3 / 200.4 / **297.1** | 37.8 | 15.17 | 239/250 (95.6%) | 29/30 |

\* Same `UD-IQ1_S` checkpoint and `q8_0` KV cache as the 12 GiB accuracy run; only MoE layer placement differs (`--n-cpu-moe`). Per-run JSONs: [8 GiB 1×32k full bench](../../llamacpp/qwen4-35b-a3b-iq1s-8gib/bench/results.json) · [8 GiB 8×16k full bench](../../llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k/bench/results.json) · [12-iq1s-q8_0-8x16k.json](bench/runs/12-iq1s-q8_0-8x16k.json) · [12-iq1s-q8_0-4x32k.json](bench/runs/12-iq1s-q8_0-4x32k.json) · [16-iq1s-q8_0-8x32k.json](bench/runs/16-iq1s-q8_0-8x32k.json) · [16-iq2s-q8_0-8x16k.json](bench/runs/16-iq2s-q8_0-8x16k.json).
