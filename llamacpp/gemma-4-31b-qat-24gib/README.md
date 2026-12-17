# Gemma 4 31B QAT Q4_0 on llama.cpp 1.1.0, 24 GiB (2x32k C2)

Measured through published Keystone 0.2.3 on one NVIDIA GB10 (128 GB unified memory); **24 GiB discrete-card fit is projected** from the GB10 measurement. Keeps all 60 dense layers of Google's official QAT Q4_0 checkpoint and two 32,768-token `q8_0` KV slots **100% GPU-resident** at **21.19 GiB** (`21,697 MiB` `llama-server` GPU allocation observed post-benchmark, leaving ~2.81 GiB headroom on a nominal 24 GiB GPU; `resources.gpu: 22400MiB` = `21.88 GiB` clears Keystone 0.2.3's default 8% discrete standalone reserve of `22.08 GiB` managed), hitting **11.8 tok/s** single-stream (0.5k) to **8.77 tok/s** (30k) and **22.8 tok/s** aggregate across 2 concurrent streams on GB10 while scoring **244/250 (97.6%)** on GSM8K and **30/30 (100%)** on tool calls.

Other tiers in this Gemma 4 31B ladder: [24 GiB llama.cpp QAT (this recipe)](.) · [32 GiB vLLM NVFP4](../../vllm/gemma-4-31b-nvfp4-32gib/) · [48 GiB vLLM FP8](../../vllm/gemma-4-31b-fp8-48gib/) · [96–128 GiB vLLM FP8 BF16-KV](../../vllm/gemma-4-31b-fp8-96gib/) · [side-by-side ladder comparison](../../comparisons/gemma-4-31b-gb10-ladder/).

| | |
|---|---|
| Test hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 (measured on GB10; discrete 24 GiB fit projected) |
| System | Ubuntu 24.04, NVIDIA driver 580.173.02, CUDA 13.0 |
| Engine | llama.cpp `llama-server` `1.1.0` (commit `1715275`, `-DGGML_CUDA=ON`) |
| Model | [`google/gemma-4-31B-it-qat-q4_0-gguf`](https://huggingface.co/google/gemma-4-31B-it-qat-q4_0-gguf) at `59dde24573e7e61570dba08b18a2e1fe246955ed`, `gemma-4-31B_q4_0-it.gguf` (16.44 GiB / 17.65 GB, SHA-256 `179cfb99212709597eae5929112cfca677e1bbf566178b479ae1da0c4772874b`) |
| Keystone | `0.2.3` (`keystone-0.2.3-linux-aarch64`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Slot sizing inside 24 GiB

Each 32,768-token `q8_0` KV slot adds about **2.20 GiB** (`2,254 MiB`) of GPU memory on Gemma 4 31B's hybrid attention layout (50 sliding-window + 10 full-attention layers; operator `nvidia-smi` readings recorded on GB10 outside `bench/`):

| Slots (`32,768` ctx, `q8_0` KV) | `llama-server` GPU memory (`nvidia-smi`, observed) | Projected 24 GiB card fit |
|---|---:|---|
| **2x32k (default)** | **21.19 GiB** (`21,697 MiB`) | Yes (`22400MiB` reservation clears 8% standalone reserve) |
| 3x32k | 23.38 GiB (`23,943 MiB`) | Exceeds 8% standalone limit (`22.08 GiB` managed) |
| 4x32k | 25.58 GiB (`26,196 MiB`) | No (exceeds 24 GiB) |

## Run it

The manifest pins the GGUF at the commit above, so no manual download is needed: the host downloads and verifies it into its model store (`~/models/sources`) on the first start. `keystone start deployment --wait` waits at most 900 s for that download; if it takes longer, re-running resumes the wait.

```bash
keystone engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment gemma4-31b-24gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'Content-Type: application/json' \
  -d '{"model":"gemma4-31b-24gib","messages":[{"role":"user","content":"What is 17*23? Reply with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with `--reasoning off` (matching Gemma 4's source template default in vLLM). Measurements used a local copy of `gemma-4-31B_q4_0-it.gguf` whose SHA-256 matches the pinned Hugging Face revision (`179cfb99…874b`), with every other manifest field unchanged.

| | |
|---|---|
| Ready time, cold *(operator observation outside `bench/`)* | 25.4 s (local checkpoint digest + load; excludes one-time download) |
| Ready time, warm *(operator observation outside `bench/`)* | 18.3 s |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | **11.8 / 11.4 / 10.7 / 9.90 / 8.77** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 636 / 703 / 742 / 716 / 652 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.779 / 2.89 / 10.8 / 22.3 / 46.2 s |
| Concurrency 1 / **2** / 4 aggregate (512 tok, 3 rounds) | 11.8 / **22.8** / 22.9 tokens/s (11.9 / **11.5** / 11.5 per stream) |
| TTFT p50, 1 / 2 / 4 streams | 0.230 / 0.358 / 22.8 s |
| `llama-server` GPU memory *(post-run `nvidia-smi` outside `bench/`)* | **21.19 GiB** (`21,697 MiB` after 28k retrieval and benchmark) |
| Machine unified memory in use, max sampled (`MemTotal - MemAvailable`) | 28.7 GiB max (`28.6 GiB` highest point median; includes OS, weights, KV cache, and page cache) |

Full `shardiolabs-bench 0.3.1` output (3 runs per context point, 128 output tokens; 3 rounds per concurrency level, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)

![Aggregate concurrency throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/):

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 98.8% / 98.7% | 3.28 → 0.71 s (4.59×) | pass at 26,606 tokens (TTFT 40.2 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto` with `--reasoning off`, so thinking is off by default (`reasoning_content` empty, matching vLLM's default). Sending `chat_template_kwargs: {"enable_thinking": true}` enables thinking per request, separating `reasoning_content` cleanly with no tag leakage into `content`.
- **Structured output:** strict `json_schema` `response_format` returned a schema-valid JSON object.
- **Prefix caching:** on (llama.cpp default); 98.8% cached prompt tokens on turn 2 and 98.7% on turn 3 (4.59× TTFT speedup).

## Sampling

The manifest sets no sampler flags, so llama.cpp defaults apply unless the request overrides them. All benchmark and accuracy runs on this page use `temperature: 0`.

## Accuracy

Run through Keystone 0.2.3 (`temperature: 0`, 2 concurrent streams, 2,048-token GSM8K cap, 512-token Tools cap) using the repo's pinned [GSM8K-250 and Tools-30 suites](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250:** **244/250 (97.6%)**, **0 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **30/30 (100%)**, **30/30 valid JSON**, **30/30 right function**, **30/30 required args** ([bench/tools.json](bench/tools.json)).
