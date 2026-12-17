# MiniMax-M3.1-Flash Maya-XS on llama.cpp v1.1.0 (1× GB10)

Single-node deployment of **MiniMax-M3.1-Flash** (`428B` total / `23B` active sparse-attention MoE: `60` layers, `128` routed experts with `4` active plus `1` shared expert, `1M` native context, MiniMax Community License) on one 128 GiB GB10 unified-memory host using **Project Maya `Maya-XS`** (`86.60 GiB` / `92,984,538,656` bytes across 2 GGUF shards: sequential GPTQ `IQ1_S` / sensitive `IQ2_XXS` routed experts, `Q5_K`/`Q6_K` attention, `Q8_0` sparse-attention indexers, zero `.py` files), all layers resident on GPU, `Q8_0` KV cache.

Two manifests are shipped in this directory:
- **[`deployment.yaml`](deployment.yaml) (`4×32k` plain, primary 1-command recipe):** Self-contained `model.source.type: huggingface` manifest requiring no local drafter path; scales to **`35.0 tok/s` aggregate** at `C4` (`+53%` faster than `4×32k` DSpark) and passes all quality gates (**Tools 30/30**, **GSM8K 243/250 = 97.2%**, **HumanEval 152/164 = 92.7%**).
- **[`deployment-dspark-1x32k.yaml`](deployment-dspark-1x32k.yaml) (`1×32k` + DSpark `k=7` companion):** Pairs `Maya-XS` with the `1.95 GiB` `dspark-MiniMax-M3.1-Flash-Q8_0.gguf` speculative drafter for single-user interactive serving (**`18.7 tok/s` median / `26.1 tok/s` peak** at `C1`, **`+57%` median** over plain; `23.9%` C1 acceptance in `bench/data.csv`, and **`4.11` median acceptance length** in a separate 60-task operator log), while keeping single-slot memory at **`114.44 GiB`** max sampled (avoiding the `4×32k` DSpark swap cliff).

> [!NOTE]
> See [comparisons/minimax-m3.1-flash-engines-gb10](../../comparisons/minimax-m3.1-flash-engines-gb10/README.md) for the full All-Engines & Candidate Matrix (`llama.cpp` plain `4×32k` vs DSpark `1×32k` vs DSpark `4×32k`, why `LyJonathan` 13-shard `IQ1_M` / `IQ1_M-GPTQ-v2` fail stock `llama.cpp v1.1.0` with `1188 vs 1176` tensors, and why `vLLM`, `SGLang`, and `TensorFold` MLX 3-bit/4-bit require `2× GB10`).

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.2.3` |
| Engine | `llama.cpp v1.1.0` (commit `1715275`, CUDA 13.0) |
| Checkpoint | `peasantsmith/MiniMax-M3.1-Flash-Maya-GGUF` @ `0ac574071c3322f02b540f3547f9ef1bc48eb494` (`Maya-XS`, 2 GGUF shards, `86.60 GiB` / `92,984,538,656` bytes, zero `.py` files, MiniMax Community License) |
| Optional drafter (companion) | `unsloth/MiniMax-M3.1-Flash-GGUF` @ `b17b7f5459c0b8f127ea12ee774409b282521d6a` (`dspark-MiniMax-M3.1-Flash-Q8_0.gguf`, `1.95 GiB` / `2,089,384,768` bytes, `block_size=7`, `--spec-type draft-dspark --spec-draft-n-max 7`) |
| Hardware | One NVIDIA GB10 unified-memory host (`121.7 GiB` usable unified memory, driver `580.173.02`, CUDA `13.0`) |
| Context & concurrency | Primary: `32,768` tokens/slot × `4` slots (`Q8_0` KV, `--flash-attn on`); Companion: `32,768` × `1` slot + DSpark `k=7` |
| Tool & reasoning flags | `--jinja --reasoning-format auto` |
| Measured | `2026-12-12` |

Recommended client-side sampling defaults (intentionally omitted from `extra_args` so callers can override per request): `temperature: 1.0`, `top_p: 0.95` for general chat/agentic workloads; `temperature: 0` for deterministic tool calling, math, and coding verification.

## Prerequisites & Quickstart

### Primary (`4×32k` plain — 1-command Keystone 0.2.3 deploy)

1. Build `llama-server` from `llama.cpp v1.1.0` (commit `1715275`) with CUDA enabled and register it:

```bash
keystone engine add /path/to/llama.cpp-v1.1.0/build/bin/llama-server
```

2. Start Keystone with at least `112GiB` managed unified memory (`free_reserve: 8GiB`):

```bash
keystone start standalone \
  --set host.resource_policy.memory.system.managed_limit=112GiB \
  --set host.resource_policy.memory.system.free_reserve=8GiB
```

3. Deploy (downloads and verifies the two pinned `Maya-XS` shards on first start):

```bash
keystone deploy model --file llamacpp/minimax-m3.1-flash-maya-xs-gb10/deployment.yaml --activate --wait
```

4. Query through the Keystone inference listener (API key passed on stdin):

```bash
curl -sS http://127.0.0.1:8443/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H @- <<EOF -d '{
    "model": "minimax-m3.1-flash-maya-xs-gb10",
    "messages": [{"role": "user", "content": "What is 17 * 23? Reply with just the number."}],
    "temperature": 0
  }'
