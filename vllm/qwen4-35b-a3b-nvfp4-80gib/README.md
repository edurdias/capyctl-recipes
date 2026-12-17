# Qwen4-35B-A3B NVFP4 on stock vLLM 0.35.0, 80+ GiB tier (262k, zero remote code)

Measured through Keystone 0.4.0 on a single NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e; **58.6 GiB** peak sampled GPU VRAM; `request: 64GiB`). Runs stock upstream `vLLM 0.35.0` with no engine patches and **`trust_remote_code: false`**, serving [`shardiolabs/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/shardiolabs/Qwen4-35B-A3B-NVFP4) (rebuilt from pinned [`RadixArk/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4) via [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py) with byte-identical weights) at `262,144` context, `32GiB` BF16 (`auto`) KV cache, and 8 concurrent streams — covering 80 GiB, 96 GiB, and 128 GiB GPUs with **6/6 contract PASS**.

| | |
|---|---|
| Target hardware | 80 GiB / 96 GiB discrete GPUs (SM80+ Ampere/Ada/Hopper/Blackwell) and 128 GiB unified-memory hosts + ~40 GiB available host RAM for host-staged PLE |
| Measured on | 1x NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e), x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime |
| Engine | Stock `vLLM 0.35.0` in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.25.1`), no patches, `trust_remote_code: false` |
| Model | [`shardiolabs/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/shardiolabs/Qwen4-35B-A3B-NVFP4) at `beb441a3238ca0d713e3d51c920ff40e904ce6c9` (20 pinned files, 43.66 GiB safetensors; byte-identical weights from `RadixArk/Qwen4-35B-A3B-NVFP4@b5e5f103d0413640b83981af5b9cb932fd0e6d53`, rebuilt by [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py)) |
| KV cache | BF16 (`kv_cache_dtype: auto`), `32GiB` grant (`262,144` context, `8` concurrent streams, text-only `language_model_only: true`) |
| Parsers | `reasoning_parser: qwen3`, `tool_call_parser: qwen3_coder` |
| Keystone | `0.4.0`, `keystone start standalone` |
| Measured | 2026-12-16 |

## Sizing and compatibility notes

- **80 / 96 / 128 GiB fit with 262k BF16 KV:** Sampled GPU VRAM peaked at **58.6 GiB** (`59,420 MiB` observed via `nvidia-smi` outside `bench/`), fitting cleanly inside Keystone's default standalone limit on an 80 GiB GPU as well as 96 GiB discrete cards and 128 GiB GB10 hosts. Because Ampere (SM80) lacks native FP8 KV paths, `kv_cache_dtype: auto` keeps KV unquantized in BF16 across all SM80+ cards.
- **Zero remote code on stock vLLM 0.35.0:** [convert/patch_qwen4_compat.py](convert/patch_qwen4_compat.py) updates `config.json` to `qwen4_exp` / `Qwen4ExpForConditionalGeneration`, promotes upstream `tokenizer-compat/` to root, and omits all `.py` files while keeping every `.safetensors` shard byte-identical.
- **Smaller tiers:** See [vllm/qwen4-35b-a3b-nvfp4-32gib](../qwen4-35b-a3b-nvfp4-32gib/) (projected 32 GiB fit, `28.4 GiB` peak), [vllm/qwen4-35b-a3b-nvfp4-48gib](../qwen4-35b-a3b-nvfp4-48gib/) (48 GiB fit, `36.4 GiB` peak), and [vllm/qwen4-35b-a3b-fp8-48gib](../qwen4-35b-a3b-fp8-48gib/) (FP8 weights on 48 GiB).

## Run it

```bash
keystone engine add ~/vllm-0.35.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--enable-prompt-tokens-details \
  --approve-option=--disable-flashinfer-autotune
keystone deploy model --file deployment.yaml
keystone start deployment qwen4-35b-a3b-nvfp4-80gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-nvfp4-80gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.4.0

All benchmarks use `temperature: 0`. Context rows report 3-request medians (128 output tokens); concurrency rows report 5-round medians (512 output tokens).

| | |
|---|---|
| Decode median, 0.5k / 2k / 8k / 16k / 32k / 64k / 110k prompt (3 runs/point) | **128 / 127 / 126 / 126 / 126 / 125 / 124** tokens/s |
| Prompt processing median, 0.5k / 2k / 8k / 16k / 32k / 64k / 110k (3 runs/point) | 4,572 / 13,236 / 10,099 / 9,577 / 11,150 / 11,049 / 11,053 tokens/s |
| Time to first token median, 0.5k / 2k / 8k / 16k / 32k / 64k / 110k (3 runs/point) | 0.112 / 0.154 / 0.792 / 1.69 / 2.91 / 5.85 / 10.0 s |
| Concurrency aggregate median (1 / 2 / 4 / **8** streams, 5 rounds, 512 tok) | **124 / 223 / 412 / 693** tokens/s |
| Per-stream decode median, pooled across 5 rounds (1 / 2 / 4 / **8** streams) | 128 / 118 / 108 / **90.4** tokens/s |
| TTFT p50, pooled across 5 rounds (1 / 2 / 4 / 8 streams) | 0.133 / 0.247 / 0.252 / 0.262 s |
| Peak sampled used GPU memory (`bench/results.json`) | **58.6 GiB** (`59,420 MiB` observed via `nvidia-smi` outside `bench/`) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-16 through Keystone 0.4.0 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA A100-SXM4-80GB (**6/6 PASS**).

| Manifest | Thinking on | Thinking off (`enable_thinking`) | Tool call | JSON schema | Prefix cache (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (12 reasoning tok, `391`) | pass (`0` reasoning tok, `399`) | pass (`qwen3_coder`) | pass | pass (**91.16%** cached, `2176/2387`, `0.355 → 0.115 s`, **3.09×** speedup) | pass at 109,299 tokens (TTFT 14.38 s) | [JSON](bench/contract/deployment.json) |
