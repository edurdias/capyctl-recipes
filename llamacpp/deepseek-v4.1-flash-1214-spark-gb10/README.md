# DeepSeek-V4.1-Flash-1214 Spark-110G on llama.cpp 1.1.1-dev (1× NVIDIA GB10 + 16–80 GiB Tiers)

Single-node deployment of **DeepSeek-V4.1-Flash-1214** (`763.2B` full model: `551.9B` sparse MoE backbone with `40` transformer blocks, `384` routed experts / `6` active + `1` shared expert, and `196.6B` Engram n-gram lookup tables at layers 1 and 14; `1M` native context, parallel tool calling, MIT License) using built-in **`engine: llamacpp`** (`llama.cpp 1.1.1-dev`, commit `0da2b84`) on **CapyCTL `0.4.0+`** — no `custom_engine` manifest and no wrapper scripts.

![DeepSeek-V4.1-Flash-1214 Spark-110G summary card](card.png)

Serves **`capyctl/DeepSeek-V4.1-Flash-1214-GGUF`** **`Spark-110G-v2`** (`110.45 GiB` / `118,591,565,120` bytes backbone across 8 shards: quantized `Q6_K`/`Q5_K`/`Q4_K` non-MoE dense, attention, shared-expert, `token_embd`, `output`, and Engram-KV tensors [`6.03 GiB`, `-2.39 GiB` lighter than v1 and `-0.63 GiB` lighter than Unsloth `UD-IQ1_S`] + lossless `F32` norms/routers/gates/hyper-connection matrices + `BF16` indexer/compressor + `104.41 GiB` routed MoE experts [`IQ2_XXS` across `ffn_down_exps` layers `19..39`, `IQ1_S` on remaining routed tensors, calibrated with the 792-chunk MIT `imatrix_unsloth.gguf_file`, preserving all 384 experts] + `103.00 GiB` / `110,595,290,592` bytes standalone `IQ4_NL` Engram table = `213.45 GiB` across 9 pinned GGUF files):

- **Primary `128 GiB` GB10 profile ([`deployment.yaml`](deployment.yaml)):** All `40` transformer blocks + output layer resident on GPU (`110.45 GiB`), **`4` streams × `32k`** (`131,072` total KV tokens, `Q8_0` KV), `103.00 GiB` Engram attached natively via `engine_config.llamacpp.ple_file` (`--ple`) and streamed on demand from NVMe (`--lazy-mode on`). **`Spark-110G-v2`** measured **`22.74 tok/s`** warm C1 (`256`-tok probes) / **`19.34` C1 / `35.33` C2 / `53.56 tok/s` C4 aggregate** (`512`-tok probes, `+14.0%` C4 over v1), **`15.0 s`** warm start, **`111.65 GiB`** GPU process memory (`3.49–4.14 GiB` RAM free). Full `capyctl-bench 0.3.1` `0.5k–30k` sweep (`18.0–17.7 tok/s`, `47.0 tok/s` C4, `119.370 GiB` max unified) and 6-point serving contract in `bench/` were recorded on `Spark-110G` v1 (`74d78cf7`).
- **Interactive `128 GiB` + DSpark profile ([`deployment-128gib-dspark.yaml`](deployment-128gib-dspark.yaml)):** Adds the official `7.43 GiB` `dspark-DeepSeek-V4.1-Flash-1214-Q8_0.gguf` drafter (`k=3`) via native `model.draft` + bounded `--moe-cache-mib 86000` (`2×32k Q8_0`), delivering **`26.50 tok/s` warm C1** (peak **`31.07 tok/s`** on code) in `101.34 GiB` GPU / `107.42 GiB` unified memory (`14.65 GiB` RAM free).
- **Smaller-node & co-resident profiles (`16–80 GiB`):** Bounded GPU MoE LRU caching (`--cpu-moe --moe-cache-mib <N> --moe-cache-cpu-share 0 --no-host --load-mode mmap --lazy-mode on` + `LLAMA_MOE_CACHE_DIRECT_IO=1`) scales the exact same checkpoint down to **`64 GiB`** (`17.57 tok/s` with DSpark / `14.42 tok/s` plain, `51.4–52.5 GiB` GPU), **`48 GiB`** (`13.05 tok/s` v1 w/ DSpark), **`32 GiB`** (`8.65 tok/s` v1 plain), **`24 GiB`** (`7.22 tok/s` v1 plain), and **`16 GiB`** ([`deployment-16gib.yaml`](deployment-16gib.yaml), **`7.67 tok/s` warm / `7.94 tok/s` peak**, `1×32k Q8_0`, `14.04 GiB` GPU).

