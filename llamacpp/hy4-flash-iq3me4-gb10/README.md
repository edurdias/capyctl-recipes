# Hy4-Flash IQ3_M-E4 on llama.cpp v1.1.0 (1× GB10)

Single-node deployment of **Hy4-Flash** (`220B` total: `156B` MoE + `64B` Engram / `12B` active, Tencent Hy License) on one `128 GB` GB10 unified-memory host using **Xylolabs `IQ3_M-E4`** (`100.70 GiB` / `108,133,303,168` bytes across 2 GGUF shards: 3-bit `IQ3_M` MoE + 4-bit `IQ4_NL` Engram table, zero `.py` files), `1` stream × `64k` (`65,536`-token) context, `Q8_0` KV cache.

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.2.3` |
| Engine | `llama.cpp v1.1.0` (commit `1715275`, CUDA 13.0) |
| Checkpoint | `Xylolabs/Hy4-flash-GGUF` @ `aafd218c42fb32aa8c47089b9c67b5c09bf90e60` (`Hy4-flash-IQ3_M-E4`, 2 shards, `100.70 GiB` / `108,133,303,168` bytes, Tencent Hy License, zero `.py` files) |
| Hardware | One NVIDIA GB10 unified-memory host (`121.7 GiB` usable unified memory) |
| Context & concurrency | `65,536` tokens × `1` slot (`Q8_0` KV cache, `--flash-attn on`) |
| Tool & reasoning flags | `--jinja --reasoning-format auto` |
| Measured | `2026-12-12` |

Recommended client-side sampling defaults (kept out of `extra_args` so callers can override per request): `temperature: 0.7`, `top_p: 0.95` for general chat/reasoning; `temperature: 0` for deterministic tool calling, coding, and math verification.

## Prerequisites & Quickstart

1. Build `llama-server` from `llama.cpp v1.1.0` (commit `1715275`) with CUDA enabled (`-DGGML_CUDA=ON`) and register it:

```bash
keystone engine add /path/to/llama.cpp-v1.1.0/build/bin/llama-server
```

2. Ensure the host's unified memory policy allows at least `managed_limit: 112GiB` with `free_reserve: 4GiB`.
3. Deploy (downloads and verifies the two pinned `IQ3_M-E4` shards on first start):

```bash
keystone deploy model --file llamacpp/hy4-flash-iq3me4-gb10/deployment.yaml --activate --wait
```

4. Query through the Keystone inference listener (API key passed on stdin):

```bash
curl -sS http://127.0.0.1:8443/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H @- <<EOF -d '{
    "model": "hy4-flash-iq3me4-gb10",
    "messages": [{"role": "user", "content": "What is 17 * 23? Reply with the number only."}],
    "temperature": 0
  }'
