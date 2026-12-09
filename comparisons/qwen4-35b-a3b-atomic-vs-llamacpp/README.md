# Qwen4-35B-A3B: Atomic Engine `v0.1.66-r5` vs. `llama.cpp` (+MTP)

[Summary card (dark)](bench/summary/summary-wide-dark.png) · [(light)](bench/summary/summary-wide.png) · [All Qwen4 recipes](../qwen4-35b-a3b/) · [Part 1 JSON (`UD-IQ1_S`/`UD-IQ2_S`)](bench/part1_iq1s_iq2s.json) · [Part 2 JSON (`AD-IQ3_S`)](bench/part2_adiq3s.json) · [Accuracy JSON](bench/part3_accuracy.json) · [GB10 MTP JSON](bench/gb10_iq4xs_mtp.json)

![Qwen4-35B-A3B: Atomic Engine r5 vs. llama.cpp (+MTP)](bench/summary/summary-wide-dark.png)

Head-to-head measurement on the **exact same GPU** (RTX 4090 Laptop 16 GB, x86_64, CUDA 13.5, 61 GiB RAM) with hard external CUDA VRAM caps for the **8 GiB** (`7.28–7.34 GiB` free) and **12 GiB** (`11.28–11.34 GiB` free) tiers, plus a **24 GiB / GB10** `UD-IQ4_XS` MTP sweep.

## Bottom line

1. **8 GiB single-stream: Atomic Engine genuinely wins.** When weights overflow VRAM, Atomic Engine's per-expert hot cache (`2,176–5,398 / 10,496` hottest individual experts in VRAM across all 40 layers) outperforms `llama.cpp`'s layer-level `--n-cpu-moe` offload by **3×–5×** on single-stream decode: **95.1 tok/s** diverse C1 (**101.6** cold / **136.8** warm Tetris, **107.8** at 27.7k context) on `AD-IQ3_S`, and **109.2 tok/s** diverse C1 (**111.3** cold / **184.7** warm) on `UD-IQ1_S`.
2. **12 GiB & 16 GiB C1: fitting `UD-IQ1_S` in VRAM + enabling `llama.cpp` MTP (`n=2`) closes the gap and beats Atomic `AD-IQ3_S`.** Adding `--spec-type draft-mtp --spec-draft-n-max 2` lifts `llama.cpp` `UD-IQ1_S` from `108–118` to **157.9–183.0 tok/s** on Tetris and **141.6–162.2 tok/s** on diverse thinking-on C1 — faster than Atomic Engine on `AD-IQ3_S` (**120.2** at 12 GiB, **153.2** at 16 GiB) and faster than Atomic `UD-IQ1_S` at 12 GiB 9.7k–19.6k context (**147.5–154.4** vs **125.4–142.5 tok/s**).
3. **Multi-stream concurrency (`C4`–`C8`): `llama.cpp` delivers 1.6×–2.0× higher throughput.** Atomic Engine hard-rejects `--batch > 1` on Qwen4 (`ERR Qwen4 supports one sequence, one GPU and the embedded draft only`) and queues requests FIFO at **169.4 tok/s** aggregate (16 GiB, `24.2 s` wall for 8×512t). `llama.cpp` `8×32k` reaches **274.7 tok/s** with MTP (`14.9 s` wall) and **344.6 tok/s** without MTP (`11.9 s` wall — **2.0× faster**).
4. **Accuracy (measured, not assumed):** on the pinned 250-question GSM8K + 30 tool-call suite (`temperature: 0`, `max_tokens: 2048`), both engines hold up well — and `llama.cpp` + MTP on `UD-IQ1_S` scored highest (**246/250 = 98.4% GSM8K, 29/30 tools**, finished in **257 s** at C8) versus Atomic Engine `v0.1.66-r5` on `UD-IQ1_S` (**245/250 = 98.0%, 29/30**, **413 s**) and `AD-IQ3_S` at 8 GiB (**242/250 = 96.8%, 28/30**, **709 s**).
5. **24 GiB / GB10 (`UD-IQ4_XS` 8×16k):** Atomic publishes no Linux `aarch64` release asset; adding `--spec-type draft-mtp --spec-draft-n-max 2` to [llamacpp/qwen4-35b-a3b-iq4xs-24gib](../../llamacpp/qwen4-35b-a3b-iq4xs-24gib/) lifts C1 **58.5 → 91.4 tok/s (+56%, 107.5 Tetris +79%)**, 13.8k context **55.1 → 90.6 (+64%)**, and C8 **190.8 → 210.9 (+11%)** for **+1.13 GiB** VRAM (`22.07 GiB` peak).

