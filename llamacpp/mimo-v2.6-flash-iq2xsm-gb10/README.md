# MiMo-V2.6-Flash IQ2_XS_M-v2.1 on llama.cpp v1.1.0 (1× GB10)

Single-host deployment of **MiMo-V2.6-Flash-RL** (309B total / 15B active hybrid SWA + global-attention MoE, MIT) on a single 128 GiB GB10 unified-memory machine (`121.7 GiB` usable) using **TrevorJS imatrix-calibrated `IQ2_XS_M-v2.1`** (`91.91 GiB`, 10 shards, MIT) with **`llama.cpp v1.1.0`** (`1715275`) — `4 × 32k` context slots with all layers resident on GPU and default F16 KV cache.

> [!NOTE]
> See [comparisons/mimo-v2.6-flash-engines-gb10](../../comparisons/mimo-v2.6-flash-engines-gb10/README.md) for the full comparison against the 2× GB10 MXFP4/FP8 deployments (`vLLM 0.34.0` + Marlin + native MTP `k=1`, and `SGLang` Marlin), plus why `ggml-org` `Q2_K` (`117.69 GiB`) does not fit 1× GB10 cleanly and why `kv_cache_dtype: q8_0` is omitted on `mimo2`.

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.2.3` |
| Engine | `llama.cpp v1.1.0` (`build 1, commit 1715275`, CUDA, `--flash-attn on --batch-size 2048 --ubatch-size 2048 --jinja --reasoning-format auto`) |
| Checkpoint | `TrevorJS/MiMo-V2.6-Flash-RL-GGUF` @ `dce9d8c8e576159b1e21c849b494fd1e4e550da2` (`MiMo-V2.6-Flash-RL-IQ2_XS_M-v2.1`, `91.91 GiB` across 10 shards, imatrix-calibrated mixed precision: `IQ2_XS`/`IQ2_S` routed experts, `Q6_K` layer-47 experts/output/dense FFN, `IQ4_XS` attention, `Q8_0` embeddings; MIT) |
| Speculative decoding | None (stock `llama.cpp v1.1.0` does not run MiMo DFlash; Keystone `0.2.3` rejects external `model.draft` for `llama.cpp`) |
| Hardware | 1× NVIDIA GB10 (`121.7 GiB` usable unified memory) |
| Context & concurrency | `32,768` tokens/slot × `4` concurrent slots (`131,072` total context), default F16 KV cache (only 9 of 48 layers are global attention; 39 are SWA-128) |
| Parsers | Native Jinja chat template (`--jinja --reasoning-format auto`) |

> [!IMPORTANT]
> **Why default F16 KV cache instead of `q8_0`:** In `llama.cpp v1.1.0` (`1715275`), setting `kv_cache_dtype: q8_0` on `mimo2` (which has uneven K/V head dimensions `d_k=192, d_v=128`) aborts during `llama_context::graph_reserve` (`ggml-impl.h:337` hash-table overflow inside `ggml_backend_sched_split_graph`). Because only 9 of 48 layers use global attention (`22.5 KiB/token` at F16), default F16 KV fits all `4 × 32k` slots in `~2.7 GiB` while leaving `18 GiB` of host RAM available.

## Prerequisites & Quickstart

1. Register `llama-server` built from `llama.cpp v1.1.0` (`1715275`) with CUDA:

```bash
keystone engine add /path/to/llamacpp-v1.1.0/build/bin/llama-server
```

2. Ensure the host's unified `managed_limit` is at least `112GiB` (`free_reserve: 4GiB`).
3. Deploy (downloads and verifies all ten pinned `IQ2_XS_M-v2.1` shards, `91.91 GiB`):

```bash
keystone deploy model --file llamacpp/mimo-v2.6-flash-iq2xsm-gb10/deployment.yaml --activate --wait
```

4. Query through the Keystone inference listener (API key passed on stdin so it never appears in process arguments):

```bash
curl -sS http://127.0.0.1:8443/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H @- <<EOF -d '{
    "model": "mimo-v2.6-flash-iq2xsm-gb10",
    "messages": [{"role": "user", "content": "What is 17 * 23? Reply with just the number."}],
    "temperature": 0
  }'
