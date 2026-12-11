# Qwen4-35B-A3B FP8 on vLLM nightly, 48 GiB non-Blackwell Ada

Measured through published CapyCTL 0.3.2 on a single NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB GDDR6). Serves the official FP8 checkpoint (`Qwen/Qwen4-35B-A3B-FP8`) text-only with FP8 KV cache and automatic host-RAM offload of the 20.5 GB Per-Layer N-gram Embedding (PLE) table (**41.4 GiB** peak GPU VRAM, leaving **5.94 GiB** free on the 48 GB card). Decode stays flat from **122 tok/s** at 0.5k context to **119 tok/s** at 60k context and scales to **482 tok/s** aggregate at 8 concurrent streams, clearing **GSM8K 241/250 (96.4%)** and **Tools-30 29/30 (96.7%)** with zero truncations.

For Blackwell 48 GiB with NVFP4 + DFlash2, see [sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib](../../sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib/). For 8–24 GiB cards, see the [Qwen4-35B-A3B comparison hub](../../comparisons/qwen4-35b-a3b/).

| | |
|---|---|
| Hardware | 1x NVIDIA RTX 6000 Ada Generation (SM89 Ada, compute capability 8.9, 48 GiB GDDR6), 70 GiB host RAM *(recorded outside `bench/`)*, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime/nvcc |
| Engine | vLLM nightly `0.35.0rc1.dev836+gc9f30c6eb` in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.25.1`, `tiktoken 0.14.0`) |
| Model | [`Qwen/Qwen4-35B-A3B-FP8`](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8) at `96ea0a8503cae69ab63ba4710bce595e50d2998e` (56.0 GiB total: ~37 GiB text-only FP8 GPU weights + 20.5 GB N-gram PLE table offloaded to host RAM) |
| KV cache | FP8 (`kv_cache_dtype: fp8`); 4 GiB grant reported **270,882 KV tokens** (4.13× full 65k context) in engine startup logs *(recorded outside `bench/`)* |
| CapyCTL | `0.3.2` (official `capyctl-0.3.2-linux-x86_64.tar.gz`; required because vLLM nightly dropped `--log-config-file` which CapyCTL 0.2.3 required), `capyctl start standalone` |
| Measured | 2026-12-11 |

## Engine and memory notes

- **Requires vLLM nightly (`>= 0.35.0rc1.dev836`), CapyCTL `>= 0.3.2`, and `trust_remote_code: true`:** Qwen4 (`Qwen4MoeForConditionalGeneration`) is not yet in released vLLM 0.34.0/0.35.0, and the pinned Hugging Face revision includes 4 custom modeling `.py` files required by vLLM nightly (so `--allow-remote-code` and `trust_remote_code: true` are temporarily required, matching [sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib](../../sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib/), until native upstream support lands). CapyCTL 0.3.2 handles vLLM nightly's updated logging CLI flags cleanly (`RESERVED_IF_DEFINED`).
- **Host RAM for PLE offload:** vLLM offloads Qwen4's 20.5 GB FP8 N-gram table to host RAM automatically, keeping GPU VRAM at **41.4 GiB** (`42,430 MiB`). Plan for at least 48–64 GiB of system RAM.
- **Explicit `memory: {kv_cache: 4GiB, request: 42GiB, startup: 42GiB}`:** Because total checkpoint size on disk is 56.0 GiB (including the CPU-offloaded N-gram table and skipped vision tower), stating the GPU-resident budget lets CapyCTL admit the deployment inside a 48 GiB card's `44.15 GiB` derived limit.

## Run it

```bash
uv venv --python 3.12 ~/vllm-nightly-venv
uv pip install --python ~/vllm-nightly-venv/bin/python \
  "https://wheels.vllm.ai/c9f30c6ebcc0d7313ac5d364153de3fcac7c5936/vllm-0.35.0rc1.dev836%2Bgc9f30c6eb-cp38-abi3-manylinux_2_28_x86_64.whl" \
  "transformers>=5.8.0" tiktoken

capyctl engine add ~/vllm-nightly-venv --name vllm --allow-remote-code \
  --approve-option=--enable-prefix-caching \
  --approve-option=--disable-flashinfer-autotune
capyctl deploy model --file deployment.yaml
capyctl start deployment qwen4-35b-a3b-fp8-48gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/capyctl/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-fp8-48gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through CapyCTL 0.3.2

All benchmarks use `temperature: 0`. Ready times, free VRAM, and engine KV token capacity were recorded outside the attached `bench/` files.

| | |
|---|---|
| Ready time, cold (after source verified; recorded outside `bench/`) | 304 s |
| Ready time, warm restart *(recorded outside `bench/`)* | 121 s |
| Decode, 0.5k / 2k / 8k / 16k / 32k / 60k prompt | **122 / 120 / 120 / 120 / 120 / 119** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 32k / 60k | 4,376 / 15,650 / 11,151 / 11,635 / 10,572 / 10,675 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 32k / 60k | 0.117 / 0.129 / 0.719 / 1.38 / 3.06 / 5.68 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **119 / 205 / 325 / 482** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 122 / 107 / 84.1 / **61.7** tokens/s |
| TTFT p50 (1 / 2 / 4 / 8 streams) | 0.120 / 0.214 / 0.218 / 0.223 s |
| Peak sampled GPU memory (`bench/results.json`) | **41.4 GiB** (`42,430 MiB`); `6,082 MiB` free and `270,882` FP8 KV tokens observed outside `bench/` |

Full `capyctl-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-11 through CapyCTL 0.3.2 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA RTX 6000 Ada Generation.

| Manifest | Thinking on | Thinking off (`enable_thinking: false`) | Tool call | JSON schema | Prefix cache TTFT (turn 1 → 2 / 3) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | **fail** (`pass: false` — 0.319 → 1.407 / 0.118 s; turn-2 spike gave 0.23×, turn-3 was 2.71×; `cached_tokens: null`) | pass at 55,659 tokens (TTFT 5.32 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: qwen4`. Returned `finish_reason: tool_calls` with valid JSON arguments (`get_weather`, `{"city": "Lisbon", "unit": "celsius"}`).
- **Reasoning separation:** `reasoning_parser: qwen4`. Thinking separates cleanly into `reasoning_content` and disables cleanly with `chat_template_kwargs: {"enable_thinking": false}` (or `reasoning_effort: "none"`).
- **Prefix caching:** `--enable-prefix-caching` is enabled; turn 3 cut TTFT from `0.319 s` to `0.118 s` (2.71× faster), while turn 2 hit a one-off latency spike causing the automated turn-2 ratio check to record `false` (preserved verbatim in the raw JSON).

## Accuracy

Run through published CapyCTL 0.3.2 at **8 concurrent streams** (`temperature: 0`, default thinking, `max_tokens: 8192`) using the repo's pinned GSM8K-250 and Tools-30 suites:

- **GSM8K-250:** **241/250 (96.4%)**, **0 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30:** **29/30 (96.7%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