## Exact Pins & Hardware

| Field | Value |
|---|---|
| CapyCTL | `0.4.0+` (built-in `engine: llamacpp` with native `llamacpp.ple_file`, `--lazy-mode on` disk-table sizing, bounded `--cpu-moe --moe-cache-mib --no-host` sizing, and `model.draft`) |
| Engine | `llama.cpp 1.1.1-dev` (commit `0da2b84`, CUDA `13.0`, SM121a) |
| Checkpoint | `capyctl/DeepSeek-V4.1-Flash-1214-GGUF` @ `b200ff4cdd20ddc6fd1772c8b61d3b027dfacc5f` (`Spark-110G-v2` 8 backbone shards `110.45 GiB` + `DeepSeek-V4.1-Flash-1214-Engram-IQ4_NL.gguf` `103.00 GiB`; `bench/` sweep recorded on v1 @ `74d78cf7f12c135fc323bbf94360bf5ae1657b5a`, quantized from `deepseek-ai/DeepSeek-V4.1-Flash-1214` @ `1589ebaad349c28fa53ee02584ff0b48c1728522`, MIT License) |
| Optional DSpark drafter | `unsloth/DeepSeek-V4.1-Flash-1214-GGUF` @ `d84dcdef7b153330554f89c54070152486b12b8f`, file `dspark-DeepSeek-V4.1-Flash-1214-Q8_0.gguf` (`7.43 GiB` / `7,976,914,912` bytes, MIT License) |
| Hardware | One NVIDIA GB10 unified-memory host (`121.7 GiB` usable unified memory, driver `580.173.02`, CUDA `13.0`) |
| Context & concurrency | Primary: `32,768` tokens/slot × `4` slots (`131,072` total tokens, `--no-kv-unified`, `Q8_0` KV cache, `--flash-attn on`, prefix caching enabled) |
| Loading & Engram | Primary: `--load-mode dio --lazy-mode on --fit off --cache-ram 0 --ple <checkpoint>/DeepSeek-V4.1-Flash-1214-Engram-IQ4_NL.gguf` (rendered by CapyCTL from `llamacpp.ple_file`) |
| Tool & reasoning flags | `--jinja --reasoning-format auto` |
| Measured | `2026-12-15` (full qualification on CapyCTL `0.3.2` + native `engine: llamacpp` live verification on CapyCTL `0.4.0`) |

Recommended client-side sampling defaults (omitted from `extra_args` so callers can override per request): `temperature: 1.0`, `top_p: 1.0` per the upstream model card for general chat/agentic reasoning; `temperature: 0` for deterministic tool calling, math, and coding verification.

## Prerequisites & Quickstart

1. Build stock `llama-server` from `llama.cpp` (commit `0da2b84` or newer) with CUDA enabled (`-DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=121`) and register it as the built-in `llamacpp` engine (include `--approve-env LLAMA_MOE_CACHE_DIRECT_IO` if using any MoE-cache / DSpark companion profile):

```bash
capyctl engine add /path/to/llama.cpp/build/bin/llama-server \
  --approve-env LLAMA_MOE_CACHE_DIRECT_IO
```

