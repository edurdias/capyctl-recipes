# Inkling 2 Mini on stock vLLM 0.35.0, 48 GiB tier (131k, DSpark-7)

Measured through Keystone 0.4.0 on a single NVIDIA A100-SXM4-80GB (SM80 Ampere, compute capability 8.0) as a projected 48 GiB discrete fit (**36.9 GiB** peak sampled GPU VRAM; `request: 42GiB`). Runs stock upstream `vLLM 0.35.0` with no engine patches and no `trust_remote_code`, serving the official [`thinkingmachines/Inkling-2-Mini`](https://huggingface.co/thinkingmachines/Inkling-2-Mini) checkpoint with native DSpark speculative decoding (`k=7`), BF16 (`auto`) KV cache, 131,072-token context, 8 concurrent streams, and prefix caching enabled.

| | |
|---|---|
| Target hardware | Projected 48 GiB discrete GPU fit (SM80+ / Ampere or newer; `Inkling2QuantConfig` minimum capability is 8.0) |
| Measured on | 1x NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e), 98 GiB host RAM, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime |
| Engine | Stock `vLLM 0.35.0` in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.25.1`), no patches, `trust_remote_code: false` |
| Model | [`thinkingmachines/Inkling-2-Mini`](https://huggingface.co/thinkingmachines/Inkling-2-Mini) at `ed40e7da625f594fc9c4990f5f66be24873c22d7` (12 pinned files, 18.78 GiB) |
| Drafter | Native bundled DSpark head (`mtp.safetensors`), `--speculative-config '{"method":"dspark","num_speculative_tokens":7}'` |
| KV cache | BF16 (`auto`), `16GiB` grant (`131,072` context, `8` concurrent streams) |
| Keystone | `0.4.0`, `keystone start standalone` |
| Measured | 2026-12-15 |

## Sizing and memory notes

- **Projected 48 GiB fit:** Measured on an 80 GiB A100 with `memory: {request: 42GiB, kv_cache: 16GiB, startup: 42GiB}`. Sampled GPU memory peaked at **36.9 GiB** (`37,736 MiB` observed via `nvidia-smi` outside `bench/`), leaving comfortable headroom on a 48 GiB discrete card.
- **Hybrid looped-model KV floor:** At `131,072` tokens with BF16 KV (`auto`), `Inkling-2-Mini` needs at least `~8.91 GiB` of KV/state memory (`~4.40 GiB` fixed conv/SWA state plus `~1.13 GiB` per 32k context). A `16GiB` KV grant leaves room for concurrent sessions and cached prefixes across 131k context.
- **Prompt token details:** Includes `--enable-prompt-tokens-details` so vLLM reports `usage.prompt_tokens_details.cached_tokens` directly on prefix-cache hits (**98.54%** observed in the contract check).
- **Other tiers:** See [vllm/inkling-2-mini-32gib](../inkling-2-mini-32gib/) (32k context, `7GiB` KV, 27.8 GiB peak) and [vllm/inkling-2-mini-80gib](../inkling-2-mini-80gib/) (262k context, `42GiB` KV, 62.9 GiB peak, covering 80 / 96 / 128 GiB GPUs).

## Run it

```bash
keystone engine add ~/vllm-0.35.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--enable-prompt-tokens-details \
  --approve-option=--speculative-config
keystone deploy model --file deployment.yaml
keystone start deployment inkling-2-mini-48gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"inkling-2-mini-48gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.4.0

All benchmarks use `temperature: 0`. Context rows report 3-request medians (128 output tokens); concurrency aggregate rows report 3-round medians (512 output tokens); per-stream decode and TTFT p50 report medians pooled across the 3 rounds.

| | |
|---|---|
| Decode median, 0.5k / 2k / 8k / 16k / 32k / 60k prompt (3 runs/point) | **184 / 190 / 202 / 173 / 179 / 165** tokens/s |
| Prompt processing median, 0.5k / 2k / 8k / 16k / 32k / 60k (3 runs/point) | 5,043 / 9,236 / 10,102 / 9,738 / 8,925 / 7,673 tokens/s |
| Time to first token median, 0.5k / 2k / 8k / 16k / 32k / 60k (3 runs/point) | 0.103 / 0.221 / 0.789 / 1.64 / 3.62 / 7.91 s |
| Concurrency aggregate median (1 / 2 / 4 / **8** streams, 3 rounds, 512 tok) | **189 / 287 / 473 / 643** tokens/s |
| Per-stream decode median, pooled across 3 rounds (1 / 2 / 4 / **8** streams) | 193 / 154 / 125 / **97.9** tokens/s |
| TTFT p50, pooled across 3 rounds (1 / 2 / 4 / 8 streams) | 0.048 / 0.062 / 0.094 / 0.147 s |
| Peak sampled used GPU memory (`bench/results.json`) | **36.9 GiB** (`37,736 MiB` observed via `nvidia-smi` outside `bench/`) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-15 through Keystone 0.4.0 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA A100-SXM4-80GB.

| Manifest | Thinking on | Thinking off (`reasoning_effort_none`) | Tool call | JSON schema | Prefix cache (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (42 reasoning tok) | fail (model still emitted 40 reasoning tok; answer `399` correct, no tag leak) | pass | pass | pass (**98.54%** cached tokens; 0.3596 → 0.0658 s, **5.47×** speedup) | pass at 64,900 tokens (TTFT 8.781 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: inkling` returned `finish_reason: tool_calls` with valid JSON arguments (`get_weather`, `{"city": "Lisbon", "unit": "celsius"}`).
- **Reasoning separation and `thinking_off` caveat:** `reasoning_parser: inkling` cleanly separated reasoning into `reasoning_content` with zero tag leakage into `content`. However, `thinkingmachines/Inkling-2-Mini` on stock vLLM 0.35.0 does not suppress reasoning completely under `reasoning_effort: "none"` (it still emitted 40 reasoning tokens before answering `399`). The contract script records `thinking_off.pass: false` verbatim in [bench/contract/deployment.json](bench/contract/deployment.json).
- **Prefix caching:** `--enable-prefix-caching` and `--enable-prompt-tokens-details` confirmed **96.93%** cached tokens on turn 2 (`0.3596 s` -> `0.0658 s`, **5.47×** speedup) and **98.54%** cached tokens on turn 3 (`0.0573 s`).
