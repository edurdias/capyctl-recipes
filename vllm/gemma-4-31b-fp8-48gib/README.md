# Gemma 4 31B FP8 on vLLM 0.34.0, 48 GiB (131k ctx, C8)

Measured through published Keystone 0.2.3 on one NVIDIA GB10 (128 GB unified memory); **48 GiB discrete-card fit is projected** from the GB10 measurement (**43.62 GiB** / `44,669 MiB` `VLLM::EngineCore` GPU allocation observed post-benchmark, leaving ~4.38 GiB of nominal 48 GiB VRAM). Serves `RedHatAI/gemma-4-31B-it-FP8-dynamic` with **131,072-token context**, **8 concurrent streams**, and a **12 GiB FP8 KV cache** (`225,363` KV tokens), hitting **6.63 tok/s** single-stream and **52.4 tok/s** aggregate at 8 streams on GB10's unified memory bandwidth while scoring **246/250 (98.4%)** on GSM8K, **30/30 (100%)** on tool calls, and passing needle retrieval at **91,150 prompt tokens**.

Other tiers in this Gemma 4 31B ladder: [24 GiB llama.cpp QAT](../../llamacpp/gemma-4-31b-qat-24gib/) · [32 GiB vLLM NVFP4](../gemma-4-31b-nvfp4-32gib/) · [48 GiB vLLM FP8 (this recipe)](.) · [96–128 GiB vLLM FP8 BF16-KV](../gemma-4-31b-fp8-96gib/) · [side-by-side ladder comparison](../../comparisons/gemma-4-31b-gb10-ladder/).

| | |
|---|---|
| Test hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 (measured on GB10; discrete 48 GiB fit projected) |
| System | Ubuntu 24.04, NVIDIA driver 580.173.02, CUDA 13.0 |
| Engine | vLLM `0.34.0` (`torch 2.14.0+cu130`) |
| Model | [`RedHatAI/gemma-4-31B-it-FP8-dynamic`](https://huggingface.co/RedHatAI/gemma-4-31B-it-FP8-dynamic) at `260f2143947c491ee6c2885706df5564d80473b7` (30.98 GiB safetensors; 30.63 GiB text-only in VRAM) |
| Keystone | `0.2.3` (`keystone-0.2.3-linux-aarch64`), `keystone start standalone` |
| Measured | 2026-12-11 |

## What the file sets, and why

- `language_model_only: true`: skips the vision tower, keeping FP8 weights to **30.63 GiB** in VRAM.
- `kv_cache_dtype: fp8` with `memory: {kv_cache: 12GiB}`: allocates **225,363 KV tokens** (1.72× at 131,072 tokens/request, up to 8 concurrent requests), with `0.08 GiB` CUDA graph overhead.
- `vllm: {tool_call_parser: gemma4, reasoning_parser: gemma4}`: enables native Gemma 4 tool-call parsing and separated `reasoning_content`.
- `residency: restart_only`: keeps the ready GPU footprint inside 48 GiB (**43.62 GiB** `VLLM::EngineCore` observed on GB10).
- **Discrete 48 GiB standalone admission note:** The shipped manifest runs unmodified on GB10 unified memory. On a discrete 48 GiB card, Keystone 0.2.3 reserves 8% (`44.16 GiB` managed limit) while deriving a default vLLM charge of `1.10 × 30.98 GiB safetensors + 12 GiB KV + 1.25 GiB discrete allowance = 47.33 GiB`. To admit on a discrete 48 GiB GPU under the default 8% reserve, either trim `kv_cache` to `10GiB` with an explicit `memory: {kv_cache: 10GiB, request: 42800MiB, startup: 42800MiB}` (`43.05 GiB <= 44.16 GiB` managed), or lower the standalone GPU reserve (`--set host.resource_policy.memory.devices.gpu0.free_reserve=2GiB`) with `request: 44000MiB, startup: 44000MiB` (`44.22 GiB <= 46 GiB`), and re-verify on the target card.

## Run it

```bash
keystone engine add ~/vllm-0.34.0-venv --name vllm
keystone deploy model --file deployment.yaml
keystone start deployment gemma4-31b-fp8-48gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'Content-Type: application/json' \
  -d '{"model":"gemma4-31b-fp8-48gib","messages":[{"role":"user","content":"What is 17*23? Reply with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with Gemma 4's default thinking-off mode. Measurements used a local snapshot of the pinned Hugging Face revision (`260f2143…73b7`), with every other manifest field unchanged.

| | |
|---|---|
| Ready time, cold *(operator observation outside `bench/`)* | 187.0 s (first deploy: checkpoint digest + `torch.compile` + CUDA graphs; excludes download) |
| Ready time, warm *(operator observation outside `bench/`)* | 52.3 s (reuses compiled cache after `stop`) |
| Decode, 0.5k / 2k / 8k / 16k / 32k / 64k | **6.63 / 6.57 / 6.51 / 6.43 / 6.28 / 6.07** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 32k / 64k | 1,634 / 1,811 / 1,679 / 1,519 / 1,268 / 953 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 32k / 64k | 0.301 / 1.13 / 4.76 / 10.5 / 25.5 / 67.8 s |
| Concurrency 1 / 2 / 4 / **8** aggregate (512 tok, 3 rounds) | 6.64 / 13.6 / 26.8 / **52.4** tokens/s (6.65 / 6.79 / 6.73 / **6.58** per stream) |
| TTFT p50, 1 / 2 / 4 / 8 streams | 0.205 / 0.271 / 0.357 / 0.426 s |
| `VLLM::EngineCore` GPU memory *(post-run `nvidia-smi` outside `bench/`)* | **43.62 GiB** (`44,669 MiB` post-91k-retrieval and post-benchmark; 43.09 GiB idle) |
| Machine unified memory in use, max sampled (`MemTotal - MemAvailable`) | 51.5 GiB max (`51.4 GiB` highest point median; includes OS, engine host RAM, and GPU allocations on unified memory) |

Full `shardiolabs-bench 0.3.1` output (3 runs per context point, 128 output tokens; 3 rounds per concurrency level, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)

![Aggregate concurrency throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/):

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Prefix cache TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 1.48 → 0.34 s (4.40×) | pass at 91,150 tokens (TTFT 114.1 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** named `tool_call_parser: gemma4`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** named `reasoning_parser: gemma4`. Thinking is off by default (`reasoning_tokens: 0`). Sending `chat_template_kwargs: {"enable_thinking": true}` enables thinking per request and cleanly separates `reasoning_content` (`reasoning_tokens: 76`, `content: "391"`, no tag leakage).
- **Structured output:** strict `json_schema` `response_format` returned a schema-valid JSON object.
- **Prefix caching:** on (vLLM default). Measured TTFT drops **4.40×** (1.476 s → 0.336 s on turn 2, 0.339 s on turn 3) across the 2.25k-token shared prefix.

## Accuracy

Run through Keystone 0.2.3 (`temperature: 0`, 8 concurrent streams, 2,048-token GSM8K cap, 512-token Tools cap) using the repo's pinned [GSM8K-250 and Tools-30 suites](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250:** **246/250 (98.4%)**, **0 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, **30/30 valid JSON**, **30/30 right function**, **30/30 required args** ([bench/tools.json](bench/tools.json)).
