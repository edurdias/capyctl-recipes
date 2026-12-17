# Qwen4-35B-A3B FP8 on stock vLLM 0.35.0, 48 GiB tier (65k, zero remote code)

Measured through Keystone 0.4.0 on a single NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB VRAM; **41.5 GiB** peak sampled GPU VRAM; `request: 42GiB`). Upgrades this recipe from the earlier unreleased vLLM nightly (`trust_remote_code: true`) to **stock upstream `vLLM 0.35.0`** with no engine patches and **`trust_remote_code: false`**, serving [`shardiolabs/Qwen4-35B-A3B-FP8`](https://huggingface.co/shardiolabs/Qwen4-35B-A3B-FP8) (rebuilt from pinned [`Qwen/Qwen4-35B-A3B-FP8`](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8) via [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py) with byte-identical weights).

| | |
|---|---|
| Hardware | 1x NVIDIA RTX 6000 Ada Generation (SM89, 48 GiB VRAM), 70 GiB host RAM, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime |
| Engine | Stock `vLLM 0.35.0` in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.25.1`), no patches, `trust_remote_code: false` |
| Model | [`shardiolabs/Qwen4-35B-A3B-FP8`](https://huggingface.co/shardiolabs/Qwen4-35B-A3B-FP8) at `27d06300363e4d46090bce88b551e66d9b79b52d` (41 pinned files, 56.03 GiB safetensors; byte-identical weights from `Qwen/Qwen4-35B-A3B-FP8@96ea0a8503cae69ab63ba4710bce595e50d2998e`, rebuilt by [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py)) |
| KV cache | FP8 (`kv_cache_dtype: fp8`), `4GiB` grant (`65,536` context, `8` concurrent streams, text-only `language_model_only: true`) |
| Parsers | `reasoning_parser: qwen3`, `tool_call_parser: qwen3_coder` |
| Keystone | `0.4.0`, `keystone start standalone` |
| Measured | 2026-12-16 |

## Sizing and compatibility notes

- **Native 48 GiB fit with zero remote code:** GPU-resident FP8 weights (~37 GiB text-only) plus `4GiB` FP8 KV cache peaked at **41.5 GiB** (`42,420 MiB` observed via `nvidia-smi` outside `bench/`), while the 20.5 GiB N-gram PLE table is staged in host RAM automatically by vLLM's native `qwen4_exp` loader.
- **Zero remote code on stock vLLM 0.35.0:** [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py) updates `config.json` to `qwen4_exp` / `Qwen4ExpForConditionalGeneration`, promotes upstream `tokenizer-compat/` to root, and omits all `.py` files while keeping all 33 `.safetensors` shards byte-identical.
- **NVFP4 alternatives:** For higher throughput and longer context (`131k`) on 48 GiB, or to fit a 32 GiB card, see [vllm/qwen4-35b-a3b-nvfp4-48gib](../qwen4-35b-a3b-nvfp4-48gib/) (`36.4 GiB` peak, `563 tok/s` C8 agg) and [vllm/qwen4-35b-a3b-nvfp4-32gib](../qwen4-35b-a3b-nvfp4-32gib/) (`28.4 GiB` peak).

## Run it

```bash
keystone engine add ~/vllm-0.35.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--enable-prompt-tokens-details \
  --approve-option=--disable-flashinfer-autotune
keystone deploy model --file deployment.yaml
keystone start deployment qwen4-35b-a3b-fp8-48gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-fp8-48gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.4.0

All benchmarks use `temperature: 0`. Context rows report 3-request medians (128 output tokens); concurrency rows report 5-round medians (512 output tokens).

| | |
|---|---|
| Decode median, 0.5k / 2k / 8k / 16k / 32k / 60k prompt (3 runs/point) | **116 / 114 / 114 / 114 / 114 / 114** tokens/s |
| Prompt processing median, 0.5k / 2k / 8k / 16k / 32k / 60k (3 runs/point) | 3,321 / 12,668 / 8,370 / 8,139 / 7,465 / 8,093 tokens/s |
| Time to first token median, 0.5k / 2k / 8k / 16k / 32k / 60k (3 runs/point) | 0.156 / 0.161 / 0.966 / 1.97 / 4.33 / 7.46 s |
| Concurrency aggregate median (1 / 2 / 4 / **8** streams, 5 rounds, 512 tok) | **112 / 182 / 306 / 458** tokens/s |
| Per-stream decode median, pooled across 5 rounds (1 / 2 / 4 / **8** streams) | 115 / 96.2 / 80.0 / **59.4** tokens/s |
| TTFT p50, pooled across 5 rounds (1 / 2 / 4 / 8 streams) | 0.153 / 0.301 / 0.308 / 0.321 s |
| Peak sampled used GPU memory (`bench/results.json`) | **41.5 GiB** (`42,420 MiB` observed via `nvidia-smi` outside `bench/`) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-16 through Keystone 0.4.0 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA RTX 6000 Ada 48 GB.

| Manifest | Thinking on | Thinking off (`enable_thinking`) | Tool call | JSON schema | Prefix cache (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (12 reasoning tok, `391`) | pass (`0` reasoning tok, `399`) | pass (`qwen3_coder`) | pass | **88.48%** cached (`2112/2387`, turn 3 TTFT `0.136 s` vs `0.380 s` cold; `pass: false` under 90% threshold due to 528-tok hybrid alignment) | pass at 49,674 tokens (TTFT 6.02 s) | [JSON](bench/contract/deployment.json) |
