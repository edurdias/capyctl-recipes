# Qwen4-35B-A3B NVFP4 on stock vLLM 0.35.0, 48 GiB tier (131k, zero remote code)

Measured through Keystone 0.4.0 on a single NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB VRAM; **36.4 GiB** peak sampled GPU VRAM; `request: 42GiB`). Runs stock upstream `vLLM 0.35.0` with no engine patches and **`trust_remote_code: false`**, serving [`shardiolabs/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/shardiolabs/Qwen4-35B-A3B-NVFP4) (rebuilt from pinned [`RadixArk/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4) via [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py) with byte-identical weights) at `131,072` context, `12GiB` FP8 KV cache, and 8 concurrent streams.

| | |
|---|---|
| Hardware | 1x NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB VRAM), 70 GiB host RAM, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime |
| Engine | Stock `vLLM 0.35.0` in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.25.1`), no patches, `trust_remote_code: false` |
| Model | [`shardiolabs/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/shardiolabs/Qwen4-35B-A3B-NVFP4) at `beb441a3238ca0d713e3d51c920ff40e904ce6c9` (20 pinned files, 43.66 GiB safetensors; byte-identical weights from `RadixArk/Qwen4-35B-A3B-NVFP4@b5e5f103d0413640b83981af5b9cb932fd0e6d53`, rebuilt by [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py)) |
| KV cache | FP8 (`kv_cache_dtype: fp8`), `12GiB` grant (`131,072` context, `8` concurrent streams, text-only `language_model_only: true`) |
| Parsers | `reasoning_parser: qwen3`, `tool_call_parser: qwen3_coder` |
| Keystone | `0.4.0`, `keystone start standalone` |
| Measured | 2026-12-16 |

## Sizing and compatibility notes

- **Native 48 GiB fit with 131k context:** Sampled GPU VRAM peaked at **36.4 GiB** (`37,168 MiB` observed via `nvidia-smi` outside `bench/`), fitting cleanly inside Keystone's default `44.1 GiB` standalone limit on a 48 GiB card while delivering full `131,072`-token context and flat `121 → 118 tok/s` decode across `0.5k–60k`.
- **Zero remote code on stock vLLM 0.35.0:** [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py) updates `config.json` to `qwen4_exp` / `Qwen4ExpForConditionalGeneration`, promotes upstream `tokenizer-compat/` to root, and omits all `.py` files while keeping every `.safetensors` shard byte-identical.
- **Other tiers:** See [vllm/qwen4-35b-a3b-nvfp4-32gib](../qwen4-35b-a3b-nvfp4-32gib/) (projected 32 GiB fit, `28.4 GiB` peak), [vllm/qwen4-35b-a3b-fp8-48gib](../qwen4-35b-a3b-fp8-48gib/) (FP8 weights on 48 GiB), and [vllm/qwen4-35b-a3b-nvfp4-80gib](../qwen4-35b-a3b-nvfp4-80gib/) (80 / 96 / 128 GiB tier).

## Run it

```bash
keystone engine add ~/vllm-0.35.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--enable-prompt-tokens-details \
  --approve-option=--disable-flashinfer-autotune
keystone deploy model --file deployment.yaml
keystone start deployment qwen4-35b-a3b-nvfp4-48gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-nvfp4-48gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.4.0

All benchmarks use `temperature: 0`. Context rows report 3-request medians (128 output tokens); concurrency rows report 5-round medians (512 output tokens).

| | |
|---|---|
| Decode median, 0.5k / 2k / 8k / 16k / 32k / 60k prompt (3 runs/point) | **121 / 119 / 120 / 119 / 119 / 118** tokens/s |
| Prompt processing median, 0.5k / 2k / 8k / 16k / 32k / 60k (3 runs/point) | 4,042 / 12,695 / 5,756 / 6,080 / 9,068 / 9,548 tokens/s |
| Time to first token median, 0.5k / 2k / 8k / 16k / 32k / 60k (3 runs/point) | 0.122 / 0.159 / 1.39 / 2.67 / 3.58 / 6.35 s |
| Concurrency aggregate median (1 / 2 / 4 / **8** streams, 5 rounds, 512 tok) | **117 / 196 / 353 / 563** tokens/s |
| Per-stream decode median, pooled across 5 rounds (1 / 2 / 4 / **8** streams) | 120 / 104 / 92.8 / **73.3** tokens/s |
| TTFT p50, pooled across 5 rounds (1 / 2 / 4 / 8 streams) | 0.136 / 0.311 / 0.289 / 0.314 s |
| Peak sampled used GPU memory (`bench/results.json`) | **36.4 GiB** (`37,168 MiB` observed via `nvidia-smi` outside `bench/`) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-16 through Keystone 0.4.0 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA RTX 6000 Ada 48 GB.

| Manifest | Thinking on | Thinking off (`enable_thinking`) | Tool call | JSON schema | Prefix cache (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (12 reasoning tok, `391`) | pass (`0` reasoning tok, `399`) | pass (`qwen3_coder`) | pass | **86.42%** cached (`2112/2444`, `0.372 → 0.142 s`, **2.62×** speedup; `pass: false` under 90% threshold due to 528-tok hybrid alignment) | pass at 59,619 tokens (TTFT 6.81 s) | [JSON](bench/contract/deployment.json) |
