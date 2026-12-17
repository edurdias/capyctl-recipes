# Qwen4-35B-A3B NVFP4 on stock vLLM 0.35.0, 32 GiB tier (32k, zero remote code)

Measured through Keystone 0.4.0 on a single NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB VRAM) as a projected 32 GiB discrete fit (**28.4 GiB** peak sampled GPU VRAM; `request: 29GiB`). Runs stock upstream `vLLM 0.35.0` with no engine patches and **`trust_remote_code: false`**, serving [`shardiolabs/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/shardiolabs/Qwen4-35B-A3B-NVFP4) (rebuilt from pinned [`RadixArk/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4) via [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py) with byte-identical weights). The 20.5 GiB N-gram PLE table is staged in host RAM automatically by vLLM's native `qwen4_exp` implementation.

| | |
|---|---|
| Target hardware | Projected 32 GiB discrete GPU fit (SM75+ / SM89+ Ada/Blackwell; Marlin W4A16/FP8 mixed precision) + ~40 GiB available host RAM for host-staged PLE |
| Measured on | 1x NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB VRAM), 70 GiB host RAM, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime |
| Engine | Stock `vLLM 0.35.0` in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.25.1`), no patches, `trust_remote_code: false` |
| Model | [`shardiolabs/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/shardiolabs/Qwen4-35B-A3B-NVFP4) at `beb441a3238ca0d713e3d51c920ff40e904ce6c9` (20 pinned files, 43.66 GiB safetensors; byte-identical weights from `RadixArk/Qwen4-35B-A3B-NVFP4@b5e5f103d0413640b83981af5b9cb932fd0e6d53`, rebuilt by [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py)) |
| KV cache | FP8 (`kv_cache_dtype: fp8`), `4GiB` grant (`32,768` context, `8` concurrent streams, text-only `language_model_only: true`) |
| Parsers | `reasoning_parser: qwen3`, `tool_call_parser: qwen3_coder` |
| Keystone | `0.4.0`, `keystone start standalone` |
| Measured | 2026-12-16 |

## Sizing and compatibility notes

- **Zero remote code on stock vLLM 0.35.0:** Stock `vLLM 0.35.0` natively ships the complete Qwen4-35B-A3B implementation (`qsa`, `ple`, `ngram_embedding`, `host_staged_embedding`, `hyperconnection`) under the `qwen4_exp` / `Qwen4ExpForConditionalGeneration` identifier, and upstream ships standard zero-remote-code Hugging Face tokenizer files inside `tokenizer-compat/`. [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py) updates `config.json` to `qwen4_exp`, promotes `tokenizer-compat/` to root, and omits all `.py` files while keeping every `.safetensors` shard byte-identical.
- **Projected 32 GiB fit:** With `memory: {request: 29GiB, kv_cache: 4GiB, startup: 29GiB}`, sampled GPU VRAM peaked at **28.4 GiB** (`28,994 MiB` observed via `nvidia-smi` outside `bench/`), leaving ~3.6 GiB of headroom on a 32 GiB card.
- **Larger tiers:** See [vllm/qwen4-35b-a3b-nvfp4-48gib](../qwen4-35b-a3b-nvfp4-48gib/) (`131k` context, `12GiB` FP8 KV, `36.4 GiB` peak), [vllm/qwen4-35b-a3b-fp8-48gib](../qwen4-35b-a3b-fp8-48gib/) (FP8 weights on 48 GiB), and [vllm/qwen4-35b-a3b-nvfp4-80gib](../qwen4-35b-a3b-nvfp4-80gib/) (80 / 96 / 128 GiB tier).

## Run it

```bash
keystone engine add ~/vllm-0.35.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--enable-prompt-tokens-details \
  --approve-option=--disable-flashinfer-autotune
keystone deploy model --file deployment.yaml
keystone start deployment qwen4-35b-a3b-nvfp4-32gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-nvfp4-32gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.4.0

All benchmarks use `temperature: 0`. Context rows report 3-request medians (128 output tokens); concurrency rows report 5-round medians (512 output tokens).

| | |
|---|---|
| Decode median, 0.5k / 2k / 8k / 16k / 24k / 30k prompt (3 runs/point) | **121 / 119 / 119 / 120 / 120 / 119** tokens/s |
| Prompt processing median, 0.5k / 2k / 8k / 16k / 24k / 30k (3 runs/point) | 3,451 / 13,259 / 9,204 / 7,714 / 7,799 / 8,353 tokens/s |
| Time to first token median, 0.5k / 2k / 8k / 16k / 24k / 30k (3 runs/point) | 0.148 / 0.154 / 0.885 / 2.07 / 3.09 / 3.62 s |
| Concurrency aggregate median (1 / 2 / 4 / **8** streams, 5 rounds, 512 tok) | **117 / 198 / 352 / 566** tokens/s |
| Per-stream decode median, pooled across 5 rounds (1 / 2 / 4 / **8** streams) | 121 / 105 / 93.2 / **73.9** tokens/s |
| TTFT p50, pooled across 5 rounds (1 / 2 / 4 / 8 streams) | 0.145 / 0.288 / 0.315 / 0.316 s |
| Peak sampled used GPU memory (`bench/results.json`) | **28.4 GiB** (`28,994 MiB` observed via `nvidia-smi` outside `bench/`) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-16 through Keystone 0.4.0 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA RTX 6000 Ada 48 GB.

| Manifest | Thinking on | Thinking off (`enable_thinking`) | Tool call | JSON schema | Prefix cache (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (12 reasoning tok, `391`) | pass (`0` reasoning tok, `399`) | pass (`qwen3_coder`) | pass | **88.48%** cached (`2112/2387`, `0.385 → 0.153 s`, **2.53×** speedup; `pass: false` under 90% threshold due to 528-tok hybrid alignment) | pass at 23,844 tokens (TTFT 2.88 s) | [JSON](bench/contract/deployment.json) |