Authorization: Bearer $KEYSTONE_API_KEY
EOF
```

## Memory & Startup

- **Keystone admission bounds:** `memory: {request: 108GiB, kv_cache: 4GiB, startup: 109GiB}` (`110.2 GiB` startup charge).
- **Max sampled unified system memory (`bench/data.csv`, `max(max)` across all sweep points):** **`110.074 GiB`** (`110.1 GiB` of `121.7 GiB` usable unified memory, leaving `~11.6 GiB` OS headroom).
- **Operator observations recorded outside `bench/`** (`nvidia-smi`, `free -h`, wall-clock deploy timer, and engine startup log):
  - **Warm ready wall time:** `172 s` from warm local model store including Shardio Labs checkpoint digest verification (`96.9 s` `llama-server` model load time; cold-download ready time was not measured separately).
  - **Startup `nvidia-smi` GPU process memory:** `71,082 MiB` (`69.42 GiB`), with the `33.19 GiB` Engram table placed in host unified RAM (`free -h`: `108 GiB` total used, `12 GiB` available).
  - **Post-qualification `nvidia-smi` GPU process memory** (after full context sweep + Tools-30 + GSM8K-250 + HumanEval-164): `71,160 MiB` (`69.49 GiB`, `+78 MiB` over startup; `free -h`: `109 GiB` total used, `12 GiB` available).

> [!NOTE]
> **Why `max_concurrent_requests: 1` on Keystone `0.2.3`:** In `llama.cpp v1.1.0` (`src/llama-context.cpp`), `hy_v4_flash` automatically overrides `--no-kv-unified` and forces `cparams.kv_unified = true` whenever `n_seq_max > 1` (`hy_v4_flash needs a unified KV cache, the sequences share n_ctx`). When `4×32k` was deployed through Keystone `0.2.3`, `llama-server` loaded all `100.70 GiB` + `131,072` KV tokens cleanly in `103 s`, but reported `/v1/models` `meta.n_ctx = 131072` (unified pool) rather than `32768` per slot, which Keystone `0.2.3` rejected with `effective_args_mismatch: llama-server reports n_ctx Some(131072) (n_ctx_train Some(1048576)), keystone rendered a slot window of 32768`. With `max_concurrent_requests: 1`, `n_ctx == context_length` (`65,536`), passing Keystone `0.2.3` admission and readiness cleanly with `12 GiB` OS headroom.

## Performance

### Context Sweep (`shardiolabs-bench 0.3.1`, C1)

From [bench/results.json](bench/results.json), [bench/summary.md](bench/summary.md), and [bench/data.csv](bench/data.csv) (3 runs per context point, `128` output tokens, `temperature: 0`, median reported; charts in [bench/report.html](bench/report.html)):

| Prompt context | Median decode (tok/s) | Prefill (tok/s) | TTFT (s) | TPOT (ms) | Sampled unified memory med / max (GiB) |
|---:|---:|---:|---:|---:|---:|
| 0.5k | 17.9 | 475 | 1.07 | 55.8 | 109.14 / 109.14 |
| 1k | 17.6 | 583 | 1.71 | 56.7 | 109.16 / 109.17 |
| 2k | 17.1 | 655 | 3.09 | 58.4 | 109.98 / 109.99 |
| 4k | 16.5 | 659 | 6.12 | 60.6 | 109.15 / 109.19 |
| 8k | 15.3 | 649 | 12.3 | 65.2 | 109.19 / 109.90 |
| 16k | 13.5 | 619 | 25.8 | 74.3 | 110.06 / 110.07 |
| 30k | 10.9 | 614 | 49.0 | 91.5 | 110.05 / 110.07 |

![Context decode speed](bench/charts/context-decode_tps.png)

### Single-Stream Sustained Generation (`shardiolabs-bench 0.3.1`, C1)

From [bench/results.json](bench/results.json) (3 rounds, `512` output tokens, `temperature: 0`, median reported):

| Streams | Per-stream decode (tok/s) | Aggregate (tok/s) | TTFT p50 (s) | TTFT p95 (s) | TPOT (ms) | Sampled unified memory med / max (GiB) |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 18.1 | 17.9 | 0.397 | 0.398 | 55.2 | 109.20 / 110.05 |

## Serving Contract & Quality Gates

### Thinking Contract
- **Can thinking be disabled?** **Yes**, per request via Hy4-Flash's native Jinja `reasoning_effort` parameter (`"no_think"`, `"high"` [default], `"max"`). Passing `"reasoning_effort": "no_think"` (or `chat_template_kwargs: {"reasoning_effort": "no_think"}`) disables thinking cleanly (`reasoning_len = 0`, zero tag leakage). With default thinking (`"high"`), `--reasoning-format auto` cleanly separates `reasoning_content` from `content` with zero `<think>` tag leakage.

### Gate Results

| Check | Result | Source |
|---|---|---|
| Thinking ON (`--reasoning-format auto`, default `high`) | **PASS** (`391`, `reasoning_len=133`, zero tag leak) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Thinking OFF (`reasoning_effort: "no_think"`) | **PASS** (`399`, `reasoning_len=0`, zero tag leak, `0.369 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Tool calling (`--jinja`) | **PASS** (`finish_reason: "tool_calls"`, `get_weather({"city":"Lisbon","unit":"celsius"})`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| JSON Schema `response_format` | **PASS** (valid schema-conforming JSON under default thinking) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Prefix cache (2.4k multi-turn) | **PASS** (`98.93%` / `98.90%` cached, `2,403 / 2,429`, `12.39×` TTFT speedup: `3.983 s → 0.321 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Long-context needle retrieval (`30,480` tok) | **PASS** (`ORBIT-9481-COBALT`, `50.79 s` TTFT) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| **Tools-30** (`C1`, `max_tokens: 4096`, `temperature: 0`) | **28 / 30 (93.3%)** (`0` errors, `0` truncated; 2 cases returned `stop` without calling a tool; all 28 emitted tool calls had valid JSON, right function, and required arguments) | [bench/accuracy-tools.json](bench/accuracy-tools.json) |
| **GSM8K-250** (`C1`, `max_tokens: 8192`, `temperature: 0`, default `high` thinking) | **242 / 250 (96.8%)** (`0` errors, `0` truncated) | [bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json) |
| **HumanEval-164** (`C1`, `max_tokens: 8192`, `temperature: 0`, default `high` thinking) | **159 / 164 (97.0%)** (`159 / 160` = `99.4%` non-truncated; `4` hit the `8,192`-token cap, `0` errors) | [bench/accuracy-humaneval.json](bench/accuracy-humaneval.json) |

## Engine, Checkpoint & Drafter Evaluation Matrix (1× GB10)

Every available engine, checkpoint family, and drafter path for `Hy4-Flash` (`model_type: hy_v4_flash`) was evaluated on 1× GB10 (`121.7 GiB` usable unified memory) before shipping this recipe:

| Engine | Checkpoint / Drafter | Stage | Outcome & Exact Evidence |
|---|---|---|---|
| **`llama.cpp v1.1.0` (`1715275`)** | **`Xylolabs/Hy4-flash-GGUF` `IQ3_M-E4`** (`100.70 GiB`, no drafter) | **Qualified & shipped** | **1× GB10 winner:** `110.074 GiB` max sampled unified memory (`12 GiB` free OS headroom), `1×64k` `Q8_0` KV, `17.9–10.9 tok/s` across `0.5k–30k`, `475–659 tok/s` prefill, 6/6 contract, GSM8K `242/250 (96.8%)`, Tools `28/30 (93.3%)`, HumanEval `159/164 (97.0%)`. |
| `llama.cpp v1.1.0` (`1715275`) | `Xylolabs/Hy4-flash-GGUF` `IQ2_M-E4` (`85.59 GiB`) | Fit / Quality | **Pruned (unnecessary):** `IQ3_M-E4` already fits 1× GB10 with `12 GiB` available OS headroom at `64k` context (and the `C1` cap on Keystone `0.2.3` is an architectural `kv_unified` mismatch, not a memory bound), while `IQ3_M-E4` has substantially lower WikiText-2 KL divergence (`0.4028` vs `0.6412`). |
| `llama.cpp v1.1.0` (`1715275`) | Native MTP (`nextn` block) | Support | **Pruned (engine support):** Explicitly unimplemented in `llama.cpp v1.1.0` (`src/models/hy-v4-flash.cpp`: `// the MTP block is not supported yet, its tensors are skipped`, loaded with `TENSOR_SKIP \| TENSOR_NOT_REQUIRED`), and omitted from Xylolabs GGUFs. |
| `llama.cpp v1.1.0` (`1715275`) | `AngelSlim/Hy4-flash-GGUF` `hy4-flash_dfly_Q8_0.gguf` (`0.84 GiB`, `c50d4dd3`) | Load screen | **Pruned (engine support + Keystone):** Direct `llama-server` load fails immediately with `error loading model: unknown model architecture: 'hy_v4_next_dfly'` (a Strata-specific drafter architecture). Separately, Keystone `0.2.3` rejects external `model.draft` for `llama.cpp`. |
| `TensorFold 1.3.7` / `1.4.2` | `nace-ai/Hy4-flash-MLX-3.1bit` (`79.59 GiB`, `7a1084a2`) & `TensorFold/Hy4-flash-MLX-4bit-MTP` (`120.95 GiB`, `dd375b3d`) | Support / Fit | **Pruned for 1× GB10 (CUDA support + single-host fit):** Installed `TensorFold 1.3.7` rejects `hy_v4_flash` on CUDA (`tensorfold-native info`: `no registered Zig family serves model_type hy_v4_flash`; `tensorfold-native serve`: `tensorfold: the native CUDA engine has no backend for hy_v4_flash checkpoints yet`). Latest `TensorFold 1.4.2` `capabilities --json` on `nvidia-sm121` CUDA lists `hy_v4_flash: ["fp8-block128"]`; its single-rank FP8 backbone alone is `147.58 GiB` (exceeding 1× GB10's `121.7 GiB` usable memory), while MLX `hy_v4_flash` serving is Metal-only. *(Note: `TensorFold 1.4.2` documents two-GB10 `TP=2` serving of FP8 at `80.09 GiB/rank` with NVMe-backed Engram and a ModelOpt NVFP4 `TP=2` path — deferred to multi-host work.)* |
| `vLLM 0.34.0` | `Avifenesh/Hy4-flash-NVFP4` (`150.03 GiB`, `f9eac06c`) & `tencent/Hy4-flash-FP8` (`267.37 GiB`) | Support + Fit | **Pruned (engine support + 1× GB10 fit):** `vLLM 0.34.0` registers only non-flash `HYV4ForCausalLM` (`vllm.models.hy_v4`, no `HYV4FlashForConditionalGeneration` / `HYV4FlashForCausalLM` / Engram support). Both checkpoints also exceed 1× GB10 (`121.7 GiB` usable memory; `150.03 GiB` NVFP4 requires 2× GB10 once upstream `hy_v4_flash` support lands). |
| `SGLang 0.0.0.dev1+g37bc771d2` | `Avifenesh/Hy4-flash-NVFP4` (`150.03 GiB`) & `tencent/Hy4-flash-FP8` (`267.37 GiB`) | Support + Fit | **Pruned (engine support + 1× GB10 fit):** Registers only non-flash `HYV4ForCausalLM` (`hunyuan_v4.py`, zero `engram` / `hy_v4_flash` support), and neither checkpoint fits 1× GB10. |
| `Tessera` / `gr8` (EXLR8) | `kindlingai/Hy4-flash-exlr8-k2-k3-k4` (`af09847a`) | Availability | **Not evaluated (engine unavailable on host):** Upstream `gr8` documents a bare-metal build and `k4` serving on 1× GB10 with NVMe-backed Engram, but `gr8` was not installed on the qualification host during this run (`k2` alone totals `122.3 GiB` stored weights including `78.68 GiB` Engram, relying on NVMe Engram streaming rather than all-in-RAM serving). |
