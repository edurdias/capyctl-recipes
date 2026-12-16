# DeepSeek-V4.1-Flash-1214 Spark-110G on llama.cpp 1.1.1-dev (1× NVIDIA GB10 + 16–80 GiB Tiers)

Single-node deployment of **DeepSeek-V4.1-Flash-1214** (`763.2B` full model: `551.9B` sparse MoE backbone with `40` transformer blocks, `384` routed experts / `6` active + `1` shared expert, and `196.6B` Engram n-gram lookup tables at layers 1 and 14; `1M` native context, parallel tool calling, MIT License) using built-in **`engine: llamacpp`** (`llama.cpp 1.1.1-dev`, commit `0da2b84`) on **CapyCTL `0.4.0+`** — no `custom_engine` manifest and no wrapper scripts.

![DeepSeek-V4.1-Flash-1214 Spark-110G summary card](card.png)

Serves **`capyctl/DeepSeek-V4.1-Flash-1214-GGUF`** **`Spark-110G-v2`** (`110.45 GiB` / `118,591,565,120` bytes backbone across 8 shards: quantized `Q6_K`/`Q5_K`/`Q4_K` non-MoE dense, attention, shared-expert, `token_embd`, `output`, and Engram-KV tensors [`6.03 GiB`, `-2.39 GiB` lighter than v1 and `-0.63 GiB` lighter than Unsloth `UD-IQ1_S`] + lossless `F32` norms/routers/gates/hyper-connection matrices + `BF16` indexer/compressor + `104.41 GiB` routed MoE experts [`IQ2_XXS` across `ffn_down_exps` layers `19..39`, `IQ1_S` on remaining routed tensors, calibrated with the 792-chunk MIT `imatrix_unsloth.gguf_file`, preserving all 384 experts] + `103.00 GiB` / `110,595,290,592` bytes standalone `IQ4_NL` Engram table = `213.45 GiB` across 9 pinned GGUF files):

- **Primary `128 GiB` GB10 profile ([`deployment.yaml`](deployment.yaml)):** **GPU-resident backbone** (`110.45 GiB`, all `40` transformer blocks + output layer on GPU) with **`103.00 GiB` NVMe-backed Engram** (`--ple --lazy-mode on`), **`4` streams × `32k`** (`131,072` total KV tokens, `Q8_0` KV). Measured **`22.74 tok/s`** warm C1 (`256`-tok) / **`19.76` P25 (`19.78` P50) C1, `17.84` P25 C2, `12.72` P25 (`49.22–53.56 tok/s` aggregate) C4**, **`15.0 s`** warm start, **`111.65 GiB`** GPU process memory (`3.49–4.14 GiB` RAM free). Full historical `capyctl-bench 0.3.1` `0.5k–30k` sweep (`bench/`) was recorded on v1 (`74d78cf7`); all 6 serving checks, `C1/C2/C4`, and 30-turn coding were re-verified on `Spark-110G-v2` (`b200ff4c`) in [`data/`](data/).
- **Multi-agent `128 GiB` + DSpark profile ([`deployment-128gib-dspark.yaml`](deployment-128gib-dspark.yaml)):** Adds `dspark-DeepSeek-V4.1-Flash-1214-Q8_0.gguf` (`7.43 GiB`, `k=3`, default `--spec-draft-p-min 0.0`) via native `model.draft` + `--moe-cache-mib 86000` (`2×32k Q8_0`), delivering **`35.55 tok/s`** mean C1 on Code/Tools/Reasoning (up to **`40.36–42.61 tok/s`** peak, `9/9` correct) and sustaining **`2` simultaneous agents (`C2`) for 30 minutes (`218` stream samples, `0` failures) at `P25 = 23.72` / `P50 = 24.46 tok/s` per stream (`47.26 tok/s` aggregate, `TTFT P95 = 0.235 s`)** in `101.35 GiB` GPU (`13.76 GiB` min free RAM).
- **Smaller-node & `16 GiB` profiles (`16–80 GiB`):** Bounded GPU MoE LRU caching (`--cpu-moe --moe-cache-mib <N> --moe-cache-cpu-share 0 --no-host --load-mode mmap --lazy-mode on --batch-size 2048 --ubatch-size 1024` + `LLAMA_MOE_CACHE_DIRECT_IO=1`) scales the same checkpoint across **`80 GiB`** (`26.38 tok/s` +DSpark), **`64 GiB`** (`17.57` +DSpark / `14.42` plain), **`48 GiB`** (`16.69` +DSpark / `11.89` plain), **`32 GiB`** (`9.95` plain), **`24 GiB`** (`8.77` plain), and **`16 GiB`** ([`deployment-16gib.yaml`](deployment-16gib.yaml), **`7.67 tok/s`** GB10-simulated / **`5.08–5.34 tok/s`** on a physical `16 GiB RTX 4090 Laptop` with `61 GiB` RAM and local NVMe, `1×32k Q8_0`).

