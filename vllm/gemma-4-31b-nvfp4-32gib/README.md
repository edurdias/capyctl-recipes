# Gemma 4 31B NVFP4 on vLLM 0.34.0, 32 GiB (64k ctx, C8)

Measured through published Keystone 0.2.3 on one NVIDIA GB10 (128 GB unified memory); **32 GiB discrete-card fit is projected** from the GB10 measurement (**29.85 GiB** / `30,562 MiB` `VLLM::EngineCore` GPU allocation observed post-benchmark, leaving ~2.15 GiB of nominal 32 GiB VRAM). Serves `RedHatAI/gemma-4-31B-it-NVFP4` with **65,536-token context**, **8 concurrent streams**, and an **8 GiB FP8 KV cache** (`117,064` KV tokens), reaching **10.7 tok/s** single-stream and **84.0 tok/s** aggregate at 8 streams on GB10 with **246/250 (98.4%)** on GSM8K and **30/30 (100%)** on tool calls.

Compared to the earlier 32 GiB vLLM 0.30 W4A16 recipe ([`gemma-4-31b-w4a16-32gib-gb10`](../gemma-4-31b-w4a16-32gib-gb10/), 32k context, C2), this NVFP4 recipe on vLLM 0.34.0 delivers **2× context** (64k vs. 32k), **3.6× faster 32k prefill** (19.3 s vs. 70.0 s TTFT), and **3.8× higher peak throughput** (84.0 vs. 22.3 tok/s aggregate).

Other tiers in this Gemma 4 31B ladder: [24 GiB llama.cpp QAT](../../llamacpp/gemma-4-31b-qat-24gib/) · [32 GiB vLLM NVFP4 (this recipe)](.) · [48 GiB vLLM FP8](../gemma-4-31b-fp8-48gib/) · [96–128 GiB vLLM FP8 BF16-KV](../gemma-4-31b-fp8-96gib/) · [side-by-side ladder comparison](../../comparisons/gemma-4-31b-gb10-ladder/).

