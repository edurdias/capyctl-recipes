# Qwen3.5-9B AWQ-4bit on vLLM 0.35.0, 12–16 GiB discrete (FP8 KV, C8)

Measured through Keystone 0.2.3 on a discrete NVIDIA GeForce RTX 4090 Laptop GPU (16 GB, Ada SM89; no 12 GiB runtime cap enforced; another workload's engine holding 2.5 GiB was resident). The **projected 12 GiB discrete fit** is backed by a measured peak `VLLM::EngineCore` footprint of **10.81 GiB** (`11,072 MiB` across the 0.5k–30k sweep and C1–C8 concurrency in `bench/results.json`; `11,074 MiB` during the 444-request C8 quality run in `bench/accuracy-summary.json`), which fits inside both the manifest's **11,200 MiB (10.94 GiB)** GPU reservation and Keystone standalone's managed limit on a 12 GB discrete card (`12,282–12,288 MiB` minus `1,024 MiB` reserve = `11,258–11,264 MiB`).

Serves the pinned text-only (`language_model_only: true`) `cyankiwi/Qwen3.5-9B-AWQ-4bit` checkpoint with **2 GiB FP8 KV cache** (`98,304` tokens = `3.00×` full 32,768 context), **8 concurrent streams**, and prefix caching. Reaches **84.0 tok/s** single-stream at 0.5k (`78.3 tok/s` at **30k** prompt, zero rejections) and **570 tok/s** median aggregate at 8 concurrent streams (**73.9 tok/s/stream**) — **+50% faster at C8** than [llamacpp/qwen3.5-9b-q4kxl-12gib](../../llamacpp/qwen3.5-9b-q4kxl-12gib/) (`379 tok/s` aggregate, `49.1 tok/s/stream`) — while passing every serving contract check, **Tools-30 30/30 (100%)**, **HumanEval-164 154/164 (93.9%, 1 truncation)**, and **GSM8K-250 175/250 (70.0%, 99.4% on finished answers)**.

For **8 GiB** cards or SM80/SM86 Ampere GPUs without native FP8 KV cache, use the llama.cpp GGUF recipes: [8 GiB 4×16k](../../llamacpp/qwen3.5-9b-q4kxl-8gib/) and [12 GiB 8×16k / 8×32k](../../llamacpp/qwen3.5-9b-q4kxl-12gib/).

| | |
|---|---|
| Hardware | 12–16 GiB discrete Ada/Hopper/Blackwell GPU target (SM89+ for FP8 KV); measured on NVIDIA GeForce RTX 4090 Laptop GPU 16 GB (`16,376 MiB`, SM89, no 12 GiB cap enforced; another workload's engine using 2.5 GiB was resident), 61 GiB host RAM *(host inventory recorded outside `bench/`)*, x86_64 |
| System | Ubuntu 26.04.1 LTS, NVIDIA driver 620.70.10, CUDA 13.2 wheel (`torch 2.14.0+cu132`) |
| Engine | vLLM `0.35.0` in a `uv` venv (`torch 2.14.0+cu132`, `transformers 5.25.1`, `flashinfer 0.7.6.post1`) |
| Model | [`cyankiwi/Qwen3.5-9B-AWQ-4bit`](https://huggingface.co/cyankiwi/Qwen3.5-9B-AWQ-4bit) at `e4d2d39cede8c5d1716d824cd843e2889c648083` (13 files, 9.09 GB; zero `.py` files; Marlin W4A16 linear layers + BF16 LM head) |
| KV cache | FP8 (`kv_cache_dtype: fp8`, requires Ada SM89 / Hopper SM90 / Blackwell SM100+); 2 GiB grant reported **98,304 KV tokens** (`3.00×` full 32,768 context) in vLLM startup logs *(recorded outside `bench/`)* |
| Keystone | `0.2.3` (`keystone start standalone`; manifest also validated with `0.2.1` and `0.2.0-rc.2`, and resolved against a 12 GiB discrete host policy at `11,258 MiB` managed limit) |
| Measured | 2026-12-11 |

## Notes for 12–16 GiB discrete GPUs

- **12 GiB standalone admission & headroom:** Keystone standalone reserves `max(1 GiB, 8%)` on discrete GPUs, giving a 12 GB card (`12,282–12,288 MiB` driver-reported) a managed limit of **`11,258–11,264 MiB`** (`10.99–11.00 GiB`). The manifest requests `resources: {gpu: 11200MiB, ram: 8GiB}`. In vLLM startup logs *(recorded outside `bench/`)*, weights took `7.49 GiB` (`5.29 s`), FP8 KV cache reserved `2.0 GiB` (`98,304` tokens), and CUDA graph capture took `0.12 GiB` (`1 s`), settling at `10,672 MiB` (`10.42 GiB`) idle and peaking at **`11,072 MiB` (`10.81 GiB`)** across the 0.5k–30k sweep + C1–C8 concurrency and **`11,074 MiB` (`10.81 GiB`)** across the 444-request C8 quality run (`184–190 MiB` below a 12 GB standalone managed limit; `>3.8 GiB` below a 16 GB standalone managed limit).
- **30k input admission vs. SGLang baseline:** In the [Qwen3.5-9B build comparison](../../comparisons/qwen3.5-9b-builds-gb10/), the same pinned AWQ checkpoint on SGLang 0.5.22 used `12,931 MiB` (`12.63 GiB`) peak and rejected 29k and 30k prompts (`max allowed input 28,202–29,677`). Here, vLLM 0.35.0 with `language_model_only: true` and 2 GiB FP8 KV holds `98,304` tokens inside `10.81 GiB` and serves **30,225-token prompts at 78.3 tok/s** with zero rejections.
- **FP8 KV requires SM89+:** Ada (RTX 4070 / 4070 Ti / 4080 / 4090 / RTX 4000 Ada), Hopper, and Blackwell GPUs support `kv_cache_dtype: fp8`. On Ampere (SM80/SM86, e.g., RTX 3060 12 GB / RTX 3080 12 GB), remove `kv_cache_dtype: fp8` (which halves KV token capacity per GiB) or use [llamacpp/qwen3.5-9b-q4kxl-12gib](../../llamacpp/qwen3.5-9b-q4kxl-12gib/).
- **First-run FlashInfer JIT warm-up:** On a cold `~/.cache/flashinfer` cache, vLLM 0.35.0 compiles the SM89 `sampling` CUDA op via `ninja` during its first launch, which can exceed Keystone's initial HTTP readiness window once. Pre-warming the op once inside the vLLM venv avoids that first-start timeout:
  ```bash
  ~/vllm-0.35.0-venv/bin/python -c "import flashinfer.sampling; flashinfer.sampling.get_sampling_module()"
  ```
- **Model-store note:** For the live benchmark run on this machine, all 13 pinned files were pre-staged in the local model store and verified byte-for-byte against `comparisons/qwen3.5-9b-builds-gb10/download-manifest.json`; the published `deployment.yaml` uses the pinned Hugging Face `model.source` block so Keystone fetches and verifies those exact 13 files automatically on first start.

## Run it

```bash
keystone engine add ~/vllm-0.35.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--async-scheduling
keystone deploy model --file deployment.yaml
keystone start deployment qwen35-9b-awq-vllm --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen35-9b-awq-vllm","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":512,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

All throughput, latency, and VRAM figures below were measured on the RTX 4090 Laptop GPU with `temperature: 0` and default thinking enabled. Context rows report 3-request medians (`128` output tokens); concurrency aggregate rows report 5-round medians (`512` output tokens); per-stream decode and TTFT p50/p95 report medians over all requests pooled across the 5 rounds. Warm start ready time and startup-log KV token count were recorded outside `bench/`.

| | |
|---|---|
| Ready time, warm restart *(FlashInfer cache warm; recorded outside `bench/`)* | 52.77 s |
| Decode median, 0.5k / 2k / 8k / 16k / **30k** prompt (3 runs/point) | **84.0 / 83.8 / 82.4 / 80.8 / 78.3** tokens/s |
| Prompt processing median, 0.5k / 2k / 8k / 16k / 30k (3 runs/point) | 3,575 / 4,970 / 4,917 / 4,685 / 4,389 tokens/s |
| Time to first token median, 0.5k / 2k / 8k / 16k / 30k (3 runs/point) | 0.145 / 0.408 / 1.65 / 3.42 / 6.88 s |
| Concurrency aggregate median (1 / 2 / 4 / **8** streams, 5 rounds, 512 tok) | **82.7 / 158 / 306 / 570** tokens/s |
| Per-stream decode median (1 / 2 / 4 / **8** streams) | 83.7 / 80.6 / 78.0 / **73.9** tokens/s |
| TTFT p50 / p95 (1 / 2 / 4 / 8 streams) | 0.076 / 0.141 / 0.142 / 0.262 s (p95: 0.152 / 0.178 / 0.162 / 0.310 s) |
| Peak sampled `VLLM::EngineCore` GPU memory (`bench/results.json`) | **10.81 GiB** (`11,072 MiB`; `11,074 MiB` during C8 quality run), against `11,200 MiB` GPU and `8 GiB` RAM reserved |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

### Comparison on the same RTX 4090 Laptop 16 GB GPU

| Recipe / baseline | Engine & format | Peak VRAM | 30k decode | C1 / C8 agg tok/s | C8 per-stream | Tools-30 | HumanEval-164 (trunc) | GSM8K-250 (cap) |
|---|---|---:|---:|---|---:|---:|---|---|
| **This recipe** | vLLM 0.35.0, AWQ-4bit, FP8 KV | **10.81 GiB** | **78.3 tok/s** | 82.7 / **570** | **73.9 tok/s** | **30/30** | **154/164** (1) | **175/250** (8k cap) |
| [llamacpp 12 GiB](../../llamacpp/qwen3.5-9b-q4kxl-12gib/) | llama.cpp `8b8662c`, `UD-Q4_K_XL`, Q8 KV | 8.41 GiB (8×16k) / 11.05 GiB (8×32k) | 72.5 tok/s (8×32k) | 80.9 / 379 | 49.1 tok/s | 30/30 | 152/164 (5) | 148/250 (4k cap) |
| [SGLang AWQ baseline](../../comparisons/qwen3.5-9b-builds-gb10/) | SGLang 0.5.22, AWQ-4bit | 12.63 GiB (`12,931 MiB`) | Rejected | 85.1 / 598 | — | 30/30 | 154/164 (3) | 168/250 (32k cap) |

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU (`6/6` pass).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Prefix cache TTFT (timing-based, cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (274 reasoning tok) | pass (`enable_thinking: false`, 0 reasoning tok) | pass | pass | pass (0.563 → 0.077 → 0.076 s, **7.34×** speedup; `cached_tokens: null`) | pass at 27,838 tokens (TTFT 6.21 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: qwen3_coder`. Returned `finish_reason: tool_calls` with valid JSON arguments (`get_weather`, `{"city":"Lisbon","unit":"celsius"}`).
- **Reasoning separation:** `reasoning_parser: qwen3`. Thinking is enabled by default and arrives in `reasoning_content` with zero tag leakage into `content`.
- **Thinking off:** send `chat_template_kwargs: {"enable_thinking": false}` per request; `reasoning_content` is empty and `reasoning_tokens` is `0`.
- **Structured output:** a strict `json_schema` `response_format` returned a matching JSON object.
- **Prefix caching:** `--enable-prefix-caching` passed the timing-based check, cutting turn-2/turn-3 TTFT from `0.563 s` to `0.077 s` / `0.076 s` (**7.34×** speedup on a 2.4k-token shared prefix; `prompt_tokens_details.cached_tokens` was `null` through the Keystone proxy).

## Accuracy

Run through Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, default thinking, `max_tokens: 8192`) using the repo's pinned GSM8K-250, Tools-30, and HumanEval-164 suites (`comparisons/qwen3.6-35b-a3b-builds-gb10/accuracy.py`, counting every length-limited response as wrong). Peak `VLLM::EngineCore` GPU memory during the full 444-request run was **11,074 MiB (10.81 GiB)**.

- **Tool-call format checks:** **30/30 (100%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- **HumanEval pass@1:** **154/164 (93.9%)**, **1 truncated (0.61%)**, **0 errors** ([bench/humaneval.json](bench/humaneval.json)) — matches the [Qwen3.5-9B AWQ incumbent](../../comparisons/qwen3.5-9b-builds-gb10/)'s exact pass@1 (`154/164`) with one-third as many truncations (`1/164` vs. `3/164`), clearing both the 95% Wilson accuracy lower bound (`89.14%`) and truncation upper bound (`5.24%`).
- **GSM8K-250:** **175/250 (70.0%)** at an 8,192-token cap (**175/176 = 99.4%** on finished answers; **74 truncated** under default thinking, **0 errors**; [bench/gsm8k.json](bench/gsm8k.json)), ahead of both the SGLang AWQ incumbent (`168/250`, 80 truncated at a 32k cap) and [llamacpp/qwen3.5-9b-q4kxl-12gib](../../llamacpp/qwen3.5-9b-q4kxl-12gib/) (`148/250`, 100 truncated at a 4k cap).
- Summary & protocol: [bench/accuracy-summary.json](bench/accuracy-summary.json) · [bench/accuracy-method.json](bench/accuracy-method.json).
