# Inkling 2 Mini on stock vLLM 0.35.0, 80+ GiB tier (262k, DSpark-7)

Measured through Keystone 0.4.0 on a single NVIDIA A100-SXM4-80GB (SM80 Ampere, compute capability 8.0, 80 GiB HBM2e). Runs stock upstream `vLLM 0.35.0` with no engine patches and no `trust_remote_code`, serving the official [`thinkingmachines/Inkling-2-Mini`](https://huggingface.co/thinkingmachines/Inkling-2-Mini) checkpoint at full 262,144-token context with native DSpark speculative decoding (`k=7`), BF16 (`auto`) KV cache (`42GiB` grant), 8 concurrent streams, and prefix caching enabled (**62.9 GiB** peak sampled GPU VRAM; covers 80 GiB, 96 GiB, and 128 GiB GPUs).

| | |
|---|---|
| Target hardware | 80 GiB / 96 GiB discrete GPUs and 128 GiB unified-memory hosts (SM80+ / Ampere or newer) |
| Measured on | 1x NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e), 98 GiB host RAM, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime |
| Engine | Stock `vLLM 0.35.0` in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.25.1`), no patches, `trust_remote_code: false` |
| Model | [`thinkingmachines/Inkling-2-Mini`](https://huggingface.co/thinkingmachines/Inkling-2-Mini) at `ed40e7da625f594fc9c4990f5f66be24873c22d7` (12 pinned files, 18.78 GiB) |
| Drafter | Native bundled DSpark head (`mtp.safetensors`), `--speculative-config '{"method":"dspark","num_speculative_tokens":7}'` |
| KV cache | BF16 (`auto`), `42GiB` grant (`262,144` full context, `8` concurrent streams) |
| Keystone | `0.4.0`, `keystone start standalone` |
| Measured | 2026-12-15 |

## Sizing and memory notes

- **80 / 96 / 128 GiB fit:** With `memory: {request: 70GiB, kv_cache: 42GiB, startup: 70GiB}`, sampled GPU VRAM peaked at **62.9 GiB** (`64,428 MiB` observed via `nvidia-smi` outside `bench/`). That fits cleanly within Keystone's default standalone reserve on an 80 GiB card as well as on 96 GiB discrete cards and 128 GiB unified-memory hosts.
- **Full 262k context:** The `42GiB` BF16 KV grant easily covers `Inkling-2-Mini`'s hybrid looped-model state plus multiple concurrent long-context streams; needle retrieval passed at **118,996** prompt tokens (`20.245 s` TTFT).
- **Smaller tiers:** See [vllm/inkling-2-mini-32gib](../inkling-2-mini-32gib/) (32k context, `7GiB` KV, 27.8 GiB peak) and [vllm/inkling-2-mini-48gib](../inkling-2-mini-48gib/) (131k context, `16GiB` KV, 36.9 GiB peak).

## Run it

```bash
keystone engine add ~/vllm-0.35.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--enable-prompt-tokens-details \
  --approve-option=--speculative-config
keystone deploy model --file deployment.yaml
keystone start deployment inkling-2-mini-80gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"inkling-2-mini-80gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.4.0

All benchmarks use `temperature: 0`. Context rows report 3-request medians (128 output tokens); concurrency aggregate rows report 3-round medians (512 output tokens); per-stream decode and TTFT p50 report medians pooled across the 3 rounds.

| | |
|---|---|
| Decode median, 0.5k / 2k / 8k / 16k / 32k / 64k / 110k prompt (3 runs/point) | **184 / 190 / 202 / 173 / 179 / 155 / 169** tokens/s |
| Prompt processing median, 0.5k / 2k / 8k / 16k / 32k / 64k / 110k (3 runs/point) | 5,173 / 9,244 / 10,054 / 9,709 / 8,906 / 7,533 / 6,145 tokens/s |
| Time to first token median, 0.5k / 2k / 8k / 16k / 32k / 64k / 110k (3 runs/point) | 0.101 / 0.220 / 0.810 / 1.64 / 3.63 / 8.57 / 18.0 s |
| Concurrency aggregate median (1 / 2 / 4 / **8** streams, 3 rounds, 512 tok) | **189 / 286 / 477 / 646** tokens/s |
| Per-stream decode median, pooled across 3 rounds (1 / 2 / 4 / **8** streams) | 192 / 154 / 127 / **97.9** tokens/s |
| TTFT p50, pooled across 3 rounds (1 / 2 / 4 / 8 streams) | 0.048 / 0.062 / 0.091 / 0.152 s |
| Peak sampled used GPU memory (`bench/results.json`) | **62.9 GiB** (`64,428 MiB` observed via `nvidia-smi` outside `bench/`) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-15 through Keystone 0.4.0 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA A100-SXM4-80GB.

| Manifest | Thinking on | Thinking off (`reasoning_effort_none`) | Tool call | JSON schema | Prefix cache (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (42 reasoning tok) | fail (model still emitted 40 reasoning tok; answer `399` correct, no tag leak) | pass | pass | pass (**98.54%** cached tokens; 0.3429 → 0.0655 s, **5.24×** speedup) | pass at 118,996 tokens (TTFT 20.245 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: inkling` returned `finish_reason: tool_calls` with valid JSON arguments (`get_weather`, `{"city": "Lisbon", "unit": "celsius"}`).
- **Reasoning separation and `thinking_off` caveat:** `reasoning_parser: inkling` cleanly separated reasoning into `reasoning_content` with zero tag leakage into `content`. However, `thinkingmachines/Inkling-2-Mini` on stock vLLM 0.35.0 does not suppress reasoning completely under `reasoning_effort: "none"` (it still emitted 40 reasoning tokens before answering `399`). The contract script records `thinking_off.pass: false` verbatim in [bench/contract/deployment.json](bench/contract/deployment.json).
- **Prefix caching:** `--enable-prefix-caching` and `--enable-prompt-tokens-details` confirmed **96.93%** cached tokens on turn 2 (`0.3429 s` -> `0.0655 s`, **5.24×** speedup) and **98.54%** cached tokens on turn 3 (`0.0575 s`).
