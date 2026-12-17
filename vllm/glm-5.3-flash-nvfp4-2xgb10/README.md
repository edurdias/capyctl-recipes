# GLM-5.3-Flash NVFP4 on vLLM 0.34.0 (2× GB10)

Two-node `TP=2, PP=1` deployment of **GLM-5.3-Flash** (320B total / 18B active hybrid linear-attention + sparse-MLA MoE, MIT) using **RedHatAI NVFP4** weights with **native `glm5_next_mtp` (`k=3`)** speculative decoding across two 128 GiB GB10 unified-memory hosts linked over 200GbE dual-rail RoCE RDMA.

> [!NOTE]
> See [comparisons/glm-5.3-flash-engines-gb10](../../comparisons/glm-5.3-flash-engines-gb10/README.md) for the full engine × drafter × quant matrix across 2× GB10 and 1× GB10 (including why SGLang `37bc771d` and vLLM + external DFlash2 are pruned at startup on this architecture).

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.2.3` |
| Engine | `vLLM 0.34.0` (`CUDA 13.0`, `FlashInfer 0.7.3`, `NCCL 2.30.7`, `FLASHINFER_MLA_SPARSE_SM120`, `FLASHINFER_CUTLASS` NVFP4 MoE) |
| Checkpoint | `RedHatAI/GLM-5.3-Flash-NVFP4` @ `6550832d4233ac6159a42a851768349096d8f1ff` (184.26 GiB weights / 184.29 GiB pinned manifest, 10 weight shards + `model_mtp.safetensors`, zero `.py` files, MIT) |
| Speculative decoding | Native `glm5_next_mtp`, `num_speculative_tokens: 3` (weights bundled in `model_mtp.safetensors`) |
| Topology | `tensor_parallel: 2`, `pipeline_parallel: 1` across two GB10 hosts (`121.7 GiB` usable unified memory each, `200GbE` dual-rail ConnectX-7 RoCE) |
| Context & concurrency | `65,536` tokens/request, `max_concurrent_requests: 8`, `6 GiB` KV cache/rank (`398,998` shared KV tokens = `6.09×` 64k, `fp8_ds_mla` KV dtype) |
| Parsers | `tool_call_parser: glm47`, `reasoning_parser: glm47` |

## Prerequisites & Quickstart

1. Enroll two GB10 hosts with a Keystone `0.2.3+` server, with each host's unified `managed_limit` set to at least `112GiB` (`free_reserve: 4GiB`) and `resource_policy.groups.peer_address` set to the private 200GbE RoCE interface address.
2. Register `vLLM 0.34.0` on **both** hosts approving `--speculative-config`:

```bash
keystone engine add /path/to/vllm-0.34.0-venv --approve-option=--speculative-config
```

3. Copy `vllm/glm-5.3-flash-nvfp4-2xgb10/deployment.yaml` and replace `placement.hosts` (`host-a`, `host-b`) with your two enrolled GB10 host names. In Keystone `0.2.3`, omitting `placement.hosts` on `tensor_parallel: 2` requests two GPUs on a single host and is rejected on single-GPU unified-memory GB10 hosts.
4. Deploy from your edited copy (both hosts download and verify the pinned 184.29 GiB manifest / 184.26 GiB weights on first start):

```bash
keystone deploy model --file /path/to/your-deployment.yaml --activate --wait
```

5. Query through the Keystone inference listener (API key passed on stdin so it never appears in process arguments):

```bash
curl -sS http://127.0.0.1:8443/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H @- <<EOF -d '{
    "model": "glm-5.3-flash-nvfp4-2xgb10",
    "messages": [{"role": "user", "content": "What is 17 * 23? Reply with just the number."}],
    "temperature": 0
  }'
