# GLM-5.3-Flash UD-Q2_K_XL on llama.cpp v1.1.0 (1× GB10)

Single-node deployment of **GLM-5.3-Flash** (320B total / 18B active hybrid linear-attention + sparse-MLA MoE, MIT) on one 128 GiB GB10 unified-memory host using **Unsloth `UD-Q2_K_XL`** (`101.25 GiB` / `108,720,071,552` bytes across 4 GGUF shards), all layers resident on GPU, `Q8_0` KV cache, `4` concurrent streams × `32k` context.

> [!NOTE]
> See [comparisons/glm-5.3-flash-engines-gb10](../../comparisons/glm-5.3-flash-engines-gb10/README.md) for the full 2× GB10 vs 1× GB10 matrix (including why DFlash2 GGUF is pruned on `llama.cpp v1.1.0` and when to step up to [vllm/glm-5.3-flash-nvfp4-2xgb10](../../vllm/glm-5.3-flash-nvfp4-2xgb10/README.md)).

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.2.3` |
| Engine | `llama.cpp v1.1.0` (commit `1715275`, CUDA 13.0) |
| Checkpoint | `unsloth/GLM-5.3-Flash-GGUF` @ `a38483c8cd5df544f53d70fb281afe97369d5ab6` (`UD-Q2_K_XL`, 4 shards, `101.25 GiB` / `108,720,071,552` bytes, MIT) |
| Hardware | One GB10 unified-memory host (`121.7 GiB` usable unified memory) |
| Context & concurrency | `32,768` tokens/slot × `4` slots (`Q8_0` KV cache, `--flash-attn on`) |
| Tool & reasoning flags | `--jinja --reasoning-format auto` |

Recommended client-side sampling defaults (kept out of `extra_args` so callers can override per request): `temperature: 0.7–1.0`, `top_p: 0.95` for general chat/reasoning; `temperature: 0` for deterministic tool calling and math verification.

## Prerequisites & Quickstart

1. Build `llama-server` from `llama.cpp v1.1.0` (commit `1715275`) with CUDA enabled and register it:

```bash
keystone engine add /path/to/llama.cpp-v1.1.0/build/bin/llama-server
```

2. Ensure the host's unified `managed_limit` is at least `112GiB` (`free_reserve: 4GiB`).
3. Deploy (downloads and verifies the four pinned `UD-Q2_K_XL` shards on first start):

```bash
keystone deploy model --file llamacpp/glm-5.3-flash-q2kxl-gb10/deployment.yaml --activate --wait
```

4. Query through the Keystone inference listener (API key passed on stdin):

```bash
curl -sS http://127.0.0.1:8443/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H @- <<EOF -d '{
    "model": "glm-5.3-flash-q2kxl-gb10",
    "messages": [{"role": "user", "content": "What is 17 * 23? Reply with just the number."}],
    "temperature": 0
  }'
