# DeepSeek-V4.1-Flash-1017 GSQ-RCO IQ1_M on llama.cpp v1.1.0 (1× NVIDIA GB10)

Single-node deployment of **DeepSeek-V4.1-Flash-1017** (`763.2B` full model; `~748.5B` parameters across the six selected shards: `551.9B` sparse MoE backbone with `40` transformer blocks, `384` routed experts / `6` active + `1` shared expert, and `196.6B` Engram n-gram lookup tables at layers 1 and 14; `1M` native context, MIT License) on one `128 GB` NVIDIA GB10 unified-memory host using **ISTA-DASLab GSQ-RCO `IQ1_M`** (`112.43 GiB` / `120,721,194,336` bytes backbone at `1.75 bpw` + `103.00 GiB` / `110,595,290,816` bytes `IQ4_NL` Engram table = `215.43 GiB` across 6 GGUF shards, zero `.py` files), **`4` streams × `32k`** (`131,072` total KV tokens, `Q8_0` KV cache), all `40` transformer blocks plus the output layer (`41/41` offloaded layers in `llama.cpp`) resident on GPU, and the `103.00 GiB` Engram table streamed on demand from NVMe (`--lazy-mode on`).

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.2.3` (`custom` engine profile running `llama-server` directly; zero wrapper scripts) |
| Engine | `llama.cpp v1.1.0` (commit `1715275`, CUDA 13.0) |
| Checkpoint | `ISTA-DASLab/DeepSeek-V4.1-Flash-1017-GSQ-RCO-GGUF` @ `65d53bc8be65123e255ff02f3ded958b6dbf54fd` (`IQ1_M` 5 backbone shards `112.43 GiB` + `DeepSeek-V4.1-Flash-Engram-IQ4_NL.gguf` `103.00 GiB`, MIT License, zero `.py` files) |
| Hardware | One NVIDIA GB10 unified-memory host (`121.7 GiB` usable unified memory, driver `580.173.02`, CUDA `13.0`) |
| Context & concurrency | `32,768` tokens/slot × `4` slots (`131,072` total tokens, `--no-kv-unified`, `Q8_0` KV cache, `--flash-attn on`) |
| Loading & Engram | `--load-mode dio --lazy-mode on --fit off --cache-ram 0 --ple {model_dir}/DeepSeek-V4.1-Flash-Engram-IQ4_NL.gguf` |
| Tool & reasoning flags | `--jinja --reasoning-format auto` |
| Measured | `2026-12-13` |

Recommended client-side sampling defaults (intentionally omitted from `manifest.yaml` so callers can override per request): `temperature: 1.0`, `top_p: 0.95` for general chat/reasoning; `temperature: 0` for deterministic tool calling, math, and coding verification.

> [!NOTE]
> **Why `custom` engine (`manifest.yaml`) on Keystone `0.2.3`:** Two Keystone `0.2.3` built-in `llamacpp` behaviors prevent launching DeepSeek-V4.1-Flash-1017 on 1× GB10 via `engine: llamacpp`:
> 1. Built-in `llamacpp` checkpoint measurement sums all GGUF files in the checkpoint (`112.43 GiB` backbone + `103.00 GiB` lazy-read `per_layer_token_embd.weight` = `215.43 GiB`) as RAM-resident weights and refuses admission on a `121.7 GiB` host (`the checkpoint's weights plus the KV cache exceed the memory request`).
> 2. Built-in `llamacpp` reserves `--ple` and `--shard` (`reserved option --ple is rendered by keystone and cannot be passed`), blocking explicit external Engram attachment.
>
> Registering stock `llama-server` with [`manifest.yaml`](manifest.yaml) (`kind: custom_engine`, `api: chat`, per-launch `LLAMA_API_KEY`) runs the exact `llama.cpp v1.1.0` binary with zero wrapper scripts, keeps all 6 Hugging Face files pinned in one [`deployment.yaml`](deployment.yaml), and retains full Keystone download, SHA-256 verification, admission, supervision, and authenticated API routing.

## Prerequisites & Quickstart

1. Build `llama-server` from `llama.cpp v1.1.0` (commit `1715275`) with CUDA enabled (`-DGGML_CUDA=ON`) and register it with [`manifest.yaml`](manifest.yaml):

