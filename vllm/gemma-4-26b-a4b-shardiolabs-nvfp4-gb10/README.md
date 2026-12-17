# Gemma 4 26B-A4B Shardio Labs NVFP4 on vLLM 0.34.0 with Google MTP3 drafts, one GB10

Re-verified through Keystone 0.2.3 on vLLM 0.34.0 with pinned `model.draft` (no hardcoded local drafter path), verified `gemma4` tool and reasoning parsers, prefix caching (**98.24%** cached prompt hit rate), and Google MTP depth 3.

| | |
|---|---|
| Hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, kernel `6.17.0-1031-nvidia`, NVIDIA driver 580.173.02, CUDA 13.0 |
| Engine | vLLM 0.34.0 in a venv (torch 2.14.0+cu130, transformers 5.22.2), Python 3.12 |
| Model | [`shardiolabs/Gemma-4-26B-A4B-NVFP4`](https://huggingface.co/shardiolabs/Gemma-4-26B-A4B-NVFP4) at `241dbe0757d0fca815530e9216de6affb43565ff`, r3: searched NVFP4 routed experts, FP8 dense MLP/attention/output head; 17,875,114,764-byte tensor payload |
| Drafter | [`google/gemma-4-26B-A4B-it-assistant`](https://huggingface.co/google/gemma-4-26B-A4B-it-assistant) at `6e5aaaf4c42b98394530b8fda2e95cadd65c151c`, 0.78 GiB safetensors (`model.draft`, MTP depth 3) |
| Keystone | 0.2.3 release; `keystone start standalone`; `lmcache: off` |
| Measured | 2026-12-11 (vLLM 0.34.0 refresh through Keystone 0.2.3) |

**Use vLLM MTP depth 3 across context lengths.** On vLLM 0.34.0 through Keystone 0.2.3, this recipe measures **72.7 tokens/s aggregate (73.4 per stream) at C1 and 298 tokens/s aggregate (43.3 per stream) at C8**, holding **70.3–62.9 tokens/s** from 0.5k to 32k context. Native task quality is **244/250 (97.6%) GSM8K** (0 truncated, 0 errors) and **30/30 (100%) tool calls**.

The [comparison](../../comparisons/gemma-4-26b-a4b-nvfp4-builds-gb10/) includes no-draft controls and the [family ablation](../../comparisons/gemma-4-26b-a4b-nvfp4-builds-gb10/tensors/ablation/results/summary.md). The [SGLang DFlash8 recipe](../../sglang/gemma-4-26b-a4b-shardiolabs-nvfp4-gb10/) is an alternative for short/medium prompts.

### The checkpoint

r3 is made from [`google/gemma-4-26B-A4B-it`](https://huggingface.co/google/gemma-4-26B-A4B-it) at `4d7ae4984b7db7de8f8457170b3f1a419ee76d52` by [`convert/`](convert/):

| Tensors | Stored format |
|---|---|
| Routed experts: 11,520 gate/up/down matrices | NVFP4 W4A4, group 16, searched block scales |
| Dense MLP: 90 projections; attention: 115 projections | FP8 E4M3 W8A8, scalar FP32 weight and calibrated static input scales |
| Separate, untied output head | Per-tensor FP8 E4M3 |
| Input embedding, router, norms, learned layer scalars, vision | Unchanged BF16 |
| KV cache | FP8 E4M3 declared by serving flags (`kv_cache_dtype: fp8_e4m3`) |

See [`convert/NOTES.md`](convert/NOTES.md) for shard SHA-256s, calibration audit, and build commands, and [`convert/MODEL_CARD.md`](convert/MODEL_CARD.md) for its Hugging Face card.

### The settings

- **Google assistant MTP depth 3 via `model.draft`:** Keystone pins and resolves `google/gemma-4-26B-A4B-it-assistant@6e5aaaf4c42b98394530b8fda2e95cadd65c151c` directly without requiring a manual drafter path in `deployment.yaml`. Mean accepted length across the vLLM 0.34.0 sweep is **2.82 tokens/step** (including bonus).
- **131,072 context, 4,096 batched tokens, 40 GiB FP8 E4M3 KV pool, `lmcache: "off"`, `residency: restart_only`.**
- **Gemma 4 tool and reasoning parsers (`tool_call_parser: gemma4`, `reasoning_parser: gemma4`):** Gemma 4's source template defaults to thinking off; send `chat_template_kwargs: {"enable_thinking": true}` per request to enable separated `reasoning_content`.

## Run it

Register vLLM 0.34.0 and start Keystone 0.2.3 standalone:

```bash
CUDA_HOME=/usr/local/cuda-13.0 keystone engine add /path/to/vllm-0.34.0-venv \
  --name vllm --approve-option=--speculative-config
keystone start standalone \
  --set host.resource_policy.memory.system.managed_limit=104GiB \
  --set host.resource_policy.memory.system.free_reserve=10GiB
```

In another terminal, from this directory:

```bash
keystone deploy model --file deployment.yaml
keystone start deployment gemma4-26b-a4b-keystone-nvfp4-vllm --wait
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'Content-Type: application/json' \
  -d '{"model":"gemma4-26b-a4b-keystone-nvfp4-vllm","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"temperature":0,"max_tokens":512}' <<< "Authorization: Bearer $KEY"
```

The shipped [`deployment.yaml`](deployment.yaml) pins both `model.source` (explicit runtime files) and `model.draft` on Hugging Face and validated offline on both Keystone `0.2.0-rc.2` and `0.2.3`. The qualification run materialized `model.draft` from Hugging Face through Keystone and used a hash-verified local copy of the pinned target commit (`241dbe0757d0fca815530e9216de6affb43565ff`), changing no engine settings.

## Measured through Keystone 0.2.3 (vLLM 0.34.0)

| Measurement | vLLM 0.34.0 (Keystone 0.2.3) | Prior vLLM 0.32.0 (Keystone 0.1.12) |
|---|---:|---:|
| Ready, cold (first start + compile; recorded outside `bench/`) | 1,155.67 s | — |
| Ready, warm restart *(recorded outside `bench/`)* | **63.53 s** | — |
| Aggregate tokens/s, 1 / 2 / 4 / **8** streams | **72.7 / 132 / 196 / 298** | 76.36 (c1) / 297.10 (c8) |
| Per-stream decode, 1 / 2 / 4 / 8 streams (tok/s) | **73.4 / 67.6 / 53.0 / 43.3** | — |
| Short TTFT p50, 1 / 2 / 4 / 8 streams (s) | **0.080 / 0.100 / 0.154 / 0.181** | — |
| Context decode, 0.5k / 2k / 8k / 16k / 32k (tok/s) | **70.3 / 67.7 / 67.7 / 62.9 / 62.9** | — |
| Context prompt processing, 0.5k / 2k / 8k / 16k / 32k (tok/s) | **4,270 / 8,860 / 8,657 / 7,522 / 5,850** | — |
| Context TTFT, 0.5k / 2k / 8k / 16k / 32k (s) | **0.115 / 0.229 / 0.932 / 2.14 / 5.52** | — |
| Mean accepted length across sweep (incl. bonus) | **2.82** (20,946 accepted / 11,483 drafts) | — |
| Engine GPU memory (`VLLM::EngineCore`, ready / post-bench; recorded outside `bench/`) | 61,586 / 62,154 MiB (60.1–60.7 GiB) | — |
| Peak sampled unified memory in use (`MemTotal - MemAvailable`, `bench/results.json`) | **75.9 GiB** | — |
| GSM8K-250 / Tools-30 | **244/250 (97.6%, 0 trunc)** / **30/30** | 244/250 / 30/30 |

Full `shardiolabs-bench 0.3.1` output (2 runs per context point, 128 output tokens; 3 rounds at 1, 2, 4, and 8 streams, 512 output tokens, `temperature: 0`, source-template default thinking off): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length](bench/charts/context-decode_tps.png)

![Aggregate throughput across 1 to 8 concurrent streams](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 on vLLM 0.34.0 with [verify_chat_contract.py](../../tools/chat-contract/) and vLLM's `/metrics` prefix-cache counters:

| Check | Result | Detail | Raw |
|---|---|---|---|
| Thinking on (`enable_thinking: true`) | **pass** | `content: "391"`, `reasoning_len: 225`, zero tag leaks | [contract.json](bench/contract/contract.json) |
| Thinking off (default / `enable_thinking: false`) | **pass** | `content: "399"`, `reasoning_len: 0`, zero tag leaks | [contract.json](bench/contract/contract.json) |
| Tool call (`gemma4` parser) | **pass** | `get_weather({"city":"Lisbon","unit":"celsius"})`, `finish_reason: tool_calls` (`0.301 s`) | [contract.json](bench/contract/contract.json) |
| JSON schema (`response_format`) | **pass** | Exact strict schema match (`name`, `score`, `tags`) | [contract.json](bench/contract/contract.json) |
| Prefix caching | **pass via `/metrics`** *(standard probe `pass: false`)* | `/metrics` confirmed **98.24%** cached hit rate (`5,760 / 5,863` tokens on turn 2, latency `0.764 → 0.209 s`); standard verifier recorded `pass: false` because vLLM returned `cached_tokens: null` and streaming TTFT speedup `0.266 → 0.106 s` (`2.53×`) fell below its `3.0×` fallback threshold | [contract.json](bench/contract/contract.json) · [contract-extra.json](bench/contract/contract-extra.json) |
| Long-context retrieval (32k) | **pass** | Exact needle `ORBIT-9481-COBALT` at 30,391 tokens (TTFT `5.193 s`) | [contract.json](bench/contract/contract.json) |

## Accuracy

Run through Keystone 0.2.3 on vLLM 0.34.0 (`temperature: 0`, 8 concurrent streams, source-template default thinking off) using the repo's [scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250 (`max_tokens: 2048`):** **244/250 (97.6%)**, **0 truncated**, **0 HTTP errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30 (`max_tokens: 2048`):** **30/30 (100%)**, 30/30 valid JSON, 30/30 right function, 30/30 required args present, **0 HTTP errors** ([bench/tools.json](bench/tools.json)).

## Limits and operator notes

Only GB10 was measured. Vision/multimodal quality and other hardware are unqualified. No parking/waking qualification is claimed (`residency: restart_only`).