## Exact Pins & Hardware

| Field | Value |
|---|---|
| CapyCTL | `0.4.0+` (built-in `engine: llamacpp` with native `llamacpp.ple_file`, `--lazy-mode on` disk-table sizing, bounded `--cpu-moe --moe-cache-mib --no-host` sizing, and `model.draft`) |
| Engine | `llama.cpp 1.1.1-dev` (commit `0da2b846c`, CUDA `13.0` SM121a on GB10; CUDA `13.5` SM89 on RTX 4090 Laptop) |
| Checkpoint | `capyctl/DeepSeek-V4.1-Flash-1214-GGUF` @ `b200ff4cdd20ddc6fd1772c8b61d3b027dfacc5f` (`Spark-110G-v2` 8 backbone shards `110.45 GiB` + `DeepSeek-V4.1-Flash-1214-Engram-IQ4_NL.gguf` `103.00 GiB`; historical `bench/` sweep recorded on v1 @ `74d78cf7f12c135fc323bbf94360bf5ae1657b5a`, quantized from `deepseek-ai/DeepSeek-V4.1-Flash-1214` @ `1589ebaad349c28fa53ee02584ff0b48c1728522`, MIT License) |
| Optional DSpark drafter | `unsloth/DeepSeek-V4.1-Flash-1214-GGUF` @ `d84dcdef7b153330554f89c54070152486b12b8f`, file `dspark-DeepSeek-V4.1-Flash-1214-Q8_0.gguf` (`7.43 GiB` / `7,976,914,912` bytes, MIT License) |
| Tested hardware | (1) `1× NVIDIA GB10` unified-memory host (`121.7 GiB` usable, driver `580.173.02`, CUDA `13.0`); (2) physical `16 GiB NVIDIA GeForce RTX 4090 Laptop GPU` (`16,376 MiB` VRAM, `61 GiB` host RAM, local NVMe, CUDA `13.5`) |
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

## Smaller-Node VRAM Ladder & DSpark Speculative Decoding (`16 GiB → 128 GiB`, All-v2)

Every bounded tier below runs **`Spark-110G-v2`** (`b200ff4c`) on NVMe using `LLAMA_MOE_CACHE_DIRECT_IO=1 --cpu-moe --moe-cache-mib <N> --moe-cache-cpu-share 0 --load-mode mmap --no-host --lazy-mode on --batch-size 2048 --ubatch-size 1024`. Tiers marked **`GB10-sim`** simulate bounded VRAM on `1× NVIDIA GB10`; the `16 GiB` tier was also verified directly on a physical **`16 GiB RTX 4090 Laptop`**. Raw versioned JSONs live in [`data/`](data/).