2. Start CapyCTL `0.4.0+` standalone (for the primary `128 GiB` GPU-resident profile, allow at least `116GiB` managed unified memory and `free_reserve: 2GiB`):

```bash
capyctl start standalone \
  --set host.resource_policy.memory.system.managed_limit=116GiB \
  --set host.resource_policy.memory.system.free_reserve=2GiB
```

3. Deploy (downloads and SHA-256 verifies all 9 pinned GGUF shards, `213.54 GiB` total on NVMe, on first start):

```bash
# Primary 128 GiB 100% GPU-resident (4x32k, 47.0 tok/s C4 agg)
capyctl deploy model --file llamacpp/deepseek-v4.1-flash-1214-spark-gb10/deployment.yaml --activate --wait

# Or 128 GiB interactive + DSpark (2x32k, 23.9 tok/s warm C1 / 28.5 peak)
capyctl deploy model --file llamacpp/deepseek-v4.1-flash-1214-spark-gb10/deployment-128gib-dspark.yaml --activate --wait

# Or 64 GiB + DSpark (2x32k, 16.0 tok/s warm C1 / 17.6 peak, 54.7 GiB GPU)
capyctl deploy model --file llamacpp/deepseek-v4.1-flash-1214-spark-gb10/deployment-64gib-dspark.yaml --activate --wait
```

4. Query through the CapyCTL inference listener (API key passed on stdin via `-H @-` so it never appears in process arguments):

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/capyctl/identity/credentials)
curl -sS http://127.0.0.1:8443/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H @- <<EOF -d '{
    "model": "deepseek-v41-flash-1214-spark-gb10",
    "messages": [{"role": "user", "content": "What is 17 * 23? Reply with the number only."}],
    "temperature": 0
  }'