```bash
keystone engine add --custom /path/to/llama.cpp-v1.1.0/build/bin/llama-server \
  --name llamacpp-dsv41 \
  --manifest custom/deepseek-v4.1-flash-iq1m-gb10/manifest.yaml --yes
```

2. Start Keystone standalone with at least `116GiB` managed unified memory and `free_reserve: 2GiB`:

```bash
keystone start standalone \
  --set host.resource_policy.memory.system.managed_limit=116GiB \
  --set host.resource_policy.memory.system.free_reserve=2GiB
```

3. Deploy (downloads and verifies all 6 pinned GGUF shards, `215.43 GiB` total on NVMe, on first start):

```bash
keystone deploy model --file custom/deepseek-v4.1-flash-iq1m-gb10/deployment.yaml --activate --wait
```

4. Query through the Keystone inference listener (API key passed on stdin via `-H @-` so it never appears in process arguments):

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -sS http://127.0.0.1:8443/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H @- <<EOF -d '{
    "model": "deepseek-v41-flash-iq1m-gb10",
    "messages": [{"role": "user", "content": "What is 17 * 23? Reply with the number only."}],
    "temperature": 0
  }'
Authorization: Bearer $KEY
EOF
```

## Memory & Startup

- **Keystone admission bounds:** `resources: {gpu: 114GiB, ram: 1GiB}` (`115.0 GiB` startup charge on unified memory).
- **Max sampled unified system memory (`bench/data.csv`, `max(max)` of `MemTotal - MemAvailable` at `0.5 s` interval across all sweep points):** **`121.095 GiB`** (point medians `120.77–121.08 GiB`, raw samples `120.703–121.095 GiB` across `0.5k–30k` context and `C1–C4` concurrency; `103.00 GiB` Engram stays NVMe-resident via `--lazy-mode on`).
- **Operator observations recorded outside `bench/`** (`nvidia-smi`, `free -h`, wall-clock deploy/start timers, and `llama-server` startup logs):
  - **First start from warm local checkpoint store** (including SHA-256 verification of all 6 shards totaling `215.43 GiB`): **`297 s`** (cold WAN download time was not measured separately).
  - **Warm start-to-ready wall time** (`keystone start --wait`, timed after `keystone stop` returned): **`16.79 s`** (`15.6 s` `llama-server` DirectIO load time).
  - **Startup buffer breakdown (`llama-server` log):** `CUDA0` model buffer `114,689.18 MiB` (`112.00 GiB`), `CUDA_Host` model buffer `433.98 MiB`, `CPU_Mapped` lazy NVMe Engram `105,471.89 MiB` (`per_layer_token_embd.weight lazy read enabled`), `4×32k` compressed DSV4 `Q8_0` KV buffers `359 MiB` total (`106.25 MiB` raw + `40.00 MiB` rotation + `127.50 MiB` CSA + `85.00 MiB` HCA), compute buffer `1,333.19 MiB` GPU + `202.73 MiB` host.
  - **`nvidia-smi` GPU process memory:** **`116,648 MiB`** (`113.91 GiB`) at startup, **`116,826 MiB`** (`114.09 GiB`) after the 6-point serving contract, **`116,832 MiB`** (`114.09 GiB`, `+184 MiB` total over startup) after the full `shardiolabs-bench` sweep, Tools-30, GSM8K-250, and HumanEval-164 (>2 hours continuous `C4` serving).
  - **`free -m` system memory:** `123,296 MiB` used / `1,313 MiB` available at startup (`Swap: 552 MiB`), `123,658 MiB` used / `950 MiB` available post-bench (`Swap: 712 MiB`), `123,500 MiB` used / `1,109 MiB` available post-accuracy (`Swap: 928 MiB`). DirectIO (`--load-mode dio`) prevents page-cache double-buffering of the `112.43 GiB` backbone during `load_tensors`, and `--fit off` prevents `llama.cpp`'s dry-run memory fitter from over-committing unified RAM at startup.

## Performance

[Full HTML report](bench/report.html) · [Summary tables](bench/summary.md) · [CSV data](bench/data.csv) · [Full archive (report + contract + accuracy)](bench/report.zip)

### Context Sweep (`shardiolabs-bench 0.3.1`, `C1`, 3 runs/point, `128` output tokens, `temperature: 0`)

From [bench/results.json](bench/results.json), [bench/summary.md](bench/summary.md), and [bench/data.csv](bench/data.csv):

| Prompt context | Median decode (tok/s) | Prefill (tok/s) | TTFT (s) | TPOT (ms) | Sampled unified memory med / max (GiB) |
|---:|---:|---:|---:|---:|---:|
| 0.5k | 22.3 | 329 | 1.55 | 44.8 | 121.02 / 121.09 |
| 1k | 22.3 | 381 | 2.60 | 44.9 | 120.90 / 120.94 |
| 2k | 22.2 | 382 | 5.27 | 45.0 | 121.01 / 121.07 |
| 4k | 22.1 | 380 | 10.4 | 45.2 | 120.99 / 121.06 |
| 8k | 22.1 | 368 | 21.7 | 45.2 | 121.08 / 121.08 |
| 16k | 22.1 | 362 | 44.3 | 45.3 | 121.08 / 121.09 |
| 24k | 21.9 | 357 | 67.3 | 45.7 | 121.08 / 121.10 |
| 30k | 21.9 | 364 | 82.7 | 45.7 | 121.00 / 121.00 |

![Context decode speed](bench/charts/context-decode_tps.png)

### Concurrency Sweep (`shardiolabs-bench 0.3.1`, 3 rounds/level, `512` output tokens, `temperature: 0`)

From [bench/results.json](bench/results.json), [bench/summary.md](bench/summary.md), and [bench/data.csv](bench/data.csv):

| Streams | Per-stream decode (tok/s) | Aggregate (tok/s) | TTFT p50 / p95 (s) | TPOT (ms) | Sampled unified memory med / max (GiB) |
|---:|---:|---:|---:|---:|---:|
| 1 | 22.6 | 22.3 | 0.401 / 0.404 | 44.2 | 120.83 / 120.84 |
| 2 | 18.7 | 36.5 | 0.732 / 0.804 | 53.4 | 120.78 / 120.92 |
| **4** | **13.5** | **52.1** | **1.34 / 1.57** | **74.2** | **120.77 / 120.80** |

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving Contract & Quality Gates

### Thinking Contract
- **Can thinking be disabled?** **Yes (`off: true`).** Default requests populate `reasoning_content` and `content` cleanly via `--reasoning-format auto` with zero tag leakage. Passing `chat_template_kwargs: {"enable_thinking": false}` (verified in [bench/contract/deployment.json](bench/contract/deployment.json)) or `"reasoning_effort": "none"` (verified in direct probe) disables thinking cleanly (`reasoning_len = 0`, zero tag leakage). Numeric `"reasoning_effort"` (`"1"`–`"100"`) and named levels (`"low"`, `"high"` [default], `"max"`) are also supported by the embedded DeepSeek-V4.1 template.

### Gate Results

| Check | Result | Source |
|---|---|---|
| Thinking ON (`--reasoning-format auto`) | **PASS** (`391`, `reasoning_len=55`, zero tag leak, `1.098 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Thinking OFF (`enable_thinking: false`) | **PASS** (`399`, `reasoning_len=0`, zero tag leak, `0.324 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Tool calling (`--jinja`) | **PASS** (`finish_reason: "tool_calls"`, `get_weather({"city":"Lisbon","unit":"celsius"})`, `4.206 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| JSON Schema `response_format` | **PASS** (valid schema-conforming JSON, `1.998 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Prefix cache (2.3k multi-turn) | **PASS** (**`99.48%`** cached, `2,317 / 2,329`, **`16.64×`** TTFT speedup: `6.097 s → 0.3665 s`, Turn 3 `0.3214 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Long-context needle retrieval (`29,143` tok) | **PASS** (`ORBIT-9481-COBALT`, `79.323 s` TTFT) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| **Tools-30** (`C4`, `max_tokens: 4096`, `temperature: 0`) | **30 / 30 (100.0%)** (`valid_json: 30, right_function: 30, required_present: 30, truncated: 0, errors: 0`) | [bench/accuracy-tools.json](bench/accuracy-tools.json) |
| **GSM8K-250** (`C4`, `max_tokens: 8192`, `temperature: 0`) | **242 / 250 (96.8%)** (`truncated: 0, errors: 0`) | [bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json) |
| **HumanEval-164** (`max_tokens: 8192`, `temperature: 0`) | **160 / 164 (97.6%)** (`160 / 161 = 99.4%` non-truncated; `3` hit the `8,192`-token cap, `0` errors) | [bench/accuracy-humaneval.json](bench/accuracy-humaneval.json) |

## Engine, Checkpoint & Drafter Screening Matrix (GB10)

Scope of evaluation for **DeepSeek-V4.1-Flash-1017** (`model_type: deepseek_v41`, `763.2B` full model / `~748.5B` in the 6 selected shards) against `1× GB10` (`121.7 GiB` usable unified memory) and `2× GB10` (`243.4 GiB` combined unified memory): stock **`llama.cpp v1.1.0`** completed full qualification on `1× GB10`; `DSpark Q8_0` underwent a direct load screen on `1× GB10`; `dspark-MXFP4`, `UD-IQ1_S`, `Maya-XS v2`, and `IQ2_*` received checkpoint size and packaging checks; `vLLM 0.34.0` and `SGLang` received engine-support and `1×`/`2× GB10` capacity checks; installed `TensorFold 1.3.7` received a local `capabilities` check; and `gr8` was unavailable on the qualification host:

| Engine | Checkpoint / Drafter | Stage | Outcome & Exact Evidence |
|---|---|---|---|
| **`llama.cpp v1.1.0` (`1715275`, via Keystone `custom` manifest)** | **`ISTA-DASLab/DeepSeek-V4.1-Flash-1017-GSQ-RCO-GGUF` `IQ1_M`** (`112.43 GiB` backbone + `103.00 GiB` `IQ4_NL` NVMe Engram) | **Qualified & shipped** | **1× GB10 winner:** `121.095 GiB` max sampled unified memory (`116,832 MiB` GPU process memory), `16.79 s` warm start-to-ready, `4×32k` `Q8_0` KV, `22.3–21.9 tok/s` across `0.5k–30k` (`1.92%` drop), **`52.1 tok/s` C4 aggregate**, 6/6 contract (`99.48%` prefix cache, `29.1k` needle), **Tools `30/30 (100%)`**, **GSM8K `242/250 (96.8%)`**, **HumanEval `160/164 (97.6%)`**. |
| `llama.cpp v1.1.0` (`1715275`) | `ISTA-DASLab IQ1_M` + `unsloth/DeepSeek-V4.1-Flash-1017-GGUF` `dspark-DeepSeek-V4.1-Flash-1017-Q8_0.gguf` (`7.43 GiB`, `dfcee0ec`) | Load screen | **Pruned (1× GB10 OOM):** Combined weights (`112.43 + 7.43 = 119.86 GiB`) plus CUDA/compute/OS overhead exceed `121.7 GiB`; direct `llama-server` load with `--load-mode dio --lazy-mode auto --fit off` was OOM-killed during `load_tensors` (`29 s`). *(Size check only: `ggml-org` `dspark-MXFP4` is `7.36 GiB`, hitting the same fit wall; `Lucebox` `Q2K-Q4K` uses non-standard `deepseek41-dflash-draft` arch rather than stock `dflash`.)* |
| `llama.cpp v1.1.0` (`1715275`) | `unsloth/DeepSeek-V4.1-Flash-1017-GGUF` `UD-IQ1_S` (`dfcee0ec`, `113.98 GiB` backbone + `103.00 GiB` Engram) | Size check | **Pruned (tighter than `IQ1_M`):** Backbone is `+1.55 GiB` heavier than `ISTA-DASLab IQ1_M` (`113.98` vs `112.43 GiB`), leaving `<0.1 GiB` margin under `121.7 GiB` where `IQ1_M` already reaches `121.095 GiB` peak sampled memory. |
| `llama.cpp v1.1.0` (`1715275`) | `peasantsmith/DeepSeek-V4.1-Flash-1017-Maya-GGUF` `Maya-XS v2` (`928ffcc3`, `108.82 GiB` backbone + external Engram) | Packaging check | **Skipped (split-repo v1 Engram packaging):** Ships a `108.82 GiB` `IQ1_S` backbone alongside incompatible v1 `blk.1.engram_embd.weight` Engram shards (`00004–00005`), requiring cross-repo `per_layer_token_embd.weight` pairing (`Maya` and `ISTA-DASLab` model cards publish non-comparable metrics — `87.5%` top-token agreement / `+8.7%` NLL vs `98.7%` task recovery — and no head-to-head eval was run). Single-repo `ISTA-DASLab IQ1_M` already fits `4×32k` cleanly and passed all our accuracy gates (`100%` Tools, `96.8%` GSM8K, `97.6%` HumanEval). |
| `llama.cpp v1.1.0` (`1715275`) | `ISTA-DASLab IQ2_XXS` (`128.75 GiB` across 5 shards) / `IQ2_XS` (`144.57 GiB`) / `ggml-org Q2_K_S` (`166.13 GiB`) | Size check | **Pruned (exceeds 1× GB10):** Backbone shards alone exceed `121.7 GiB` usable unified memory; Keystone `0.2.3` `llamacpp` is single-host. *(Expert-pruned variants such as `GSQ-RCO-Coder` `67.17 GiB` and `REAP-256E` were excluded to preserve full 384-expert general-purpose capability.)* |
| `vLLM 0.34.0` | `deepseek-ai/DeepSeek-V4.1-Flash-1017` (`08c8657f`, `286.12 GiB` backbone + `189.13 GiB` Engram = `475.26 GiB`) & `nvidia/DeepSeek-V4.1-Flash-1017-NVFP4` (`3ae9c0d3`, `301.95 GiB` backbone + `97.57 GiB` Engram = `399.55 GiB`) | Support + capacity check | **Pruned for both 1× and 2× GB10:** `vLLM 0.34.0` registers `DeepseekV41ForCausalLM`, DSpark, and `EngramConfig(cpu_offload=True)`, but has no EXL3 support and restricts `EngramConfig.disk_offload` to `Qwen4Exp` (`ValueError: disk_offload requires a Qwen4Exp model on CUDA`). Even without Engram, both FP8/FP4 (`286.12 GiB`) and NVFP4 (`301.95 GiB`) backbones exceed `2× GB10`'s entire `243.4 GiB` combined unified memory. |
| `SGLang 0.0.0.dev1+g37bc771d2` | Official FP8/FP4 (`475.26 GiB`) & NVIDIA NVFP4 (`399.55 GiB`) | Support + capacity check | **Pruned for both 1× and 2× GB10:** Implements `deepseek_v4` / `deepseek_v41` and Triton Engram kernels, but has no EXL3 support; both FP8/FP4 (`286.12 GiB`) and NVFP4 (`301.95 GiB`) backbones exceed `2× GB10` (`243.4 GiB`) even before Engram. |
| `TensorFold 1.3.7` | `Plus-Ten/DeepSeek-V4.1-Flash-1017-TensorFold-EXL3-2.9bpw` (`196.27 GiB` safetensors) & `object-oriented-architects/DeepSeek-V4.1-Flash-1017-EXL3-2.7bpw-TensorFold` (`185.19 GiB` safetensors) | Local capability + size check | **Not evaluated on host (unregistered in installed binary + requires 2× GB10):** The installed `TensorFold 1.3.7` binary (`tensorfold-native capabilities --json` on `nvidia-sm121` CUDA) does not advertise `deepseek_v41` (upstream `1.3.7` documents a separate experimental SM121 CUDA executable that was not installed on this host). Both community `TP=2` EXL3 2.7–2.9 bpw safetensors packs (`185.19` and `196.27 GiB` + `189 GiB` NVMe Engram) also require `2× GB10` rather than `1× GB10`. |
| `Tessera` / `gr8` (EXLR8) | `kindlingai/deepseek-v4.1-flash-exlr8` (`75779f26`, `k3` = `222 GB` backbone + NVMe Engram for `2× GB10`) & `kindlingai/deepseek-v4.1-flash-exlr8-native` (`98076325`, `475.53 GiB`) | Availability | **Not evaluated (engine unavailable on host):** `gr8` was not installed on the qualification host (and the `deepseek-v4.1-flash-exlr8` model card notes trellis-layer engine support is in progress in `kindlingai/gr8`, with `k3` sized for `2× GB10`). |