> [!IMPORTANT]
> **Unified-memory safety rule:** Never combine `--cpu-moe --moe-cache-mib` with `--load-mode dio` on unified memory — `--load-mode dio` pins the full host expert buffer alongside the GPU cache. Always pair `--cpu-moe --moe-cache-mib` with `--load-mode mmap --no-host --lazy-mode on --moe-cache-cpu-share 0` and `LLAMA_MOE_CACHE_DIRECT_IO=1` (enforced by CapyCTL `0.4.0+` sizing).

| Target Tier | Hardware | Mode & Companion File | `--moe-cache-mib` | Slots × Ctx (KV) | Startup | GPU Peak | Warm C1 (tok/s) | Peak C1 (tok/s) | Notes |
|---|---|---|---:|---|---:|---:|---:|---:|---|
| **16 GiB** | **Physical RTX 4090 Laptop** | **Plain Disk** ([`deployment-16gib.yaml`](deployment-16gib.yaml)) | `6000` (`6512` max) | `1×32k` (`Q8_0`) | `101 s` | `14.27 GiB` (`14.78` @ 6512) | **`5.17`** (`5.24` @ 6512) | **`5.33`** (`5.34` @ 6512) | `41.5 s` cold 4K / `260.8 s` 30K; `0` mmap fallbacks |
| **16 GiB** | GB10-sim | **Plain Disk** ([`deployment-16gib.yaml`](deployment-16gib.yaml)) | `6000` (`6512` max) | `1×32k` (`Q8_0`) | `94–133 s` | `14.04–14.21 GiB` | **`7.67`** (`7.77` @ 6512) | **`7.94`** (`7.89` @ 6512) | `22.6 s` cold 4K / `145.2 s` 30K; Direct I/O beats `mmap` `1.8×–3.9×` |
| **24 GiB** | GB10-sim | **Plain** ([`deployment-24gib.yaml`](deployment-24gib.yaml)) | `10000` | `1×32k` (`Q8_0`) | `109.4 s` | `18.10 GiB` | **`8.77`** | **`9.09`** | Beat `12000 MiB` (`8.59 tok/s`); do not attach DSpark `<32 GiB` |
| **32 GiB** | GB10-sim | **Plain** ([`deployment-32gib.yaml`](deployment-32gib.yaml)) | `20000` | `2×32k` (`Q8_0`) | `50.4 s` | `27.93 GiB` | **`9.95`** | **`10.25`** | Up from `9.58` @ `18000 MiB`; DSpark break-even at 32 GiB |
| **48 GiB** | GB10-sim | Plain (screened) | `32000` | `2×32k` (`Q8_0`) | `67.9 s` | `39.65 GiB` | `11.89` | `12.60` | Baseline plain |
| **48 GiB** | GB10-sim | **+ DSpark** ([`deployment-48gib-dspark.yaml`](deployment-48gib-dspark.yaml)) | `26000` | `2×32k` (`Q8_0`) | `93.5 s` | `42.75 GiB` | **`16.69`** | **`19.17`** | **`+40.4%`** over plain (`16.61` @ `24000 MiB`) |
| **64 GiB** | GB10-sim | Plain ([`deployment-64gib.yaml`](deployment-64gib.yaml)) | `44000` | `2×32k` (`Q8_0`) | `115.3 s` | `51.37 GiB` | `14.42` | `14.92` | `65.1 GiB` RAM free on GB10 |
| **64 GiB** | GB10-sim | **+ DSpark** ([`deployment-64gib-dspark.yaml`](deployment-64gib-dspark.yaml)) | `36000` | `2×32k` (`Q8_0`) | `90.9 s` | `52.52 GiB` | **`17.57`** | **`19.95`** | **`+21.8%`** over plain (`64.0 GiB` RAM free) |
| **80 GiB** | GB10-sim | Plain (screened) | `66000` | `2×32k` (`Q8_0`) | `123.7 s` | `72.85 GiB` | `16.79` | `17.67` | Baseline plain |
| **80 GiB** | GB10-sim | **+ DSpark** ([`deployment-80gib-dspark.yaml`](deployment-80gib-dspark.yaml)) | `60000` | `2×32k` (`Q8_0`) | `139.7 s` | `75.95 GiB` | **`26.38`** | **`30.61`** | **`+57.1%`** over plain (`26.24` @ `58000 MiB`) |
| **128 GiB** | **1× GB10** | **GPU-resident backbone + NVMe Engram** ([`deployment.yaml`](deployment.yaml)) | Full GPU | `4×32k` (`Q8_0`) | **`15.0 s`** | `111.65 GiB` | **`22.74`** (`19.76` P25 C1) | **`49.2–53.6` C4 agg** | Best C4 aggregate throughput, startup (`15 s`), and uncached TTFT |
| **128 GiB** | **1× GB10** | **+ DSpark** ([`deployment-128gib-dspark.yaml`](deployment-128gib-dspark.yaml)) | `86000` | `2×32k` (`Q8_0`) | `168.9 s` | `101.35 GiB` | **`26.50`** (`35.55` Code/Tools) | **`40.4–42.6` C1** | **Sustains `C2` (`2` agents) `30 min` at `P25=23.72` / `P50=24.46` (`47.26` agg)** |

