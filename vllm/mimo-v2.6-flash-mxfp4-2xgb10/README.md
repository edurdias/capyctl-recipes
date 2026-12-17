# MiMo-V2.6-Flash MXFP4/FP8 on vLLM 0.34.0 (2× GB10)

Two-node `TP=2, PP=1` deployment of **MiMo-V2.6-Flash-RL** (309B total / 15B active hybrid SWA + global-attention MoE, MIT) using Xiaomi's native **MXFP4/FP8** weights (`quant_method: "fp8"`, `store_dtype: "mxfp4"`) with the **Marlin MXFP4 MoE backend (`--moe-backend marlin`)** and **native single-step MTP (`{"method":"mtp","num_speculative_tokens":1}`)** across two 128 GiB GB10 unified-memory hosts linked over 200GbE dual-rail RoCE RDMA.

> [!NOTE]
> See [comparisons/mimo-v2.6-flash-engines-gb10](../../comparisons/mimo-v2.6-flash-engines-gb10/README.md) for the full engine × MoE backend × drafter × quant matrix across 2× GB10 and 1× GB10 (including why `--moe-backend marlin` + native `mtp` `k=1` beats vLLM's default `DEEPGEMM_MXFP4` by `+47%` C1 stream decode / `+68%` C8 aggregate, beats `SGLang` Marlin on decode throughput across all concurrency levels with `2.57×` faster startup and `4.5×` larger KV pool, and why Marlin `k=2`, DeepGEMM `k=3`, SGLang multi-layer EAGLE, and bundled DFlash are not selected).

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.2.3` |
| Engine | `vLLM 0.34.0` (`CUDA 13.0`, `NCCL 2.30.7`, `TRITON_ATTN_DIFFKV` attention, `MARLIN` MXFP4 MoE via `--moe-backend marlin`, `DeepGemmFp8BlockScaledMMKernel` for FP8 dense linears) |
| Checkpoint | `XiaomiMiMo/MiMo-V2.6-Flash-RL` @ `9ab15d2b55a7c40b0886b26ca22ef3b52f1d9f92` (`161.08 GiB` pinned manifest / `161.06 GiB` weights: 64 main shards + `model_mtp.safetensors` + 9 config/tokenizer files + `configuration_mimo_v2.py`; `modeling_mimo_v2.py`, `dflash/`, and `audio_tokenizer/` excluded; MIT) |
| Speculative decoding | Native `mtp`, `num_speculative_tokens: 1` (weights bundled in `model_mtp.safetensors`; `90.24%` cumulative acceptance = `1.902` tokens/step across the full qualification run) |
| Topology | `tensor_parallel: 2`, `pipeline_parallel: 1` across two GB10 hosts (`121.7 GiB` usable unified memory each, `200GbE` dual-rail ConnectX-7 RoCE) |
| Context & concurrency | `131,072` tokens/request, `max_concurrent_requests: 8`, `10 GiB` KV cache/rank (`702,233` shared KV tokens = `5.36×` 128k; only 9 of 48 layers are global attention, 39 are SWA-128) |
| Parsers | `tool_call_parser: mimo`, `reasoning_parser: mimo` |

> [!IMPORTANT]
> **`trust_remote_code: true` scope:** `config.json` sets `"model_type": "mimo_v2"` with `auto_map.AutoConfig` pointing to `configuration_mimo_v2.py`, whereas `transformers` only maps `"mimo_v2_flash"` and `vLLM 0.34.0`'s `_CONFIG_REGISTRY` does not yet register `"mimo_v2"`. Only the 10 KB `configuration_mimo_v2.py` (`PretrainedConfig` subclass) is pinned in `model.source.files`; `modeling_mimo_v2.py` and `dflash/dflash.py` are excluded because vLLM executes its native `MiMoV2OmniForCausalLM` and `MiMoV2MTPModel` implementations.

## Prerequisites & Quickstart

1. Enroll two GB10 hosts with a Keystone `0.2.3+` server, with each host's unified `managed_limit` set to at least `112GiB` (`free_reserve: 4GiB`) and `resource_policy.groups.peer_address` set to the private 200GbE RoCE interface address.
2. Register `vLLM 0.34.0` on **both** hosts allowing the remote config class and approving `--speculative-config`:

```bash
keystone engine add /path/to/vllm-0.34.0-venv \
  --allow-remote-code \
  --approve-option=--speculative-config
```

3. Copy `vllm/mimo-v2.6-flash-mxfp4-2xgb10/deployment.yaml` and replace `placement.hosts` (`host-a`, `host-b`) with your two enrolled GB10 host names. In Keystone `0.2.3`, omitting `placement.hosts` on `tensor_parallel: 2` requests two GPUs on a single host and is rejected on single-GPU unified-memory GB10 hosts.
4. Deploy from your edited copy (both hosts download and verify the pinned `161.08 GiB` manifest / `161.06 GiB` weights on first start):

```bash
keystone deploy model --file /path/to/your-deployment.yaml --activate --wait
```

5. Query through the Keystone inference listener (API key passed on stdin so it never appears in process arguments):

```bash
curl -sS http://127.0.0.1:8443/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H @- <<EOF -d '{
    "model": "mimo-v2.6-flash-mxfp4-2xgb10",
    "messages": [{"role": "user", "content": "What is 17 * 23? Reply with just the number."}],
    "temperature": 0
  }'