| | |
|---|---|
| Test hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 (measured on GB10; discrete 32 GiB fit projected) |
| System | Ubuntu 24.04, NVIDIA driver 580.173.02, CUDA 13.0 |
| Engine | vLLM `0.34.0` (`torch 2.14.0+cu130`) |
| Model | [`RedHatAI/gemma-4-31B-it-NVFP4`](https://huggingface.co/RedHatAI/gemma-4-31B-it-NVFP4) at `254f13461ffbfd296c7bcf1e4d8e46abbde7ec80` (21.67 GiB safetensors; 18.69 GiB text-only in VRAM) |
| Keystone | `0.2.3` (`keystone-0.2.3-linux-aarch64`), `keystone start standalone` |
| Measured | 2026-12-11 |

## What the file sets, and why

- `language_model_only: true`: skips the vision tower, keeping text-model NVFP4 weights to **18.69 GiB** in VRAM.
- `kv_cache_dtype: fp8` with `memory: {kv_cache: 8GiB}`: allocates **117,064 KV tokens** (1.79× at 65,536 tokens/request, up to 8 concurrent shorter requests), with `0.13 GiB` CUDA graph overhead.
- `vllm: {tool_call_parser: gemma4, reasoning_parser: gemma4}`: enables native Gemma 4 tool-call parsing and separated `reasoning_content` when thinking is requested.
- `residency: restart_only`: avoids vLLM sleep-mode memory overhead so the ready GPU footprint stays inside 32 GiB (**29.85 GiB** `VLLM::EngineCore` observed on GB10).
- **Discrete 32 GiB standalone admission note:** The shipped manifest runs unmodified on GB10 unified memory. On a discrete 32 GiB card, Keystone 0.2.3 reserves 8% (`29.44 GiB` managed limit) while deriving a default vLLM charge of `1.10 × 21.67 GiB safetensors + 8 GiB KV + 1.25 GiB discrete allowance = 33.08 GiB` (because safetensors include the unused vision tower). To admit on a discrete 32 GiB GPU, either lower the standalone GPU reserve and pin an explicit `memory.request` matching the observed footprint (e.g., `--set host.resource_policy.memory.devices.gpu0.free_reserve=1GiB` with `request: 29900MiB, startup: 29900MiB` — total charge `30.45 GiB <= 31 GiB`), or reduce `kv_cache` to `6GiB` with `request: 28500MiB` (`29.08 GiB <= 29.44 GiB` under the default 8% reserve), and re-verify on the target card.

## Run it

```bash
keystone engine add ~/vllm-0.34.0-venv --name vllm
keystone deploy model --file deployment.yaml
keystone start deployment gemma4-31b-nvfp4-32gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'Content-Type: application/json' \
  -d '{"model":"gemma4-31b-nvfp4-32gib","messages":[{"role":"user","content":"What is 17*23? Reply with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with Gemma 4's default thinking-off mode. Measurements used a local snapshot of the pinned Hugging Face revision (`254f1346…ec80`), with every other manifest field unchanged.

| | |
|---|---|
| Ready time, cold *(operator observation outside `bench/`)* | 381.1 s (first deploy: checkpoint digest + `torch.compile` + CUDA graphs; excludes download) |
| Ready time, warm *(operator observation outside `bench/`)* | 88.2 s (reuses compiled cache after `stop`) |
| Decode, 0.5k / 2k / 8k / 16k / 32k / 60k | **10.7 / 10.5 / 10.4 / 10.2 / 9.78 / 9.35** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 32k / 60k | 2,515 / 2,872 / 2,484 / 2,145 / 1,674 / 1,210 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 32k / 60k | 0.198 / 0.711 / 3.21 / 7.47 / 19.3 / 50.1 s |
| Concurrency 1 / 2 / 4 / **8** aggregate (512 tok, 3 rounds) | 10.7 / 22.2 / 43.6 / **84.0** tokens/s (10.7 / 11.1 / 10.9 / **10.5** per stream) |
| TTFT p50, 1 / 2 / 4 / 8 streams | 0.113 / 0.164 / 0.239 / 0.291 s |
| `VLLM::EngineCore` GPU memory *(post-run `nvidia-smi` outside `bench/`)* | **29.85 GiB** (`30,562 MiB` ready and post-benchmark; 18.69 GiB weights + 8 GiB FP8 KV) |
| Machine unified memory in use, max sampled (`MemTotal - MemAvailable`) | 38.7 GiB max (includes OS, engine host RAM, and GPU allocations on unified memory) |

Full `shardiolabs-bench 0.3.1` output (3 runs per context point, 128 output tokens; 3 rounds per concurrency level, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)

![Aggregate concurrency throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/):

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Prefix cache TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 0.93 → 0.22 s (4.29×) | pass at 53,181 tokens (TTFT 40.4 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** named `tool_call_parser: gemma4`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** named `reasoning_parser: gemma4`. Thinking is off by default (`reasoning_tokens: 0`). Sending `chat_template_kwargs: {"enable_thinking": true}` enables thinking per request and cleanly separates `reasoning_content` (`reasoning_tokens: 186`, `content: "391"`, no tag leakage).
- **Structured output:** strict `json_schema` `response_format` returned a schema-valid JSON object.
- **Prefix caching:** on (vLLM default). vLLM 0.34.0 omits `prompt_tokens_details.cached_tokens` in usage responses on Gemma 4's hybrid attention architecture, while measured TTFT drops **4.29×** (0.927 s → 0.216 s on turn 2, 0.220 s on turn 3) across the 2.25k-token shared prefix.

## Accuracy

Run through Keystone 0.2.3 (`temperature: 0`, 8 concurrent streams, 2,048-token GSM8K cap, 512-token Tools cap) using the repo's pinned [GSM8K-250 and Tools-30 suites](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250:** **246/250 (98.4%)**, **0 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, **30/30 valid JSON**, **30/30 right function**, **30/30 required args** ([bench/tools.json](bench/tools.json)).