### `16 GiB` Deep Profiling: `--ubatch-size`, Long Context (`512 → 30K`), and Limiting Factor

Tested with identical deterministic prompts (`4,083`-token cold code prompt, exact 4K prefix + `239` new tokens [`cache_n=4079` verified], and unrelated `4,080`-token prompt; `6,000 MiB` MoE cache, `1×32k Q8_0`, `--batch-size 2048`, `LLAMA_MOE_CACHE_DIRECT_IO=1`, `0` mmap fallback warnings on both hosts). Raw data: [`data/gb10-16gib-sim-phase1a-ubatch.json`](data/gb10-16gib-sim-phase1a-ubatch.json), [`data/rtx4090-laptop-16gib-phase1a-ubatch.json`](data/rtx4090-laptop-16gib-phase1a-ubatch.json), [`data/gb10-16gib-sim-phase1b-longctx.json`](data/gb10-16gib-sim-phase1b-longctx.json), [`data/rtx4090-laptop-16gib-phase1b-longctx.json`](data/rtx4090-laptop-16gib-phase1b-longctx.json), [`data/gb10-16gib-sim-phase1c-cachesize.json`](data/gb10-16gib-sim-phase1c-cachesize.json), [`data/rtx4090-laptop-16gib-phase1c-cachesize.json`](data/rtx4090-laptop-16gib-phase1c-cachesize.json).

- **`--ubatch-size` is the #1 prefill lever on `16 GiB`:** At `ub=1024`, a 4K prompt sweeps the `104 GiB` NVMe expert pool only 4 times (`842–855 GiB` cumulative Direct I/O across 3 turns, **`22.6 s` cold 4K TTFT on GB10 / `41.5 s` on physical RTX 4090 Laptop**; reused 4K+239 drops to **`4.94 s` / `10.38 s`**). At `ub=8`, it sweeps 511 times (`3.57 TB` Direct I/O, `170.9 s` GB10 / `331.5 s` RTX 4090 Laptop — **`7.5×–8.0×` slower TTFT**). At `ub <= 32`, peak VRAM drops by `~2.15 GiB` (`12.0–12.2 GiB`) because the large-batch staging buffer isn't allocated, but prefill collapses by `6–8×`.
- **Long-context scaling (`ub=1024`, `6,000 MiB` cache, uncached prompts):**
  - **GB10-sim:** `512` → `6.2 s`, `2K` → `13.6 s`, `8K` → `41.8 s`, `16K` → `82.9 s`, **`~30K` (`29,974` tok) → `145.2 s` (`206.4 tok/s` prefill, `7.58 tok/s` decode, `14,561 MiB` GPU peak)**.
  - **Physical RTX 4090 Laptop:** `512` → `12.1 s`, `2K` → `26.4 s`, `8K` → `77.6 s`, `16K` → `146.9 s`, **`~30K` (`29,974` tok) → `260.8 s` (`115.0 tok/s` prefill, `4.98 tok/s` decode, `14,638 MiB` proc / `14,751 MiB` total VRAM)**.