---

## 1. Single-stream comparison across 8, 12, and 16 GiB (RTX 4090 Laptop 16 GB)

All runs used `context = 32768`, `temperature = 0`, 512 output tokens. **Tetris** uses thinking off (matching Atomic's published coding prompt); **Diverse C1** is the median of 4 distinct prompts (coding, systems, math, Rust parsing) with thinking on.

| Tier | Engine & config | Quant | Peak VRAM | Tetris cold / warm (tok/s) | **Diverse C1 (tok/s)** | 8k–9.7k ctx tg (tok/s) | 16k–19.6k ctx tg (tok/s) |
|---|---|---|---:|---:|---:|---:|---:|
| **8 GiB** (`7.3 GiB` free) | `llama.cpp` default (`--fit` on, no MTP) | `AD-IQ3_S` | 6.34 GiB | 17.7 / 18.0 | 17.8 | — | — |
| **8 GiB** | `llama.cpp` default + MTP `n=2` | `AD-IQ3_S` | 6.40 GiB | 22.8 / 23.5 | 19.8 | — | — |
| **8 GiB** | `llama.cpp` tuned (`ncmoe=34`, Q8 KV, MTP `n=2`) | `AD-IQ3_S` | 6.48 GiB | 22.0 / 21.7 | 20.2 | 23.0 | 24.0 |
| **8 GiB** | `llama.cpp` prev (`ncmoe=16`, Q8 KV, no MTP) | `UD-IQ1_S` | 6.81 GiB | 33.5 / 32.4 | 35.6 | 37.4 | 37.6 |
| **8 GiB** | `llama.cpp` + MTP `n=2` (`ncmoe=20`, Q8 KV) | `UD-IQ1_S` | 6.92 GiB | 44.7 / 45.0 | 38.8 | 37.5 | 30.8 |
| **8 GiB** | **Atomic Engine `v0.1.66-r5`** (`2,176/10,496` exp VRAM) | `AD-IQ3_S` | 7.05 GiB | 101.6 / 136.8 | **95.1** | **106.7** | **109.9** (27.7k: 107.8) |
| **8 GiB** | **Atomic Engine `v0.1.66-r5`** (`5,398/10,496` exp VRAM) | `UD-IQ1_S` | 7.06 GiB | **111.3 / 184.7** | **109.2** | 65.6 | 104.6 |
| **12 GiB** (`11.3 GiB` free) | `llama.cpp` default (no MTP) | `AD-IQ3_S` | 10.40 GiB | 28.9 / 28.5 | 28.0 | — | — |
| **12 GiB** | `llama.cpp` tuned (`ncmoe=21`, Q8 KV, MTP `n=2`) | `AD-IQ3_S` | 11.06 GiB | 37.5 / 33.0 | 35.0 | 41.8 | 44.0 |
| **12 GiB** | `llama.cpp` prev (`1×32k`, Q8 KV, no MTP) | `UD-IQ1_S` | 9.37 GiB | 114.1 / 118.3 | 117.7 | 110.6 | 109.6 |
| **12 GiB** | **`llama.cpp` + MTP `n=2`** (`1×32k`, Q8 KV, all GPU) | `UD-IQ1_S` | **10.12 GiB** | 157.9 / 171.0 | **141.6** | **147.5** | **154.4** |
| **12 GiB** | Atomic Engine `v0.1.66-r5` (`4,974/10,496` exp VRAM) | `AD-IQ3_S` | 11.00 GiB | 144.3 / 205.7 | 120.2 | 121.3 | 123.7 (27.7k: 135.8) |
| **12 GiB** | Atomic Engine `v0.1.66-r5` (`10,496/10,496` exp VRAM) | `UD-IQ1_S` | 10.97 GiB | **208.0 / 229.7** | **159.6** | 125.4 | 142.5 |
| **16 GiB** (full card) | `llama.cpp` tuned (`ncmoe=11`, Q8 KV, MTP `n=2`) | `AD-IQ3_S` | 14.53 GiB | 67.8 / 67.8 | 52.9 | 54.7 | 52.7 |
| **16 GiB** | `llama.cpp` prev (`8×32k`, Q8 KV, no MTP) | `UD-IQ1_S` | 13.19 GiB | 108.3 / 116.4 | 116.0 | 103.1 | 105.9 |
| **16 GiB** | **`llama.cpp` + MTP `n=2`** (`1×32k`, Q8 KV, all GPU) | `UD-IQ2_S` | 14.11 GiB | 149.4 / 171.3 | 128.7 | 148.7 | 145.7 |
| **16 GiB** | **`llama.cpp` + MTP `n=2`** (`8×32k`, Q8 KV, all GPU) | `UD-IQ1_S` | 14.70 GiB | 176.2 / 183.0 | **162.2** | **163.6** | **155.9** |
| **16 GiB** | Atomic Engine `v0.1.66-r5` (`7,903/10,496` exp VRAM) | `AD-IQ3_S` | 15.25 GiB | 156.1 / 196.5 | 153.2 | 147.8 | 148.1 (27.7k: 158.7) |
| **16 GiB** | Atomic Engine `v0.1.66-r5` (`10,496/10,496` exp VRAM) | `UD-IQ1_S` | 11.16 GiB | **229.3 / 240.0** | **185.2** | **171.2** | **179.5** |

*Notes:*
- Atomic Engine `v0.1.66-r5` enables **BasinKV INT8/QSA** (sparse attention, 2,048 resident rows), **Horizon selective prefill**, **adaptive MTP window up to 4**, **n-gram lookup (`lookup=8`)**, and **131k draft vocabulary** by default. `llama.cpp` runs full exact FlashAttention (`q8_0` KV) and fixed `n-max=2` MTP without n-gram lookup.
- On **8 GiB**, adding MTP to `llama.cpp` (`UD-IQ1_S`) trades 4 extra CPU MoE layers (`ncmoe=16 → 20`) for MTP buffers, improving predictable coding (`33.5 → 44.7 tok/s`) but slowing long context (`37.6 → 30.8 tok/s` at 19.6k) and C4 (`37.3 → 31.5`). Keep `ncmoe=16` without MTP for 8 GiB `llama.cpp` general use.

---

## 2. Concurrency scaling (`C1`–`C8`, 512 output tokens, thinking on, distinct prompts)

Attempting `strata-poly --batch 8` on Qwen4 exits immediately:

```text
ERR Qwen4 supports one sequence, one GPU and the embedded draft only
```

Under concurrent load (8 parallel coding/reasoning requests, 16 GiB card, `UD-IQ1_S`), Atomic queues requests FIFO while `llama.cpp` batches all 8 streams simultaneously:

| Engine & config (16 GiB, `UD-IQ1_S`) | C1 agg (tok/s) | C2 agg (tok/s) | C4 agg (tok/s) | **C8 agg (tok/s)** | C8 wall time (8×512t) | Peak VRAM |
|---|---:|---:|---:|---:|---:|---:|
| **`llama.cpp` `8×32k` (no MTP)** | 107.6 | 182.7 | **251.1** | **344.6** | **11.9 s** | 13.19 GiB |
| **`llama.cpp` `8×32k` (+MTP `n=2`)** | 128.1 | **198.2** | 222.1 | 274.7 | 14.9 s | 14.70 GiB |
| **Atomic Engine `v0.1.66-r5` (FIFO)** | **162.6** | — | 161.8 | 169.4 | 24.2 s | 11.16 GiB |

At **12 GiB**, our existing [12 GiB `llama.cpp` `8×16k` recipe](../../llamacpp/qwen4-35b-a3b-iq1s-12gib/) reaches **350.2 tok/s** at C8 (`11.20 GiB` VRAM), versus Atomic's single-sequence ceiling of **132.5 tok/s** at C4 (`10.97 GiB` VRAM).

---

## 3. Accuracy: pinned GSM8K (250) + Tool calls (30)

Scored with the repo's pinned [`b18.py`](../qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) harness (`temperature: 0`, `max_tokens: 2048`, thinking on, 0 HTTP errors and 0 markup leaks across all runs):

| Engine & config | Quant | Tier | Eval concurrency | **GSM8K (250)** | **Tool calls (30)** | GSM8K wall time |
|---|---|---|---:|---:|---:|---:|
| **`llama.cpp` + MTP `n=2` (`8×32k`, Q8 KV)** | `UD-IQ1_S` | 16 GiB | C8 | **246/250 (98.4%)** | **29/30** | **256.9 s** |
| `llama.cpp` prev (`8×16k`, Q8 KV, no MTP)* | `UD-IQ1_S` | 12–16 GiB | C8 | 243/250 (97.2%) | 29/30 | — |
| **Atomic Engine `v0.1.66-r5`** | `UD-IQ1_S` | 16 GiB | C1 | 245/250 (98.0%) | **29/30** | 413.1 s |
| **Atomic Engine `v0.1.66-r5`** | `AD-IQ3_S` | 8 GiB cap | C1 | 242/250 (96.8%) | 28/30 | 708.7 s |

\* Previously recorded in [comparisons/qwen4-35b-a3b-llamacpp](../qwen4-35b-a3b-llamacpp/). All `UD-IQ1_S` runs missed only `schedule_meeting`; Atomic `AD-IQ3_S` at 8 GiB missed `schedule_meeting` and `translate_text`. Notice that `UD-IQ1_S` (`19.8 GiB`) matched or outperformed the larger `AD-IQ3_S` (`28.3 GiB`) on both GSM8K and tool calls in this suite, and `llama.cpp` + MTP `n=2` finished the 250-question evaluation **1.61× faster** than Atomic on the exact same `UD-IQ1_S` file thanks to C8 batching.

---

## 4. 24 GiB / GB10 MTP sweep (`UD-IQ4_XS`, `8×16k`, `q8_0` KV)

Atomic Engine publishes Linux `x86_64` CUDA 13, Windows `x64`, and macOS `arm64` releases, with no Linux `aarch64` (GB10) asset. On a memory-bandwidth-bound NVIDIA GB10 (`llama.cpp 1.1.0+74e7f44`, `UD-IQ4_XS`, exact flags of [llamacpp/qwen4-35b-a3b-iq4xs-24gib/deployment.yaml](../../llamacpp/qwen4-35b-a3b-iq4xs-24gib/deployment.yaml)), `--spec-type draft-mtp --spec-draft-n-max 2` improves **every** concurrency level:

| Config (`UD-IQ4_XS`, `8×16k`, GB10) | GPU VRAM (`nvidia-smi`) | Tetris C1 (think=off) | C1 / C2 / C4 / **C8** agg (tok/s) | 13.8k ctx decode / prefill | Pos acceptance (mean len) |
|---|---:|---:|---|---:|---|
| **`baseline` (no MTP)** | 20.93 GiB | 60.1 / 60.7 | 58.5 / 96.7 / 137.9 / 190.8 | 55.1 / 2,214 | — (1.00) |
| **`mtp n=1`** | 22.05 GiB (+1.12) | 87.8 / 88.0 | 76.3 / 116.3 / 169.3 / **211.3** | — | 85.1% (1.85) |
| **`mtp n=2` (recommended)** | **22.07 GiB (+1.13)** | 107.5 / 108.1 | **91.4** / **127.4** / **173.5** / **210.9** | **90.6** / 2,010 | 82.5%, 65.5% (2.48) |
| **`mtp n=3`** | 22.08 GiB (+1.14) | **117.7 / 117.8** | 86.8 / 123.8 / 172.4 / 194.8 | — | 81.2%, 62.8%, 49.0% (2.93) |

The `+1.13 GiB` VRAM cost breaks down as `+566.4 MiB` for `blk.40` MTP weights, `+320.0 MiB` draft KV (`8×16k`), `+166.4 MiB` draft compute, and `+40.3 MiB` recurrent state — still fitting inside the 24 GiB tier (`22.07 GiB` peak).

## Hardware and versions

- **Discrete GPU host:** NVIDIA GeForce RTX 4090 Laptop GPU 16 GB, 61 GiB RAM, x86_64, Ubuntu 26.04.1, driver 620.70.10, CUDA 13.5. External `cudaMalloc(8192 MiB)` / `cudaMalloc(4096 MiB)` pins enforced `7.28–7.34 GiB` (8 GiB tier) and `11.28–11.34 GiB` (12 GiB tier) free VRAM before launch.
- **GB10 host:** NVIDIA GB10 128 GB unified memory, aarch64, Ubuntu 24.04.5, driver 580.173.02, CUDA 13.0.
- **Engines:** `llama.cpp` `1.1.1-dev+8b8662c` (x86_64) / `1.1.0+74e7f44` (aarch64); Atomic Engine `atomic-v0.1.66-r5` (`strata-poly` Linux x86_64 CUDA 13 + `serve/server.py`, GGUF-extracted tokenizer).
- **Models:** `unsloth/Qwen4-35B-A3B-GGUF` (`UD-IQ1_S`, `UD-IQ2_S`, `UD-IQ4_XS` at `400b9113`); `AtomicChat/Qwen4-35B-A3B-GGUF` (`AD-IQ3_S`, 2 shards, 28.32 GiB).