Authorization: Bearer $KEYSTONE_API_KEY
EOF
```

> [!TIP]
> On first launch without pre-compiled FlashInfer SM120 kernels, `fused_moe_120` and `sparse_mla_sm120` JIT-compile under `~/.cache/flashinfer/0.7.3/121a/`. Subsequent warm deploys initialize in ~`5–7 min` (`287 s` screening warm deploy; `410 s` qualification cold-restart deploy, measured off-record via deployment wall clock).

## Memory & Interconnect

Measured during the 2026-12-11 Keystone `0.2.3` qualification run (`nvidia-smi` compute-app snapshots and `/sys/class/infiniband/*/ports/1/counters/*`, recorded outside `bench/`):

- **Keystone admission bounds:** `memory: {request: 108GiB, kv_cache: 6GiB, startup: 110GiB}` (`109.2 GiB` ready charge, `111.2 GiB` startup charge per host).
- **Startup observed resident memory:** `106,584 MiB` (`104.1 GiB`) on both `Worker_TP0` and `Worker_TP1`.
- **Max observed resident memory (post-qualification snapshot after C8 + GSM8K-250):** `106,614 MiB` (`104.1 GiB`) on both `Worker_TP0` and `Worker_TP1` (`+30 MiB` over startup).
- **KV cache pool:** `398,998` tokens (`6.09×` 65,536-token context; shared KV pool across up to 8 active streams, from vLLM engine startup log).
- **Dual-rail RoCE RDMA verification:** Both active ConnectX-7 RoCE interfaces carried symmetric collective traffic throughout the qualification run (`+258.3 GB` xmit on rail 1 and `+257.3 GB` xmit on rail 2 across each host, matching rcv bytes on the peer).

## Performance

### Context Sweep (`shardiolabs-bench 0.3.1`, C1)

From [bench/results.json](bench/results.json) and [bench/summary.md](bench/summary.md) (3 runs per context point, `128` output tokens, median reported; charts in [bench/report.html](bench/report.html)):

| Prompt context | Median decode (tok/s) | Prefill (tok/s) | TTFT (s) | TPOT (ms) |
|---:|---:|---:|---:|---:|
| 1k | 27.7 | 1,290 | 0.771 | 36.1 |
| 8k | 29.3 | 1,796 | 4.44 | 34.1 |
| 24k | 33.6 | 1,833 | 13.2 | 29.7 |
| 48k | 31.4 | 1,829 | 26.4 | 31.8 |

### Short-Prompt Concurrency (`shardiolabs-bench 0.3.1`)

From [bench/results.json](bench/results.json) (3 rounds per level, `128` output tokens, median reported):

| Streams | Per-stream decode (tok/s) | Aggregate (tok/s) | TTFT p50 (s) | TTFT p95 (s) | TPOT (ms) |
|---:|---:|---:|---:|---:|---:|
| 1 | 31.8 | 28.9 | 0.421 | 0.429 | 31.5 |
| 2 | 23.0 | 42.3 | 0.477 | 0.491 | 43.5 |
| 4 | 15.7 | 55.8 | 0.538 | 0.853 | 63.8 |
| 8 | 10.9 | 75.7 | 0.953 | 1.85 | 92.0 |

### Shared-Prompt Ladders (10.6k and 30.3k prompts, 300 output tokens)

From [bench/ladder-10k.jsonl](bench/ladder-10k.jsonl) (cold prefill on `10,637` tokens at `1,446 tok/s`; warm rows on `10,644` tokens with `cached_min: 9,216` = `86.6%`) and [bench/ladder-30k.jsonl](bench/ladder-30k.jsonl) (cold prefill on `30,317` tokens at `1,837 tok/s`; warm rows on `30,324` tokens with `cached_min: 27,648` = `91.2%`):

| Prompt | Streams | Slowest stream (tok/s) | Median stream (tok/s) | Aggregate (tok/s) | Cached TTFT med / max (s) |
|---|---:|---:|---:|---:|---:|
| 10.6k | 1 | 29.9 | 29.9 | 27.4 | 0.96 / 0.96 |
| 10.6k | 2 | 18.0 | 18.5 | 33.8 | 1.46 / 1.78 |
| 10.6k | 4 | 13.9 | 14.0 | 48.9 | 2.70 / 3.96 |
| 10.6k | 8 | 8.8 | 9.8 | 66.2 | 4.37 / 6.59 |
| 30.3k | 1 | 28.1 | 28.1 | 24.4 | 1.62 / 1.62 |
| 30.3k | 2 | 19.4 | 21.4 | 35.2 | 2.43 / 3.23 |
| 30.3k | 4 | 12.1 | 13.9 | 44.5 | 4.34 / 6.00 |
| 30.3k | 8 | 8.0 | 10.0 | 59.8 | 7.21 / 12.33 |

During C8 reasoning generation (`GSM8K-250`), off-record vLLM engine logs reported native MTP (`k=3`) mean acceptance lengths of `3.49–3.68` tokens/step (`83–89.5%` draft acceptance, `~95–103 tok/s` aggregate generation throughput).

## Serving Contract & Quality Gates

### Thinking Contract
- **Can thinking be disabled?** `off: false` (`always_on`). The checkpoint's `chat_template.jinja` unconditionally opens a `<think>` reasoning trace.
- **Default state:** thinking ON (`reasoning_effort: "max"`).
- **Verified controls:** `chat_template.jinja` defines `reasoning_effort` levels `low` / `high` / `max` (default `max`). The stored toggle probe explicitly tested `default`, `enable_thinking: false`, `thinking: false`, `reasoning_effort: "low"`, and `reasoning_effort: "none"` (no separate explicit `high` or `max` call): `reasoning_effort: "low"` reduced reasoning length from `73` to `11` characters on the arithmetic probe while keeping clean separation, and every tested mode produced **zero `<think>` tag leakage** into `content` ([bench/contract/thinking-and-prefix24k.json](bench/contract/thinking-and-prefix24k.json)).

### Prefix Caching & Block Alignment
- Because GLM-5.3-Flash combines linear-attention/Mamba layers with sparse MLA, vLLM aligns the KV attention block size to **`4,608` tokens** (with MTP `k=3`; `4,352` tokens without MTP, observed in engine startup logs) so the attention page size matches the Mamba state page size.
- Prompts shorter than `4,608` tokens report `cached_tokens: 0` (see the `2.3k`-token probe in [bench/contract/deployment.json](bench/contract/deployment.json)).
- Prompts above `4,608` tokens cache in exact `4,608`-token increments: a 3-turn `23.7k`-token system-prefix probe achieved **`23,040 / 23,732` (`97.08%`)** on turn 2 and **`23,040 / 23,733` (`97.08%`)** on turn 3, cutting end-to-end turn wall time from `21.1 s` cold to `8.21 s` on turn 2 (which hit the `max_tokens: 256` output cap during reasoning with empty `content`) and `6.67 s` on turn 3 (clean completion) ([bench/contract/thinking-and-prefix24k.json](bench/contract/thinking-and-prefix24k.json)).

### Gate Results

| Check | Result | Source |
|---|---|---|
| Thinking separation (`glm47`) | **PASS** (`391`, `reasoning_len=73`, zero tag leak) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Thinking toggles (`default`, `enable_thinking: false`, `thinking: false`, `reasoning_effort: "low" / "none"`) | **PASS** (`always_on`, zero tag leak across all tested modes; `low` shortens reasoning) | [bench/contract/thinking-and-prefix24k.json](bench/contract/thinking-and-prefix24k.json) |
| Tool calling (`glm47`) | **PASS** (`get_weather({"city":"Lisbon","unit":"celsius"})`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| JSON Schema `response_format` | **PASS** (valid schema-conforming JSON) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Prefix cache (23.7k multi-turn) | **PASS** (`97.08%` cached: `23,040 / 23,732` turn 2, `23,040 / 23,733` turn 3) | [bench/contract/thinking-and-prefix24k.json](bench/contract/thinking-and-prefix24k.json) |
| Long-context needle retrieval (46,509 tok) | **PASS** (`ORBIT-9481-COBALT`, `26.5 s` TTFT) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| **Tools-30** *(CLI invocation: `C4`, `max_tokens: 4096`, not recorded inside JSON)* | **30 / 30** (`valid_json: 30, right_function: 30, required_present: 30`) | [bench/accuracy-tools.json](bench/accuracy-tools.json) |
| **GSM8K-250** (`max_tokens: 8192`; *CLI concurrency `C8` not recorded inside JSON*) | **244 / 250 (97.6%)** (`truncated: 0, errors: 0`) | [bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json) |