Authorization: Bearer $KEY
EOF
```

## Memory & Startup

- **Native CapyCTL `0.4.0` admission (live-verified on 1× GB10):**
  - Primary [`deployment.yaml`](deployment.yaml) (`resources: {gpu: 112GiB, ram: 1GiB}`): measured, admitted (`Startup 113.0 GiB`), rendered `--ple <checkpoint>/DeepSeek-V4.1-Flash-1214-Engram-IQ4_NL.gguf`, served `/v1/chat/completions`, and stopped cleanly.
  - Companion [`deployment-64gib-dspark.yaml`](deployment-64gib-dspark.yaml) (`resources: {gpu: 58GiB, ram: 1GiB}`): admitted inside `58 GiB` (`Startup 59.0 GiB`), rendered both `--ple` and `--model-draft`, served `/v1/chat/completions`, and stopped cleanly.
- **Max sampled unified system memory (`bench/data.csv`, primary `4×32k` profile, `max(max)` of `MemTotal - MemAvailable` at `0.5 s` interval across all sweep points):** **`119.370 GiB`** (point medians `118.29–119.25 GiB`, raw samples `118.290–119.370 GiB` across `0.5k–30k` context and `C1–C4` concurrency; `103.00 GiB` Engram stays NVMe-resident via `--lazy-mode on`).
- **Operator observations recorded outside `bench/`** (`nvidia-smi`, `free -m`, wall-clock deploy/start timers):
  - **First start from warm local checkpoint store** (including SHA-256 verification of all 9 shards totaling `213.54 GiB`): **`347.99 s`** (`5m48s`).
  - **Warm start-to-ready wall time** (`capyctl start deployment --wait` after clean stop): **`17.84 s`**.
  - **`nvidia-smi` GPU process memory:** **`114,288 MiB`** (`111.61 GiB`) at startup, **`114,464 MiB`** (`111.78 GiB`) after the 6-point serving contract, **`114,468 MiB`** (`111.79 GiB`, `+180 MiB` total over startup) after the full `capyctl-bench` sweep, Tools-30, GSM8K-250, and HumanEval-164 (>2 hours continuous `C4` serving).
  - **`free -m` system memory:** `121,481 MiB` used / `3,128 MiB` (`3.05 GiB`) available at warm startup (`Swap: 545 MiB`), `121,536 MiB` used / `3,073 MiB` available post-bench (`Swap: 1,204 MiB`), `121,108 MiB` used / `3,501 MiB` (`3.42 GiB`) available post-accuracy (`Swap: 1,202 MiB`). DirectIO (`--load-mode dio`) prevents page-cache double-buffering of the `110.54 GiB` backbone during `load_tensors`, and `--fit off` prevents `llama.cpp`'s dry-run memory fitter from over-committing unified RAM at startup.

## Performance (Primary `128 GiB` GPU-Resident Profile)

[Full HTML report](bench/report.html) · [Summary tables](bench/summary.md) · [CSV data](bench/data.csv) · [Full archive (report + contract + accuracy)](bench/report.zip)

### Context Sweep (`capyctl-bench 0.3.1`, `C1`, 3 runs/point, `128` output tokens, `temperature: 0`)

From [bench/results.json](bench/results.json), [bench/summary.md](bench/summary.md), and [bench/data.csv](bench/data.csv):

| Prompt context | Median decode (tok/s) | Prefill (tok/s) | TTFT (s) | TPOT (ms) | Sampled unified memory med / max (GiB) |
|---:|---:|---:|---:|---:|---:|
| 0.5k | 18.0 | 479 | 1.03 | 55.5 | 119.18 / 119.37 |
| 1k | 17.8 | 648 | 1.53 | 56.1 | 119.25 / 119.35 |
| 2k | 17.7 | 415 | 4.84 | 56.5 | 118.86 / 119.17 |
| 4k | 17.6 | 544 | 7.46 | 56.7 | 118.78 / 118.78 |
| 8k | 17.7 | 500 | 16.2 | 56.6 | 118.79 / 118.80 |
| 16k | 17.6 | 491 | 33.0 | 56.7 | 118.80 / 118.83 |
| 24k | 17.7 | 495 | 48.6 | 56.6 | 118.85 / 118.85 |
| 30k | 17.7 | 489 | 61.4 | 56.6 | 118.88 / 118.92 |

![Context decode speed](bench/charts/context-decode_tps.png)

### Concurrency Sweep (`capyctl-bench 0.3.1`, 3 rounds/level, `512` output tokens, `temperature: 0`)

From [bench/results.json](bench/results.json), [bench/summary.md](bench/summary.md), and [bench/data.csv](bench/data.csv):

| Streams | Per-stream decode (tok/s) | Aggregate (tok/s) | TTFT p50 / p95 (s) | TPOT (ms) | Sampled unified memory med / max (GiB) |
|---:|---:|---:|---:|---:|---:|
| 1 | 18.2 | 17.9 | 0.383 / 0.578 | 55.0 | 118.29 / 118.89 |
| 2 | 15.7 | 30.7 | 0.730 / 0.810 | 63.7 | 118.76 / 118.85 |
| **4** | **12.0** | **47.0** | **1.21 / 1.34** | **83.1** | **118.59 / 118.84** |

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving Contract & Quality Gates

### Thinking Contract
- **Can thinking be disabled?** **Yes (`off: true`).** Default requests populate `reasoning_content` and `content` cleanly via `--reasoning-format auto` with zero tag leakage. Passing `chat_template_kwargs: {"enable_thinking": false}` (verified in [bench/contract/deployment.json](bench/contract/deployment.json)) or `"reasoning_effort": "none"` (verified in direct probe: `content: "399"`, `reasoning_len: 0`) disables thinking cleanly. Numeric `"reasoning_effort"` (`1`–`100`) and named levels (`"low"`, `"high"` [default], `"max"`) are also supported by the embedded `1214` template.

### Gate & Benchmark Results

| Check | Result | Source |
|---|---|---|
| Thinking ON (`--reasoning-format auto`) | **PASS** (`391`, `reasoning_len=53`, zero tag leak, `1.294 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Thinking OFF (`enable_thinking: false`) | **PASS** (`399`, `reasoning_len=0`, zero tag leak, `0.359 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Tool calling (`--jinja`) | **PASS** (`finish_reason: "tool_calls"`, `get_weather({"city":"Lisbon","unit":"celsius"})`, `5.097 s`; parallel two-city tool calling also verified in direct probe) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| JSON Schema `response_format` | **PASS** (valid schema-conforming JSON, `2.165 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Prefix cache (2.3k multi-turn) | **PASS** (**`99.48%`** cached, `2,317 / 2,329`, **`10.11×`** TTFT speedup: `3.602 s → 0.356 s`, Turn 3 `0.328 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Long-context needle retrieval (`27,207` tok) | **PASS** (`ORBIT-9481-COBALT`, `41.486 s` TTFT) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| **Tools-30** (`C4`, `max_tokens: 4096`, `temperature: 0`) | **`Spark-110G-v2`:** **30 / 30 (100.0%)** (`0` trunc, `0` err) · v1: **30 / 30 (100.0%)** | [bench/accuracy-tools.json](bench/accuracy-tools.json) (v1) + v2 direct eval (`2026-12-16`) |
| **GSM8K-250** (`C4`, `max_tokens: 8192`, `temperature: 0`) | **`Spark-110G-v2`:** **243 / 250 (97.2%)** (**`0` trunc**, `0` err) · v1: **243 / 250 (97.2%)** (`1` trunc) | [bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json) (v1) + v2 direct eval (`2026-12-16`) |
| **HumanEval-164** (`C4`, `max_tokens: 8192`, `temperature: 0`) | **`Spark-110G-v2`:** **159 / 164 (97.0%; `159/159 = 100.0%` non-truncated**, `5` trunc, `0` err) · v1: 154 / 164 (93.9%) | [bench/accuracy-humaneval.json](bench/accuracy-humaneval.json) (v1) + v2 direct eval (`2026-12-16`) |
| **WikiText-2 Perplexity** (`wiki.test.raw`, 64 × 512 tok, `llama-perplexity`) | **`Spark-110G-v2`:** **`4.9244 ± 0.0889`** · v1: `5.0153 ± 0.0915` | Direct screen (`2026-12-15`) |
| **AIME 2025** (`MathArena/aime_2025`, all 30 items, `reasoning_effort: 50`, `max_tokens: 32768`, `temp=1.0`, `top_p=1.0`) | **`Spark-110G-v2`:** **29 / 30 (96.67%)** (`0` trunc, `0` err) · v1: **29 / 30 (96.67%)** | Direct screen (`2026-12-16`) |
| **HMMT Feb 2026** (`MathArena/hmmt_feb_2026`, all 33 items, `reasoning_effort: 50`, `max_tokens: 32768`, `temp=1.0`, `top_p=1.0`) | **`Spark-110G-v2`:** **31 / 33 (93.94%; `31/32 = 96.88%` excl. 1 timeout)** · v1: 28 / 33 (84.85%) | Direct screen (`2026-12-16`) |

## Smaller-Node VRAM Ladder & DSpark Speculative Decoding (`16 GiB → 128 GiB`)

Every tier below runs the exact same **`Spark-110G`** checkpoint on NVMe using `LLAMA_MOE_CACHE_DIRECT_IO=1 --cpu-moe --moe-cache-mib <N> --moe-cache-cpu-share 0 --load-mode mmap --no-host --lazy-mode on` (direct screen on 1× GB10, 4 × 256-token non-thinking probes; warm C1 mean across probes 2–4; DSpark runs attach `dspark-DeepSeek-V4.1-Flash-1214-Q8_0.gguf`, `7.43 GiB`, with `--spec-type draft-dspark --spec-draft-n-max 3 --spec-draft-ngl 99`).

> [!IMPORTANT]
> **Unified-memory safety rule:** Never combine `--cpu-moe --moe-cache-mib` with `--load-mode dio` on unified memory — `--load-mode dio` pins the full host expert buffer alongside the GPU cache. Always pair `--cpu-moe --moe-cache-mib` with `--load-mode mmap --no-host --lazy-mode on --moe-cache-cpu-share 0` and `LLAMA_MOE_CACHE_DIRECT_IO=1` (enforced by CapyCTL `0.4.0+` sizing).

| Target GPU / Unified Tier | Mode & Companion File | `--moe-cache-mib` | Slots × Ctx (KV) | Startup | GPU Peak | Unified Peak | Warm C1 (tok/s) | Peak C1 (tok/s) | DSpark Gain |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| **16 GiB** (floor) | **Plain Disk** ([`deployment-16gib.yaml`](deployment-16gib.yaml)) | `6000` | `1×32k` (`Q8_0`) | `132.6 s` | `14.04 GiB` | `~16 GiB` anon | **`7.67`** (`6.15` v1) | **`7.94`** | Direct I/O beats RAM+Disk `1.8×–3.9×` |
| **24 GiB** | **Plain** ([`deployment-24gib.yaml`](deployment-24gib.yaml)) | `10000` | `1×32k` (`Q8_0`) | `32.0 s` | `20.25 GiB` | `25.41 GiB` | **`7.22`** | `7.75` | Plain wins (`5.82` w/ DSpark) |
| **32 GiB** | **Plain** ([`deployment-32gib.yaml`](deployment-32gib.yaml)) | `18000` | `2×32k` (`Q8_0`) | `56.8 s` | `28.17 GiB` | `33.19 GiB` | **`8.65`** | `8.96` | Break-even (`8.74` w/ DSpark) |
| **48 GiB** | Plain (screened) | `32000` | `2×32k` (`Q8_0`) | `85.4 s` | `41.85 GiB` | `46.94 GiB` | `10.80` | `11.42` | — |
| **48 GiB** | **+ DSpark** ([`deployment-48gib-dspark.yaml`](deployment-48gib-dspark.yaml)) | `24000` | `2×32k` (`Q8_0`) | `132.9 s` | `42.98 GiB` | `47.99 GiB` | **`13.05`** | **`14.43`** | **`+20.8%`** |
| **64 GiB** | Plain ([`deployment-64gib.yaml`](deployment-64gib.yaml)) | `44000` | `2×32k` (`Q8_0`) | `115.3 s` | `51.37 GiB` | `56.73 GiB` | **`14.42`** (`12.78` v1) | `14.92` | — |
| **64 GiB** | **+ DSpark** ([`deployment-64gib-dspark.yaml`](deployment-64gib-dspark.yaml)) | `36000` | `2×32k` (`Q8_0`) | `90.9 s` | `52.52 GiB` | `57.87 GiB` | **`17.57`** (`15.96` v1) | **`19.95`** | **`+21.8%`** |
| **80 GiB** | Plain (v1 screened) | `66000` | `2×32k` (`Q8_0`) | `157.8 s` | `75.04 GiB` | `80.64 GiB` | `14.14` | `14.78` | — |
| **80 GiB** | **+ DSpark** ([`deployment-80gib-dspark.yaml`](deployment-80gib-dspark.yaml), v1 screened) | `58000` | `2×32k` (`Q8_0`) | `179.2 s` | `76.19 GiB` | `82.04 GiB` | **`21.00`** | **`24.16`** | **`+48.5%`** |
| **128 GiB (1× GB10)** | **Plain 100% GPU** ([`deployment.yaml`](deployment.yaml), `v2` / `v1`) | full GPU | `4×32k` (`Q8_0`) | **`15.0 s`** | `111.65 GiB` | `118.67 GiB` | **`22.74`** (`19.3` 512t / **`53.6` C4**) | `22.89` | Best C4 throughput & startup |
| **128 GiB (1× GB10)** | **+ DSpark** ([`deployment-128gib-dspark.yaml`](deployment-128gib-dspark.yaml)) | `86000` | `2×32k` (`Q8_0`) | `168.9 s` | `101.34 GiB` | `107.42 GiB` | **`26.50`** (`23.87` v1) | **`31.07`** | **`+37%` over 512t C1** (`74.3%` code acc) |

Key takeaways:
- **DSpark crossover:** Below `32 GiB`, dedicating `7.43 GiB` to DSpark starves the MoE GPU cache (`5.82` vs `7.22 tok/s` at `24 GiB`). At `32 GiB` it breaks even (`8.74` vs `8.65`). From **`48 GiB` upward**, DSpark wins decisively (`+20.8%` at `48 GiB`, `+24.9%` at `64 GiB`, `+48.5%` at `80 GiB`, and `+32.6%` at `128 GiB` over 100% GPU-resident plain).

### `16 GiB` Offloading Study: Disk-Only (`O_DIRECT`) vs Host RAM Page-Cache + Disk (`mmap`)

Tested on `1× NVIDIA GB10` (`~49 GiB` free host RAM available alongside other resident workloads, `6000 MiB` GPU MoE cache, `1×32k Q8_0`, `14.04 GiB` GPU peak across all 4 modes, 4 × 256-token non-thinking probes):

| Mode | `LLAMA_MOE_CACHE_DIRECT_IO` | `--moe-cache-cpu-share` | GPU Peak | Startup | Warm Prefill | Warm Decode | Peak Decode |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Disk-only (`O_DIRECT`)** | **`1`** | **`0`** | **`14.04 GiB`** | `132.6 s` | **`14.36 tok/s`** | **`7.67 tok/s`** | **`7.94 tok/s`** |
| RAM page-cache + Disk (100% CPU miss) | `0` | `1.0` | `14.04 GiB` | `93.2 s` | `4.20 tok/s` | `4.33 tok/s` | `4.51 tok/s` |
| RAM page-cache + Disk (50% CPU miss) | `0` | `0.5` | `14.04 GiB` | `88.2 s` | `2.23 tok/s` | `2.94 tok/s` | `3.13 tok/s` |
| RAM page-cache + Disk (GPU upload) | `0` | `0` | `14.03 GiB` | `100.8 s` | `1.27 tok/s` | `1.98 tok/s` | `2.29 tok/s` |

When free host RAM (`~49 GiB`) is smaller than the `104.41 GiB` routed MoE pool, `mmap` page-cache (`LLAMA_MOE_CACHE_DIRECT_IO=0`) thrashes on random 384-expert page faults and eviction (`1.98–4.33 tok/s`), whereas `LLAMA_MOE_CACHE_DIRECT_IO=1` streams exact expert spans asynchronously over Direct I/O at **`7.67 tok/s`** (`1.8×–3.9×` faster). Only disable `LLAMA_MOE_CACHE_DIRECT_IO` on hosts with **`>= 128 GiB` of free host RAM** that can keep the entire `104.41 GiB` MoE pool resident in RAM without disk thrashing.
- **Primary vs interactive on 1× GB10:** Use [`deployment.yaml`](deployment.yaml) when you want **`47.0 tok/s` C4 aggregate throughput** and **`17.8 s`** warm restarts; use [`deployment-128gib-dspark.yaml`](deployment-128gib-dspark.yaml) when you want **`23.9–28.5 tok/s` single-stream interactive speed** with `12.5 GiB` free host memory headroom.
- Only the primary 100% GPU-resident profile ([`deployment.yaml`](deployment.yaml)) has full `capyctl-bench`, 6-point contract, Tools-30, GSM8K-250, and HumanEval-164 qualification artifacts in `bench/`.
