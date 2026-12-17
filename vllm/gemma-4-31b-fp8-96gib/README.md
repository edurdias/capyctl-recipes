# Gemma 4 31B FP8 (BF16 KV) on vLLM 0.34.0, 96–128 GiB (131k ctx, C16)

Measured through published Keystone 0.2.3 on one NVIDIA GB10 (128 GB unified memory, managed limit raised to 108 GiB / free reserve 12 GiB); **96 GiB discrete-card fit is projected** from the GB10 measurement (**79.66 GiB** / `81,569 MiB` `VLLM::EngineCore` GPU allocation observed post-benchmark; Keystone 0.2.3's derived default discrete charge of `83.33 GiB` clears a 96 GiB card's `88.32 GiB` standalone limit). Pairs `RedHatAI/gemma-4-31B-it-FP8-dynamic` weights (`30.63 GiB`) with a **48 GiB unquantized BF16 KV cache** (`450,817` KV tokens, `3.44×` full **131,072-token** concurrency) and **16 concurrent streams**, reaching **93.3 tok/s aggregate at C16** on GB10 (the highest aggregate throughput in the ladder) while scoring **246/250 (98.4%)** on GSM8K, **30/30 (100%)** on tool calls, and passing needle retrieval at **91,150 prompt tokens**.

Other tiers in this Gemma 4 31B ladder: [24 GiB llama.cpp QAT](../../llamacpp/gemma-4-31b-qat-24gib/) · [32 GiB vLLM NVFP4](../gemma-4-31b-nvfp4-32gib/) · [48 GiB vLLM FP8](../gemma-4-31b-fp8-48gib/) · [96–128 GiB vLLM FP8 BF16-KV (this recipe)](.) · [side-by-side ladder comparison](../../comparisons/gemma-4-31b-gb10-ladder/).

| | |
|---|---|
| Test hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 (measured on GB10; discrete 96 GiB fit projected) |
| System | Ubuntu 24.04, NVIDIA driver 580.173.02, CUDA 13.0 |
| Engine | vLLM `0.34.0` (`torch 2.14.0+cu130`) |
| Model | [`RedHatAI/gemma-4-31B-it-FP8-dynamic`](https://huggingface.co/RedHatAI/gemma-4-31B-it-FP8-dynamic) at `260f2143947c491ee6c2885706df5564d80473b7` (30.98 GiB safetensors; 30.63 GiB text-only in VRAM) |
| Keystone | `0.2.3` (`keystone-0.2.3-linux-aarch64`), `keystone start standalone --set host.resource_policy.memory.system.managed_limit=108GiB --set host.resource_policy.memory.system.free_reserve=12GiB` |
| Measured | 2026-12-11 |

## What the file sets, and why

- `kv_cache_dtype: auto` with `memory: {kv_cache: 48GiB}`: keeps the entire KV cache in **unquantized BF16** (avoiding uncalibrated FP8 KV scale defaults) with **450,817 KV tokens** (`3.44×` at 131,072 tokens/request), supporting up to **16 concurrent streams** (`max_concurrent_requests: 16`).
- `language_model_only: true`: skips the vision tower (`30.63 GiB` text-only weights in VRAM, `0.17 GiB` CUDA graphs).
- `vllm: {tool_call_parser: gemma4, reasoning_parser: gemma4}`: enables native Gemma 4 tool-call parsing and separated `reasoning_content`.
- **GB10 managed limit:** Keystone's default 50% unified-memory managed limit (`60.8 GiB` on a 128 GB GB10) is below the `90.1 GiB` startup budget; start standalone with `--set host.resource_policy.memory.system.managed_limit=108GiB --set host.resource_policy.memory.system.free_reserve=12GiB`.

## Run it

```bash
keystone engine add ~/vllm-0.34.0-venv --name vllm
keystone deploy model --file deployment.yaml
keystone start deployment gemma4-31b-fp8-96gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'Content-Type: application/json' \
  -d '{"model":"gemma4-31b-fp8-96gib","messages":[{"role":"user","content":"What is 17*23? Reply with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with Gemma 4's default thinking-off mode. Measurements used a local snapshot of the pinned Hugging Face revision (`260f2143…73b7`), with every other manifest field unchanged.

| | |
|---|---|
| Ready time, cold *(operator observation outside `bench/`)* | 87.7 s (checkpoint digest + load + CUDA graphs with warm torch.compile cache; excludes download) |
| Ready time, warm *(operator observation outside `bench/`)* | 65.0 s |
| Decode, 0.5k / 2k / 8k / 16k / 32k / 64k | **6.52 / 6.41 / 6.30 / 6.13 / 5.89 / 5.53** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 32k / 64k | 1,621 / 1,684 / 1,448 / 1,222 / 930 / 569 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 32k / 64k | 0.303 / 1.21 / 5.57 / 13.2 / 34.7 / 113 s |
| Concurrency 1 / 2 / 4 / 8 / **16** aggregate (512 tok, 3 rounds) | 6.56 / 13.3 / 26.0 / 49.9 / **93.3** tokens/s (6.56 / 6.67 / 6.51 / 6.26 / **5.87** per stream) |
| TTFT p50, 1 / 2 / 4 / 8 / 16 streams | 0.184 / 0.265 / 0.374 / 0.437 / 0.741 s |
| `VLLM::EngineCore` GPU memory *(post-run `nvidia-smi` outside `bench/`)* | **79.66 GiB** (`81,569 MiB` post-91k-retrieval and post-benchmark; 79.17 GiB idle) |
| Machine unified memory in use, max sampled (`MemTotal - MemAvailable`) | 88.6 GiB max (includes OS, engine host RAM, and GPU allocations on unified memory) |

Full `shardiolabs-bench 0.3.1` output (2 runs per context point, 128 output tokens; 3 rounds per concurrency level, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)

![Aggregate concurrency throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/):

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Prefix cache TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 1.55 → 0.35 s (4.39×) | pass at 91,150 tokens (TTFT 232.4 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** named `tool_call_parser: gemma4`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** named `reasoning_parser: gemma4`. Thinking is off by default (`reasoning_tokens: 0`). Sending `chat_template_kwargs: {"enable_thinking": true}` enables thinking per request and cleanly separates `reasoning_content` (`reasoning_tokens: 127`, `content: "391"`, no tag leakage).
- **Structured output:** strict `json_schema` `response_format` returned a schema-valid JSON object.
- **Prefix caching:** on (vLLM default). Measured TTFT drops **4.39×** (1.552 s → 0.353 s on turn 2, 0.361 s on turn 3) across the 2.25k-token shared prefix.

## Accuracy

Run through Keystone 0.2.3 (`temperature: 0`, 16 concurrent streams, 2,048-token GSM8K cap, 512-token Tools cap) using the repo's pinned [GSM8K-250 and Tools-30 suites](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250:** **246/250 (98.4%)**, **0 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, **30/30 valid JSON**, **30/30 right function**, **30/30 required args** ([bench/tools.json](bench/tools.json)).