Authorization: Bearer $KEYSTONE_API_KEY
EOF
```

## Memory & Startup

Operator observations recorded outside `bench/` during the 2026-12-12 Keystone `0.2.3` qualification run (`nvidia-smi` compute-app snapshots and `free -h`):

- **Keystone admission bounds:** `memory: {request: 102GiB, kv_cache: 4GiB, startup: 106GiB}` (`103.2 GiB` ready charge, `107.2 GiB` startup charge).
- **Warm ready wall time:** `105 s` end-to-end deploy + activate.
- **Startup observed resident memory:** `98,430 MiB` (`96.1 GiB`, `19 GiB` host RAM available).
- **Max observed resident memory (post-qualification after 10.5k ladder + `shardiolabs-bench` + Tools-30 + GSM8K-250 + HumanEval-164):** `98,544 MiB` (`96.2 GiB`, `+114 MiB` over startup, `18 GiB` host RAM available).

## Performance

### Context Sweep (`shardiolabs-bench 0.3.1`, C1)

From [bench/results.json](bench/results.json) and [bench/summary.md](bench/summary.md) (3 runs per context point, `128` output tokens, median reported; charts in [bench/report.html](bench/report.html)):

| Prompt context | Median decode (tok/s) | Prefill (tok/s) | TTFT (s) | TPOT (ms) |
|---:|---:|---:|---:|---:|
| 1k | 30.5 | 612 | 1.63 | 32.8 |
| 8k | 28.9 | 794 | 10.1 | 34.7 |
| 24k | 27.5 | 775 | 31.2 | 36.4 |

### Short-Prompt Concurrency (`shardiolabs-bench 0.3.1`)

From [bench/results.json](bench/results.json) (3 rounds per level, `128` output tokens, median reported):

| Streams | Per-stream decode (tok/s) | Aggregate (tok/s) | TTFT p50 (s) | TTFT p95 (s) | TPOT (ms) |
|---:|---:|---:|---:|---:|---:|
| 1 | 31.5 | 28.8 | 0.410 | 0.426 | 31.7 |
| 2 | 15.3 | 28.1 | 0.781 | 0.821 | 65.4 |
| 4 | 13.5 | 47.9 | 1.26 | 1.34 | 74.1 |

### 10.5k Shared-Prompt Ladder (300 output tokens)

From [bench/ladder-10k.jsonl](bench/ladder-10k.jsonl) (cold prefill on `10,500` tokens at `758 tok/s`, `13.85 s` TTFT; single-stream warm row on `10,528` tokens cached `10,492` = `99.7%` at `0.41 s` TTFT; concurrent `C2`/`C4` slots do not share KV cache across slots, so additional slots prefill cold):

| Streams | Slowest stream (tok/s) | Median stream (tok/s) | Aggregate (tok/s) | TTFT med / max (s) |
|---:|---:|---:|---:|---:|
| 1 | 28.5 | 28.5 | 27.5 | 0.41 / 0.41 |
| 2 | 12.5 | 16.2 | 20.1 | 10.18 / 14.78 |
| 4 | 11.2 | 12.6 | 23.2 | 27.84 / 28.28 |

## Serving Contract & Quality Gates

### Thinking Contract
- **Can thinking be disabled?** `off: true` via `chat_template_kwargs: {"enable_thinking": false}` (renders `<think></think>`).
- **Default state:** thinking ON (`--jinja --reasoning-format auto`).
- **Verified controls:** Both default thinking-ON (`391`, `reasoning_len=13`, zero `<think>` leak) and thinking-OFF (`enable_thinking: false` → `399`, `reasoning_len=0`, zero tag leak) pass cleanly ([bench/contract/deployment.json](bench/contract/deployment.json)).

### Gate Results

| Check | Result | Source |
|---|---|---|
| Thinking separation (`--reasoning-format auto`) | **PASS** (`391`, `reasoning_len=13`, zero tag leak) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Thinking OFF (`enable_thinking: false`) | **PASS** (`399`, `reasoning_len=0`, zero tag leak) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Tool calling (`--jinja`) | **PASS** (`get_weather({"city":"Lisbon","unit":"celsius"})`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| JSON Schema `response_format` | **PASS** (valid schema-conforming JSON) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Prefix cache (2.4k multi-turn) | **PASS** (`99.25%` cached: `2,379 / 2,397` turn 3, `11.37×` TTFT speedup) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Long-context needle retrieval (23,828 tok) | **PASS** (`ORBIT-9481-COBALT`, `31.56 s` TTFT) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| **Tools-30** *(CLI: `C4`, `max_tokens: 4096`)* | **28 / 30 (93.3%)** (`valid_json: 28, right_function: 28, required_present: 28`) | [bench/accuracy-tools.json](bench/accuracy-tools.json) |
| **GSM8K-250** (`max_tokens: 8192`; *CLI concurrency `C4`*) | **245 / 250 (98.0%)** (`truncated: 0, errors: 0`) | [bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json) |
| **HumanEval-164** (`max_tokens: 8192`, `C4`, streaming) | **150 / 164 (91.5%)** (`150 / 162 = 92.6%` non-truncated, `truncated: 2, errors: 0`) | [bench/accuracy-humaneval.json](bench/accuracy-humaneval.json) |
