# Inkling 2 Mini on stock vLLM 0.35.0, 32 GiB tier (32k, DSpark-7)

Measured through Keystone 0.4.0 on a single NVIDIA A100-SXM4-80GB (SM80 Ampere, compute capability 8.0) as a projected 32 GiB discrete fit (**27.8 GiB** peak sampled GPU VRAM; `request: 29GiB`). Runs stock upstream `vLLM 0.35.0` with no engine patches and no `trust_remote_code`, serving the official [`thinkingmachines/Inkling-2-Mini`](https://huggingface.co/thinkingmachines/Inkling-2-Mini) checkpoint with native DSpark speculative decoding (`k=7`), BF16 (`auto`) KV cache, 32,768-token context, 8 concurrent streams, and prefix caching enabled.

| | |
|---|---|
| Target hardware | Projected 32 GiB discrete GPU fit (SM80+ / Ampere or newer; `Inkling2QuantConfig` minimum capability is 8.0) |
| Measured on | 1x NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e), 98 GiB host RAM, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime |
| Engine | Stock `vLLM 0.35.0` in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.25.1`), no patches, `trust_remote_code: false` |
| Model | [`thinkingmachines/Inkling-2-Mini`](https://huggingface.co/thinkingmachines/Inkling-2-Mini) at `ed40e7da625f594fc9c4990f5f66be24873c22d7` (12 pinned files, 18.78 GiB) |
| Drafter | Native bundled DSpark head (`mtp.safetensors`), `--speculative-config '{"method":"dspark","num_speculative_tokens":7}'` |
| KV cache | BF16 (`auto`), `7GiB` grant (`32,768` context, `8` concurrent streams) |
| Keystone | `0.4.0`, `keystone start standalone` |
| Measured | 2026-12-15 |

## Sizing and memory notes

- **Projected 32 GiB fit:** Measured on an 80 GiB A100 with `memory: {request: 29GiB, kv_cache: 7GiB, startup: 29GiB}`. Sampled GPU memory peaked at **27.8 GiB** (`28,466 MiB` observed via `nvidia-smi` outside `bench/`), leaving roughly 4 GiB of headroom on a 32 GiB discrete card.
- **Hybrid looped-model KV floor:** `Inkling-2-Mini` is a hybrid looped architecture with fixed conv/sliding-window state (`~4.40 GiB`) plus roughly `1.13 GiB` per 32k tokens of BF16 KV cache. A 32k context therefore requires at least `5.53 GiB` of KV budget; `kv_cache: 7GiB` clears that floor cleanly while keeping total VRAM under 28 GiB.
- **Why stock vLLM 0.35.0:** Stock `vLLM 0.35.0` natively includes `Inkling2LoopForConditionalGeneration`, `Inkling2DSparkModel`, and the `inkling` reasoning and tool-call parsers without requiring `trust_remote_code: true` or a patched engine fork.
- **Larger tiers:** See [vllm/inkling-2-mini-48gib](../inkling-2-mini-48gib/) (131k context, `16GiB` KV, 36.9 GiB peak) and [vllm/inkling-2-mini-80gib](../inkling-2-mini-80gib/) (262k context, `42GiB` KV, 62.9 GiB peak, covering 80 / 96 / 128 GiB GPUs).

## Run it

```bash
keystone engine add ~/vllm-0.35.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--speculative-config
keystone deploy model --file deployment.yaml
keystone start deployment inkling-2-mini-32gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"inkling-2-mini-32gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.4.0

All benchmarks use `temperature: 0`. Context rows report 3-request medians (128 output tokens); concurrency aggregate rows report 3-round medians (512 output tokens); per-stream decode and TTFT p50 report medians pooled across the 3 rounds.

| | |
|---|---|
| Decode median, 0.5k / 2k / 8k / 16k / 24k / 30k prompt (3 runs/point) | **184 / 190 / 202 / 173 / 175 / 172** tokens/s |
| Prompt processing median, 0.5k / 2k / 8k / 16k / 24k / 30k (3 runs/point) | 5,154 / 9,211 / 10,033 / 9,709 / 9,335 / 8,993 tokens/s |
| Time to first token median, 0.5k / 2k / 8k / 16k / 24k / 30k (3 runs/point) | 0.100 / 0.221 / 0.809 / 1.64 / 2.58 / 3.35 s |
| Concurrency aggregate median (1 / 2 / 4 / **8** streams, 3 rounds, 512 tok) | **189 / 276 / 445 / 646** tokens/s |
| Per-stream decode median, pooled across 3 rounds (1 / 2 / 4 / **8** streams) | 192 / 154 / 127 / **97.8** tokens/s |
| TTFT p50, pooled across 3 rounds (1 / 2 / 4 / 8 streams) | 0.050 / 0.067 / 0.095 / 0.146 s |
| Peak sampled used GPU memory (`bench/results.json`) | **27.8 GiB** (`28,466 MiB` observed via `nvidia-smi` outside `bench/`) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-15 through Keystone 0.4.0 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA A100-SXM4-80GB.

| Manifest | Thinking on | Thinking off (`reasoning_effort_none`) | Tool call | JSON schema | Prefix cache (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (42 reasoning tok) | fail (model still emitted 40 reasoning tok; answer `399` correct, no tag leak) | pass | pass | pass (0.2813 → 0.0667 s, **4.22×** speedup; `cached_tokens: null`) | pass at 25,945 tokens (TTFT 2.883 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: inkling` returned `finish_reason: tool_calls` with valid JSON arguments (`get_weather`, `{"city": "Lisbon", "unit": "celsius"}`).
- **Reasoning separation and `thinking_off` caveat:** `reasoning_parser: inkling` cleanly separated reasoning into `reasoning_content` with zero tag leakage into `content`. However, `thinkingmachines/Inkling-2-Mini` on stock vLLM 0.35.0 does not suppress reasoning completely under `reasoning_effort: "none"` (it still emitted 40 reasoning tokens before answering `399`). The contract script records `thinking_off.pass: false` verbatim in [bench/contract/deployment.json](bench/contract/deployment.json).
- **Prefix caching:** `--enable-prefix-caching` passed the timing-based check (`0.2813 s` cold -> `0.0667 s` turn 2 / `0.0584 s` turn 3, **4.22×** speedup). `--enable-prompt-tokens-details` was omitted in this manifest, so `cached_tokens` is reported as `null`; the 48 GiB and 80 GiB manifests enable it and confirm **98.54%** cached token hits on the same checkpoint and engine.