Authorization: Bearer $KEYSTONE_API_KEY
EOF
```

### Companion (`1×32k` + DSpark `k=7` single-user interactive mode)

Keystone `0.2.3` requires an approved local directory for `--spec-draft-model` (native `model.draft` for `llama.cpp` landed post-`0.2.3`). Register a dedicated `llamacpp-dspark` profile so it does not collide with the default `llamacpp` profile registered above:

```bash
hf download unsloth/MiniMax-M3.1-Flash-GGUF dspark-MiniMax-M3.1-Flash-Q8_0.gguf \
  --revision b17b7f5459c0b8f127ea12ee774409b282521d6a --local-dir "$HOME/drafters"

keystone engine add /path/to/llama.cpp-v1.1.0/build/bin/llama-server --name llamacpp-dspark \
  --approve-option=--spec-draft-model --approve-path "$HOME/drafters"
```

Update `/home/me/drafters/dspark-MiniMax-M3.1-Flash-Q8_0.gguf` in [`deployment-dspark-1x32k.yaml`](deployment-dspark-1x32k.yaml) to your `"$HOME/drafters"` path, then run:

```bash
keystone deploy model --file llamacpp/minimax-m3.1-flash-maya-xs-gb10/deployment-dspark-1x32k.yaml --activate --wait
```

## Memory & Startup

Measured through Keystone `0.2.3` on `2026-12-12`:

- **Max sampled unified memory (`bench/data.csv`, `max(max)` of `MemTotal - MemAvailable` at `0.5 s` interval):**
  - Primary `4×32k` plain: **`119.45 GiB`** (peak during the `C4` concurrency sweep; the separate `30k` context sweep peaked at `119.32 GiB` in [bench/data.csv](bench/data.csv)).
  - Companion `1×32k` + DSpark `k=7`: **`114.44 GiB`** (from [comparisons/minimax-m3.1-flash-engines-gb10/bench/report/data.csv](../../comparisons/minimax-m3.1-flash-engines-gb10/bench/report/data.csv), zero swap growth).
- **Keystone admission bounds:**
  - Primary `4×32k` plain: `memory: {request: 100GiB, kv_cache: 8GiB, startup: 101GiB}` (`102.2 GiB` startup charge).
  - Companion `1×32k` + DSpark: `memory: {request: 96GiB, kv_cache: 2GiB, startup: 97GiB}`.
- **Operator observations recorded outside `bench/` (`nvidia-smi`, `free -h`, wall-clock ready timers):**
  - Primary `4×32k` plain: first start from warm local model store (including 86.6 GiB checkpoint digest hashing) **`250.92 s`**; warm restart **`90.10 s`** (cold HF download time not measured). `nvidia-smi` process memory: **`99,708 MiB`** (`97.37 GiB`, `17 GiB` available) at startup, **`114,278 MiB`** (`111.60 GiB`) post-bench (`30k` + `C4`), and **`99,746 MiB`** (`97.41 GiB`, `17 GiB` available) post-accuracy (`Tools-30` + `GSM8K-250` + `HumanEval-164`).
  - Companion `1×32k` + DSpark `k=7`: warm start **`94.72 s`**. `nvidia-smi` process memory: **`96,961 MiB`** (`94.69 GiB`, `19 GiB` available) at startup and **`109,353 MiB`** (`106.79 GiB`, `7.8 GiB` available, zero swap growth) post-bench.

## Performance

[Full report](bench/report.html) · [Summary tables](bench/summary.md) · [CSV data](bench/data.csv) · [Overlay plain vs DSpark report](../../comparisons/minimax-m3.1-flash-engines-gb10/bench/report/report.html)

![Summary](bench/summary/summary-wide.png)

### Context Sweep (`shardiolabs-bench 0.3.1`, `C1`, 2 runs/point, `128` output tokens, `temperature: 0`)

| Prompt context | Plain `4×32k` decode (tok/s) | Plain prefill (tok/s) | Plain TTFT (s) | Companion `1×32k` + DSpark `k=7` decode (tok/s) | Companion TTFT (s) |
|---:|---:|---:|---:|---:|---:|
| 0.5k | 12.3 | 428 | 1.14 | **21.2** (`+72.8%`) | 1.03 |
| 1k | 12.3 | 436 | 2.27 | **20.2** (`+63.5%`) | 1.87 |
| 2k | 12.7 | 500 | 4.09 | **20.4** (`+60.4%`) | 3.66 |
| 4k | 13.1 | 535 | 7.57 | **16.6** (`+27.5%`) | 7.68 |
| 8k | 12.9 | 480 | 16.8 | **17.4** (`+34.8%`) | 16.7 |
| 16k | 12.4 | 404 | 40.0 | **16.1** (`+30.0%`) | 38.7 |
| 24k | 12.0 | 346 | 70.0 | **15.8** (`+32.4%`) | 65.9 |
| 30k | 11.7 | 300 | 101 | **13.1** (`+11.2%`) | **90.7** |

### Concurrency Sweep (`shardiolabs-bench 0.3.1`, 3 rounds/level, `512` output tokens, `temperature: 0`)

From [bench/summary.md](bench/summary.md) (primary `4×32k` plain) and [comparisons/minimax-m3.1-flash-engines-gb10/bench/report/summary.md](../../comparisons/minimax-m3.1-flash-engines-gb10/bench/report/summary.md) (companion `1×32k` + DSpark):

| Configuration | Streams | Per-stream decode (tok/s) | Aggregate (tok/s) | TTFT p50 / p95 (s) | TPOT (ms) |
|---|---:|---:|---:|---:|---:|
| Plain `4×32k` | 1 | 12.1 | 11.9 | 0.526 / 0.547 | 82.9 |
| Plain `4×32k` | 2 | 9.14 | 18.0 | 0.934 / 1.06 | 109 |
| **Plain `4×32k`** | **4** | **8.96** | **35.0** | **1.42 / 1.51** | **112** |
| **Companion `1×32k` + DSpark `k=7`** | **1** | **19.1** | **18.7** *(26.1 peak)* | **0.534 / 0.552** | **52.5** |

## Serving Contract & Quality Gates

### Thinking Contract
- **Can thinking be disabled?** **Yes (`off: true`).** Default requests populate `reasoning_content` and `content` cleanly via `--reasoning-format auto` with zero tag leakage; passing `chat_template_kwargs: {"enable_thinking": false}` disables reasoning (`reasoning_len = 0`) cleanly with zero tag leakage.

### Gate Results

| Check | Result (`4×32k` plain) | Companion (`1×32k` + DSpark `k=7`) | Source |
|---|---|---|---|
| Thinking ON separation (`--reasoning-format auto`) | **PASS** (`391`, `reasoning_len=14`, zero tag leak) | **PASS** (`391`, `reasoning_len=14`, zero tag leak) | [deployment.json](bench/contract/deployment.json) · [dspark-1x32k.json](bench/contract/deployment-dspark-1x32k.json) |
| Thinking OFF (`enable_thinking: false`) | **PASS** (`399`, `reasoning_len=0`, zero tag leak) | **PASS** (`399`, `reasoning_len=0`, zero tag leak) | [deployment.json](bench/contract/deployment.json) · [dspark-1x32k.json](bench/contract/deployment-dspark-1x32k.json) |
| Tool calling (`--jinja`) | **PASS** (`get_weather({"city":"Lisbon","unit":"celsius"})`, `4.37 s`) | **PASS** (`get_weather({"city":"Lisbon","unit":"celsius"})`, **`1.95 s`**) | [deployment.json](bench/contract/deployment.json) · [dspark-1x32k.json](bench/contract/deployment-dspark-1x32k.json) |
| JSON Schema `response_format` | **PASS** (valid schema-conforming JSON, `4.55 s`) | **PASS** (valid schema-conforming JSON, **`1.89 s`**) | [deployment.json](bench/contract/deployment.json) · [dspark-1x32k.json](bench/contract/deployment-dspark-1x32k.json) |
| Prefix cache (2.3k multi-turn) | **PASS** (**`99.22%`** cached, `2,294 / 2,312`, `13.18×` TTFT speedup: `4.81 s → 0.365 s`) | **PASS** (**`99.22%`** cached, `10.04×` TTFT speedup: `4.35 s → 0.433 s`) | [deployment.json](bench/contract/deployment.json) · [dspark-1x32k.json](bench/contract/deployment-dspark-1x32k.json) |
| Long-context needle retrieval (`24,916` tok) | **PASS** (`ORBIT-9481-COBALT`, `75.19 s` TTFT) | **PASS** (`ORBIT-9481-COBALT`, `75.88 s` TTFT) | [deployment.json](bench/contract/deployment.json) · [dspark-1x32k.json](bench/contract/deployment-dspark-1x32k.json) |
| **Tools-30** (`C4` plain / `C1` DSpark, `max_tokens: 4096`) | **30 / 30 (100%)** (`valid_json: 30, right_function: 30, required_present: 30`) | **30 / 30 (100%)** | [accuracy-tools.json](bench/accuracy-tools.json) · [dspark tools](../../comparisons/minimax-m3.1-flash-engines-gb10/bench/accuracy-tools-dspark-1x32k.json) |
| **GSM8K-250** (`C4`, `max_tokens: 8192`) | **243 / 250 (97.2%)** (`truncated: 0, errors: 0`) | — *(exact speculative verification)* | [accuracy-gsm8k.json](bench/accuracy-gsm8k.json) |
| **HumanEval-164** (`C4`, `max_tokens: 8192`) | **152 / 164 (92.7%)** (`152 / 156 = 97.4%` completed; `truncated: 8, errors: 0`) | — *(exact speculative verification)* | [accuracy-humaneval.json](bench/accuracy-humaneval.json) |
