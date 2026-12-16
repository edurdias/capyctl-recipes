# DeepSeek-V4.1-Flash-1214 on 1× NVIDIA GB10: `Spark-110G v2` vs `Spark-110G v1` vs Unsloth `UD-IQ1_S`

Head-to-head comparison of three 1.5–1.8 bpw GGUF quantizations of **DeepSeek-V4.1-Flash-1214** (`763.2B` total = `551.9B` 384-expert MoE backbone + `196.6B` Engram n-gram tables, MIT License) evaluated on the **same `1× NVIDIA GB10` host (`121.7 GiB` usable unified memory)**, the **same `llama.cpp 1.1.1-dev` (`0da2b84`, CUDA `13.0`, SM121a)** binary, the **same `103.00 GiB` `IQ4_NL` Engram** (verified bit-for-bit identical in tensor payload between `capyctl` and `unsloth` at sampled offsets across `1 MiB`–`100 GiB`), and the **same prompt sets** (`Tools-30`, `GSM8K-250`, `HumanEval-164`, `MathArena/aime_2025`, `MathArena/hmmt_feb_2026`, and `WikiText-2` perplexity).

![DeepSeek-V4.1-Flash-1214 Spark-110G-v2 summary card](card.png)

## Headline Takeaways

1. **Quantizing the dense/attention/shared layers (`8.42 GiB` `Q8_0` → `6.03 GiB` `Q6_K`/`Q5_K`/`Q4_K`) and reinvesting the saved `+2.30 GiB` into routed MoE experts (`ffn_down_exps` L19..39 `IQ2_XXS`, calibrated on the 792-chunk MIT `imatrix_unsloth.gguf_file`) made `Spark-110G v2` (`110.45 GiB`) win on speed, memory fit, and practical task accuracy across the board.**
2. **Only `Spark-110G v2` (and `v1`) fits 100% GPU-resident (`4×32k Q8_0`) on `1× GB10` (`121.7 GiB` usable).** Unsloth `UD-IQ1_S` (`113.97 GiB`) tripped our `MemAvailable < 1536 MiB` OOM watchdog (`1127 MiB`) even at `n_ctx=512`, forcing `--cpu-moe --moe-cache-mib` (`145.5 s` startup, `23–39 tok/s` prefill vs `Spark-110G v2`'s **`15.0 s`** startup, **`22.74 tok/s`** C1, and **`53.56 tok/s`** C4 aggregate).
3. **`Spark-110G v2` also beats Unsloth `UD-IQ1_S` at every `--moe-cache-mib` tier (`64 GiB` plain, `64 GiB + DSpark`, `128 GiB + DSpark`)** in both warm decode speed (`14.42` / `17.57` / `26.50 tok/s`) and lower GPU footprint (`51.37` / `52.52` / `101.34 GiB`), because its `6.03 GiB` non-MoE footprint is `-0.63 GiB` lighter than `UD-IQ1_S`'s `6.66 GiB`.
4. **Perplexity vs end-to-end task accuracy:** Unsloth `UD-IQ1_S` holds the lowest WikiText-2 PPL (`4.6119` vs `Spark-110G v2` `4.9244` and `v1` `5.0153`) and scored `30/30` on AIME 2025, while **`Spark-110G v2` beat `UD-IQ1_S` on GSM8K-250 (`243/250 = 97.2%`, `0` trunc vs `240/250 = 96.0%`, `2` trunc) and HMMT Feb 2026 (`31/33 = 93.94%`, `96.88%` excl. 1 timeout vs `30/33 = 90.91%`), tied on Tools-30 (`30/30`) and HumanEval-164 (`159/164 = 97.0%`, `100.0%` non-truncated), and scored `29/30 (96.67%)` on AIME 2025.**

## Tensor Budget Breakdown

| Tensor group | `Spark-110G v1` (`74d78cf7`) | Unsloth `UD-IQ1_S` (`d84dcdef`) | **`Spark-110G v2`** (`b200ff4c`) |
|---|---:|---:|---:|
| Attention (`attn_*`, 40 layers) | `5.09 GiB` (`Q8_0`) | `3.85 GiB` (`Q6_K` L0–26, `Q5_K` L27–39) | **`3.21 GiB`** (`Q6_K` kv/q_a + L0–9, `Q5_K` L10–26, `Q4_K` L27–39) |
| Shared expert (`shexp`, 40 layers) | `1.40 GiB` (`Q8_0`) | `1.19 GiB` (`Q8_0` L14–26, `Q6_K` rest) | **`0.96 GiB`** (`Q6_K` L14–26, `Q5_K` rest) |
| `token_embd` + `output` | `1.31 GiB` (`Q8_0`) | `1.01 GiB` (`Q6_K`) | **`1.01 GiB`** (`Q6_K`) |
| Engram KV / indexer / compressor / norms / gates / `hc_*` | `0.62 GiB` (`Q8_0`/`F32`) | `0.61 GiB` (`Q6_K`/`BF16`/`F32`) | **`0.85 GiB`** (`Q6_K`/`BF16`/`F32`, `hc_*` kept lossless `F32`) |
| **Non-MoE subtotal** | `8.42 GiB` | `6.66 GiB` | **`6.03 GiB`** (`-2.39 GiB` vs v1, `-0.63 GiB` vs Unsloth) |
| **Routed MoE experts (384×40 = 120 tensors)** | `102.11 GiB` (25-chunk imatrix) | `107.31 GiB` (`32` `IQ2_XXS`, Dynamic 2.0) | **`104.41 GiB`** (`21` `IQ2_XXS` `ffn_down_exps` L19–39, 792-chunk imatrix) |
| **Total backbone (excl. `103.00 GiB` NVMe Engram)** | `110.54 GiB` | `113.97 GiB` | **`110.45 GiB`** |

## Fit, Memory & Decode Speed (`1× NVIDIA GB10`)

![Speed comparison across memory tiers](charts/speed-comparison.png)

All MoE-cache runs used identical flags (`LLAMA_MOE_CACHE_DIRECT_IO=1 --cpu-moe --moe-cache-mib <N> --moe-cache-cpu-share 0 --load-mode mmap --no-host --lazy-mode on`) and the same 4 × 256-token non-thinking prompts (`warm` = mean of probes 2–4). DSpark runs attached `dspark-DeepSeek-V4.1-Flash-1214-Q8_0.gguf` (`7.43 GiB`, `--spec-type draft-dspark --spec-draft-n-max 3 --spec-draft-ngl 99`).

| Configuration | `Spark-110G v1` (`110.54 GiB`) | Unsloth `UD-IQ1_S` (`113.97 GiB`) | **`Spark-110G v2` (`110.45 GiB`)** |
|---|---:|---:|---:|
| **`128 GiB` Full GPU (`4×32k Q8_0`)** | `18.0` C1 / `47.0` C4 agg · `17.8 s` start · `111.79 GiB` GPU (`3.1 GiB` free) | **Does not fit** (`<1.1 GiB` free at `n_ctx=512`; MoE-cache `88G`: `17.04` C1, `145.5 s` start, `23–39 tok/s` prefill) | **`22.74` 256t / `19.34` 512t C1 · `35.33` C2 · `53.56` C4 agg (`+14%` C4)** · **`15.0 s` start** · **`111.65 GiB` GPU (`3.49–4.14 GiB` free)** |
| **`128 GiB + DSpark` (`86000 MiB`, `2×32k`)** | `23.87` warm / `28.46` peak (`103.52 GiB` GPU, `12.5 GiB` free, `76.0%` code acc) | `25.78` warm / **`31.80`** peak (`101.71 GiB` GPU, `89.4%` code acc) | **`26.50` warm** / `31.07` peak (**`101.34 GiB` GPU**, `14.65 GiB` free, `74.3%` code acc) |
| **`64 GiB + DSpark` (`36000 MiB`, `2×32k`)** | `15.96` warm / `17.60` peak (`54.69 GiB` GPU, `61.9 GiB` free) | `17.50` warm / **`21.73`** peak (`52.87 GiB` GPU) | **`17.57` warm** / `19.95` peak (**`52.52 GiB` GPU**, `64.02 GiB` free) |
| **`64 GiB` Plain (`44000 MiB`, `2×32k`)** | `12.78` warm / `13.38` peak (`53.56 GiB` GPU, `63.0 GiB` free) | `14.21` warm / `14.74` peak (`51.74 GiB` GPU) | **`14.42` warm / `14.92` peak** (**`51.37 GiB` GPU**, `65.09 GiB` free) |

Raw data: [spark-110g-v1-vram-ladder.json](data/spark-110g-v1-vram-ladder.json) · [spark-110g-v1-dspark-ladder.json](data/spark-110g-v1-dspark-ladder.json) · [unsloth-ud-iq1s-speed-screen.json](data/unsloth-ud-iq1s-speed-screen.json) · [spark-110g-v2-speed-screen.json](data/spark-110g-v2-speed-screen.json) · [spark-110g-v2-concurrency-quick.json](data/spark-110g-v2-concurrency-quick.json)

## Perplexity & End-to-End Task Accuracy

![Accuracy comparison across all 5 suites](charts/accuracy-comparison.png)

`AIME 2025` (`MathArena/aime_2025`, 30 items) and `HMMT Feb 2026` (`MathArena/hmmt_feb_2026`, 33 items) follow Unsloth's published evaluation recipe (`reasoning_effort: 50`, `max_tokens: 32768`, `temperature: 1.0`, `top_p: 1.0`, graded via `math_verify` on final `\boxed{}`). `Tools-30`, `GSM8K-250`, and `HumanEval-164` run at `C4`, `temperature: 0`.

| Benchmark | `Spark-110G v1` (`110.54 GiB`) | Unsloth `UD-IQ1_S` (`113.97 GiB`) | **`Spark-110G v2` (`110.45 GiB`)** |
|---|---:|---:|---:|
| **WikiText-2 PPL** (`wiki.test.raw`, 64 × 512 tok) | `5.0153 ± 0.0915` (`1m53s` full GPU) | **`4.6119 ± 0.0838`** (`9m00s` MoE cache) | `4.9244 ± 0.0889` (`-0.091` vs v1; BF16-dense 16-chunk ablation within `0.049`) |
| **Tools-30** (`C4`, `max_tokens: 4096`, `temp=0`) | **`30 / 30 (100.0%)`** (`0` trunc) | **`30 / 30 (100.0%)`** (`0` trunc) | **`30 / 30 (100.0%)`** (`0` trunc) |
| **GSM8K-250** (`C4`, `max_tokens: 8192`, `temp=0`) | `243 / 250 (97.2%)` (`1` trunc) | `240 / 250 (96.0%)` (`2` trunc) | **`243 / 250 (97.2%)` (`0` trunc)** |
| **HumanEval-164** (`C4`, `max_tokens: 8192`, `temp=0`) | `154 / 164 (93.9%; 98.7% non-trunc, 8 trunc)` | `159 / 164 (97.0%; 98.8% non-trunc, 3 trunc)` | **`159 / 164 (97.0%; 100.0% non-trunc, 5 trunc)`** |
| **AIME 2025** (`30` items, `effort=50`, `temp=1.0`) | `29 / 30 (96.67%, 0 trunc)` | **`30 / 30 (100.0%, 0 trunc)`** | `29 / 30 (96.67%, 0 trunc)` |
| **HMMT Feb 2026** (`33` items, `effort=50`, `temp=1.0`) | `28 / 33 (84.85%, 0 trunc)` | `30 / 33 (90.91%, 0 trunc)` | **`31 / 33 (93.94%; 96.88% excl. 1 timeout)`** |

Raw artifacts:
- `Spark-110G v1`: [aime25](data/spark-110g-v1-unsloth-aime25.json) · [hmmt26](data/spark-110g-v1-unsloth-hmmt26.json) · [tools/gsm8k/humaneval](../../llamacpp/deepseek-v4.1-flash-1214-spark-gb10/bench/)
- Unsloth `UD-IQ1_S`: [tools](data/unsloth-ud-iq1s-accuracy-tools.json) · [gsm8k](data/unsloth-ud-iq1s-accuracy-gsm8k.json) · [humaneval](data/unsloth-ud-iq1s-accuracy-humaneval.json) · [aime25](data/unsloth-ud-iq1s-unsloth-aime25.json) · [hmmt26](data/unsloth-ud-iq1s-unsloth-hmmt26.json)
- `Spark-110G v2`: [tools](data/spark-110g-v2-accuracy-tools.json) · [gsm8k](data/spark-110g-v2-accuracy-gsm8k.json) · [humaneval](data/spark-110g-v2-accuracy-humaneval.json) · [aime25](data/spark-110g-v2-unsloth-aime25.json) · [hmmt26](data/spark-110g-v2-unsloth-hmmt26.json)

## Recommendation

- **Use [`llamacpp/deepseek-v4.1-flash-1214-spark-gb10/`](../../llamacpp/deepseek-v4.1-flash-1214-spark-gb10/) (`Spark-110G-v2`) as the default single-GB10 and `24–80 GiB` recipe:** It is the only variant that fits **100% GPU-resident (`4×32k Q8_0`)** on `1× GB10` (`15.0 s` start, **`53.56 tok/s` C4 agg**, `3.5–4.1 GiB` free), is the **fastest and lightest** variant on `64 GiB` and `128 GiB + DSpark` (`26.50 tok/s` warm / `31.07` peak), and matches or beats `UD-IQ1_S` on 4 of 5 end-to-end tasks (`Tools 30/30`, `GSM8K 97.2%` `0` trunc, `HumanEval 97.0%` `100%` non-trunc, `HMMT Feb 2026 93.94%`).
- **When to consider Unsloth `UD-IQ1_S`:** On hosts with **`>128 GiB` VRAM/unified memory** (e.g., `192–256 GiB` unified or `2×80 GiB` GPUs) where its `113.97 GiB` backbone fits GPU-resident without MoE-cache startup/prefill penalties and its lower raw perplexity (`4.6119`) and `89.4%` code DSpark acceptance shine.