- **Limiting factor proven by counters:** Both hosts had virtually identical decode MoE cache hit rates (`56.59%` GB10 vs `57.27%` RTX 4090 Laptop) and identical Direct I/O read volumes (`854.8 GiB` vs `842.1 GiB`), proving that **NVMe + PCIe Direct I/O streaming bandwidth** (`~7.5 GB/s` on GB10 vs `~4.0–4.5 GB/s` on the laptop NVMe + discrete PCIe H2D copy) is the exact bottleneck on `16 GiB`.
- **Auto vs forced `LLAMA_MOE_CACHE_DIRECT_IO`:** With `44.9–54.6 GiB` free host RAM (`104.4 GiB > 1.2 × free`), leaving `LLAMA_MOE_CACHE_DIRECT_IO` unset auto-selected `direct I/O on` on both hosts with identical byte counts and zero warnings; pinning `LLAMA_MOE_CACHE_DIRECT_IO=1` prevents regression to thrashing `mmap` on hosts near the `~90 GiB` auto threshold.

### `16 GiB` Offloading Study: Disk-Only (`O_DIRECT`) vs Host RAM Page-Cache + Disk (`mmap`)

Tested on `1× NVIDIA GB10` (`~49 GiB` free host RAM available alongside other resident workloads, `6000 MiB` GPU MoE cache, `1×32k Q8_0`, `14.04 GiB` GPU peak across all 4 modes, 4 × 256-token non-thinking probes):

| Mode | `LLAMA_MOE_CACHE_DIRECT_IO` | `--moe-cache-cpu-share` | GPU Peak | Startup | Warm Prefill | Warm Decode | Peak Decode |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Disk-only (`O_DIRECT`)** | **`1`** | **`0`** | **`14.04 GiB`** | `132.6 s` | **`14.36 tok/s`** | **`7.67 tok/s`** | **`7.94 tok/s`** |
| RAM page-cache + Disk (100% CPU miss) | `0` | `1.0` | `14.04 GiB` | `93.2 s` | `4.20 tok/s` | `4.33 tok/s` | `4.51 tok/s` |
| RAM page-cache + Disk (50% CPU miss) | `0` | `0.5` | `14.04 GiB` | `88.2 s` | `2.23 tok/s` | `2.94 tok/s` | `3.13 tok/s` |
| RAM page-cache + Disk (GPU upload) | `0` | `0` | `14.03 GiB` | `100.8 s` | `1.27 tok/s` | `1.98 tok/s` | `2.29 tok/s` |

When free host RAM (`~49 GiB`) is smaller than the `104.41 GiB` routed MoE pool, `mmap` page-cache (`LLAMA_MOE_CACHE_DIRECT_IO=0`) thrashes on random 384-expert page faults (`1.98–4.33 tok/s`), whereas `LLAMA_MOE_CACHE_DIRECT_IO=1` streams exact expert spans asynchronously over Direct I/O at **`7.67 tok/s`** (`1.8×–3.9×` faster).

### `1× GB10` Matched DSpark, `--spec-draft-p-min`, Multi-Agent Concurrency & 30-Min Sustain

Raw data: [`data/gb10-sec2-dspark-matched-pmin.json`](data/gb10-sec2-dspark-matched-pmin.json), [`data/gb10-sec3-contract-v2.json`](data/gb10-sec3-contract-v2.json), [`data/gb10-sec3-concurrency-v2.json`](data/gb10-sec3-concurrency-v2.json), [`data/gb10-sec3-multiturn-v2.json`](data/gb10-sec3-multiturn-v2.json), [`data/gb10-sec3-sustain-30min-v2.json`](data/gb10-sec3-sustain-30min-v2.json).