Authorization: Bearer $KEYSTONE_API_KEY
EOF
```

## Memory & Startup

Measured through Keystone `0.2.3` on 2026-12-11 (`nvidia-smi` and `free -h` snapshots recorded outside `bench/`):

- **Keystone admission bounds:** `memory: {request: 109GiB, kv_cache: 4GiB, startup: 110GiB}` (`110.2 GiB` ready charge, `111.2 GiB` startup charge).
- **Warm ready wall time:** `150 s` from warm local model store including Shardio Labs checkpoint digest verification (off-record wall-clock timing; cold-download ready time was not measured).
- **Startup observed resident memory:** `103,878 MiB` (`101.4 GiB` GPU/unified), leaving `13 GiB` available system memory (`108 GiB` total used of `121 GiB`).
- **Max observed resident memory (post-qualification snapshot after GSM8K-250 + HumanEval-164):** `103,930 MiB` (`101.5 GiB` GPU/unified, `+52 MiB` over startup), leaving `12 GiB` available system memory.

## Performance

### Context Sweep (`shardiolabs-bench 0.3.1`, C1)

From [bench/results.json](bench/results.json) and [bench/summary.md](bench/summary.md) (3 runs per context point, `128` output tokens, median reported; charts in [bench/report.html](bench/report.html)):

| Prompt context | Median decode (tok/s) | Prefill (tok/s) | TTFT (s) | TPOT (ms) |
|---:|---:|---:|---:|---:|
| 1k | 18.7 | 397 | 2.54 | 53.4 |
| 8k | 18.4 | 491 | 16.2 | 54.3 |
| 24k | 17.7 | 436 | 55.5 | 56.4 |

### Short-Prompt Concurrency (`shardiolabs-bench 0.3.1`)

From [bench/results.json](bench/results.json) (3 rounds per level, `128` output tokens, median reported):

| Streams | Per-stream decode (tok/s) | Aggregate (tok/s) | TTFT p50 (s) | TTFT p95 (s) | TPOT (ms) |
|---:|---:|---:|---:|---:|---:|
| 1 | 18.8 | 17.4 | 0.592 | 0.604 | 53.1 |
| 2 | 14.5 | 25.8 | 1.07 | 1.22 | 68.7 |
| 4 | 9.65 | 33.3 | 2.15 | 2.25 | 104 |

### Shared-Prompt Ladder (10.6k prompt, 300 output tokens)

From [bench/ladder-10k.jsonl](bench/ladder-10k.jsonl) (cold prefill on `10,637` tokens at `453 tok/s`, cold TTFT `23.46 s`; warm rows on `10,644` tokens):

| Streams | Slowest stream (tok/s) | Median stream (tok/s) | Aggregate (tok/s) | Cached tokens (`cached_min`) | TTFT med / max (s) |
|---:|---:|---:|---:|---:|---:|
| 1 | 18.3 | 18.3 | 17.8 | 10,620 (`99.8%`) | 0.52 / 0.52 |
| 2 | 8.3 | 11.2 | 13.3 | 0 *(at least one cold slot)* | 16.30 / 23.84 |
| 4 | 8.1 | 8.7 | 15.1 | 0 *(at least one cold slot)* | 45.07 / 48.12 |

Note that `llama.cpp` caches prompts per slot rather than globally across slots; turn-over-turn single-stream reuse hits `99.8%` (`0.52 s` TTFT), while `cached_min: 0` at C2 and C4 shows at least one concurrent stream hit a cold slot and prefilled independently.

## Serving Contract & Quality Gates

### Thinking Contract
- **Can thinking be disabled?** `off: false` (`always_on`). The model's embedded Jinja template opens `<think>` unconditionally; `--reasoning-format auto` cleanly separates `reasoning_content` from `content` with zero tag leakage.

### Gate Results

| Check | Result | Source |
|---|---|---|
| Thinking separation (`--reasoning-format auto`) | **PASS** (`391`, `reasoning_len=73`, zero tag leak) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Tool calling (`--jinja`) | **PASS** (`get_weather({"city":"Lisbon","unit":"celsius"})`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| JSON Schema `response_format` | **PASS** (valid schema-conforming JSON) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Prefix cache (2.3k multi-turn) | **PASS** (`99.08%` cached, `2,259 / 2,280`, `9.52×` TTFT speedup: `5.38 s → 0.566 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Long-context needle retrieval (23,248 tok) | **PASS** (`ORBIT-9481-COBALT`, `54.8 s` TTFT) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| **Tools-30** *(CLI invocation: `C4`, `max_tokens: 4096`, not recorded inside JSON)* | **30 / 30** (`valid_json: 30, right_function: 30, required_present: 30`) | [bench/accuracy-tools.json](bench/accuracy-tools.json) |
| **GSM8K-250** (`max_tokens: 8192`; *CLI concurrency `C4` not recorded inside JSON*) | **243 / 250 (97.2%)** (`truncated: 2, errors: 0`) | [bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json) |
| **HumanEval-164** (`C4`, `max_tokens: 8192`) | **145 / 164 (88.4%)** (`145 / 147` non-truncated; `17` hit the `8,192`-token cap under always-on reasoning, `errors: 0`) | [bench/accuracy-humaneval.json](bench/accuracy-humaneval.json) |

> [!TIP]
> Because `GLM-5.3-Flash` uses always-on `max` reasoning, `17` of the `19` misses on `HumanEval-164` at `max_tokens: 8192` were `finish_reason: "length"` truncations (`145 / 147` completed problems passed). Raising `max_tokens` (e.g., to `16384`, untested here) is a reasonable mitigation for long algorithmic coding tasks.