Authorization: Bearer $KEYSTONE_API_KEY
EOF
```

## Memory & Interconnect

Operator observations recorded outside `bench/` during the 2026-12-12 Keystone `0.2.3` qualification run (`nvidia-smi` compute-app snapshots, `free -h`, engine startup logs, and `/sys/class/infiniband/*/ports/1/counters/*`):

- **Keystone admission bounds:** `memory: {request: 104GiB, kv_cache: 10GiB, startup: 108GiB}` (`105.2 GiB` ready charge, `109.2 GiB` startup charge per host).
- **Warm ready wall time:** `261 s` (`4m21s`) end-to-end deploy + activate across both hosts (`161.2 s` weight load of `79.62 GiB`/rank).
- **Startup observed resident memory:** `93,720 MiB` (`91.5 GiB`) on `Worker_TP0`.
- **Max observed resident memory (post-qualification after 30k ladder + `shardiolabs-bench` + Tools-30 + GSM8K-250):** `94,004 MiB` (`91.8 GiB`) on both `Worker_TP0` and `Worker_TP1` (`+284 MiB` over startup; `19–20 GiB` host RAM available on each GB10).
- **KV cache pool:** `702,233` tokens (`5.36×` 131,072-token context; shared KV pool across up to 8 active streams, from vLLM engine startup log).
- **Dual-rail RoCE RDMA verification:** Both active ConnectX-7 RoCE interfaces carried symmetric collective traffic throughout the qualification run (`+229.3 GB` xmit on rail 1 and `+228.3 GB` xmit on rail 2 on rank 0, matching rcv bytes on rank 1).
- **Cumulative MTP `k=1` acceptance (from `/metrics` post-qualification):** `44,685 / 49,516` draft tokens accepted (**`90.24%`**, mean `1.902` tokens/step across the entire qualification suite; `72.8%` on the 10.5k prose ladder).

## Performance

### Context Sweep (`shardiolabs-bench 0.3.1`, C1)

From [bench/results.json](bench/results.json) and [bench/summary.md](bench/summary.md) (3 runs per context point, `128` output tokens, median reported; charts in [bench/report.html](bench/report.html)):

| Prompt context | Median decode (tok/s) | Prefill (tok/s) | TTFT (s) | TPOT (ms) |
|---:|---:|---:|---:|---:|
| 1k | 36.6 | 1,726 | 0.582 | 27.3 |
| 8k | 37.2 | 2,293 | 3.49 | 26.9 |
| 24k | 36.9 | 1,985 | 12.2 | 27.1 |
| 48k | 35.1 | 1,635 | 29.7 | 28.5 |

### Short-Prompt Concurrency (`shardiolabs-bench 0.3.1`)

From [bench/results.json](bench/results.json) (3 rounds per level, `128` output tokens, median reported):

| Streams | Per-stream decode (tok/s) | Aggregate (tok/s) | TTFT p50 (s) | TTFT p95 (s) | TPOT (ms) |
|---:|---:|---:|---:|---:|---:|
| 1 | 39.9 | 36.8 | 0.263 | 0.286 | 25.1 |
| 2 | 29.6 | 53.2 | 0.412 | 0.544 | 33.8 |
| 4 | 20.6 | 73.9 | 0.537 | 0.640 | 48.6 |
| 8 | 14.1 | 102.5 | 0.707 | 0.731 | 70.7 |

### Shared-Prompt Ladders (10.5k and 30.1k prompts, 300 output tokens)

From [bench/ladder-10k.jsonl](bench/ladder-10k.jsonl) (cold prefill on `10,500` tokens at `2,118 tok/s`; warm C2–C8 rows on `10,528` tokens with `cached_min: 10,368` = `98.5%`) and [bench/ladder-30k.jsonl](bench/ladder-30k.jsonl) (cold prefill on `30,075` tokens at `2,669 tok/s`; warm rows on `30,103` tokens with `cached_min: 29,952` = `99.5%`):

| Prompt | Streams | Slowest stream (tok/s) | Median stream (tok/s) | Aggregate (tok/s) | Cached TTFT med / max (s) |
|---|---:|---:|---:|---:|---:|
| 10.5k | 1 | 35.6 | 35.6 | 22.5 | 4.96 / 4.96 *(cold C1)* |
| 10.5k | 2 | 27.5 | 28.1 | 53.8 | 0.49 / 0.69 |
| 10.5k | 4 | 20.7 | 20.9 | 78.0 | 0.90 / 0.90 |
| 10.5k | 8 | 15.6 | 15.7 | 120.0 | 0.87 / 0.88 |
| 30.1k | 1 | 33.9 | 33.9 | 32.2 | 0.50 / 0.50 |
| 30.1k | 2 | 26.4 | 27.0 | 50.8 | 0.64 / 0.78 |
| 30.1k | 4 | 20.1 | 20.8 | 78.0 | 0.99 / 0.99 |
| 30.1k | 8 | 15.1 | 15.3 | 115.0 | 1.13 / 1.14 |

## Serving Contract & Quality Gates

### Thinking Contract
- **Can thinking be disabled?** `off: true` via `chat_template_kwargs: {"enable_thinking": false}` (renders `<think></think>` in `chat_template.jinja`).
- **Default state:** thinking ON (`reasoning_parser: mimo`).
- **Verified controls:** Both default thinking-ON (`391`, `reasoning_len=13`, zero `<think>` leak) and thinking-OFF (`enable_thinking: false` → `399`, `reasoning_len=0`, zero tag leak) pass cleanly ([bench/contract/deployment.json](bench/contract/deployment.json)).

### Gate Results

| Check | Result | Source |
|---|---|---|
| Thinking separation (`mimo`) | **PASS** (`391`, `reasoning_len=13`, zero tag leak) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Thinking OFF (`enable_thinking: false`) | **PASS** (`399`, `reasoning_len=0`, zero tag leak) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Tool calling (`mimo`) | **PASS** (`get_weather({"city":"Lisbon","unit":"celsius"})`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| JSON Schema `response_format` | **PASS** (valid schema-conforming JSON) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Prefix cache (2.4k multi-turn) | **PASS** (`97.26%` cached: `2,304 / 2,369` turn 2, `4.02×` TTFT speedup) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Long-context needle retrieval (47,678 tok) | **PASS** (`ORBIT-9481-COBALT`, `28.82 s` TTFT) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| **Tools-30** *(CLI: `C4`, `max_tokens: 4096`)* | **29 / 30 (96.7%)** (`valid_json: 29, right_function: 29, required_present: 29`) | [bench/accuracy-tools.json](bench/accuracy-tools.json) |
| **GSM8K-250** (`max_tokens: 8192`; *CLI concurrency `C8`*) | **246 / 250 (98.4%)** (`truncated: 0, errors: 0`) | [bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json) |