- **Matched Plain vs DSpark (`2×32k Q8_0`, 9 Code/Tools/Reasoning tasks, `9/9` correct on every config):**
  - Constant `86,000 MiB` cache: Plain **`17.13 tok/s`** (`84.0 s` wall) vs **+ DSpark (`p_min=0.0` default) `35.55 tok/s` (`+107.5%`, `47.6 s` wall, `-43.4%`, peaking `40.3–40.4 tok/s`)**.
  - Equal `128 GiB` budget: Full-GPU Plain **`19.79 tok/s`** (`62.1 s` wall) vs **`86G` + DSpark `35.55 tok/s` (`47.6 s` wall)** vs `92G` + DSpark (`33.93 tok/s`, `50.2 s`).
  - `--spec-draft-p-min` (`k=3`): **`0.0` (default) won (`35.55 tok/s`, `47.6 s`)** over `0.3` (`33.86 tok/s`, `49.8 s`) and `0.5` (`33.95 tok/s`, `50.4 s`).
- **Simultaneous agents at `P25 >= 20 tok/s` per stream (`1× GB10`, `4×32k Q8_0`):**
  - **`86G` + DSpark (`deployment-128gib-dspark.yaml`) supports `2` simultaneous agents (`C2`) above `20 tok/s` P25** (`C1`: `P25=27.66` / `P50=38.57`; **`C2`: `P25=20.95` screen → `P25=23.72` / `P50=24.46 tok/s` per stream sustained over 30 min / 218 samples / `0` failures, `47.26 tok/s` agg, `TTFT P95=0.235 s`**; `C4` collapses to `P25=5.89` due to cache thrash).
  - **Full-GPU Plain (`deployment.yaml`)** holds `C1` `P25=19.76` (just below `20.0`), `C2` `P25=17.84`, and **`C4` `P25=12.72` (`49.22–53.56 tok/s` agg)** with lower uncached TTFT (`0.57–1.40 s` vs `1.66–2.15 s`).
- **30-turn realistic multi-turn coding (randomized order, repo prefix → tool call → patch → follow-up):**
  - Thinking ON: `86G+DSpark` `P25=31.18` / `P50=32.16 tok/s` (`24.1 s` median to correct patch, `10/10` tools, `9/10` patches) vs Full-GPU Plain `P25=19.23` / `P50=19.30` (`29.4 s`, `10/10` tools & patches).
  - Thinking OFF: `86G+DSpark` `P25=32.19` / **`P50=38.04 tok/s`** (`19.8 s` median to correct patch, `10/10` tools & patches, peak `42.6 tok/s`) vs Full-GPU Plain `P25=19.28` / `P50=19.34` (`23.0 s`, `10/10` tools & patches).
- **CapyCTL `0.4.0` & physical `16 GiB` `--spec-draft-cpu-moe` verdict ([`data/rtx4090-laptop-16gib-sec23-cmoed.json`](data/rtx4090-laptop-16gib-sec23-cmoed.json)):** CapyCTL `0.4.0` accounts for the full `model.draft` GGUF (`7.43 GiB`) against GPU memory (`crates/capyctl-config/src/context_fit/llamacpp.rs`) and does not discount draft MoE weights when `--spec-draft-cpu-moe` is passed. Empirically on the physical `16 GiB RTX 4090 Laptop`, `--spec-draft-cpu-moe` (`5000 MiB` cache) also ran **slower** than plain `6000 MiB` (`4.75 tok/s` warm / `5.36` peak vs **`5.51 tok/s` warm / `5.78` peak**) while consuming **`15,800 MiB` proc / `15,913 MiB` total VRAM** (vs `14,606 / 14,719 MiB` plain). Plain Direct I/O (`deployment-16gib.yaml`) is the clear `16 GiB` winner.
