# MiMo-V2.6-Flash MXFP4 on stock vLLM 0.35.0 (4× A100 80GB, TP=4, zero remote code)

Measured through Keystone 0.4.0 on 4× NVIDIA A100-SXM4-80GB (SM80 Ampere, `TP=4, PP=1`; **54.4 GiB** peak sampled GPU VRAM per GPU; `request: 60GiB`). Runs **stock upstream `vLLM 0.35.0`** with no engine patches and **`trust_remote_code: false`**, serving [`shardiolabs/MiMo-V2.6-Flash-RL-MXFP4`](https://huggingface.co/shardiolabs/MiMo-V2.6-Flash-RL-MXFP4) (rebuilt from pinned [`XiaomiMiMo/MiMo-V2.6-Flash-RL`](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL) via [convert/patch_mimo_compat.py](convert/patch_mimo_compat.py) with byte-identical weights) using Marlin MXFP4 MoE (`--moe-backend marlin`), native MTP speculative decoding (`k=1`), `mimo` reasoning/tool parsers, `131,072` context, and 8 concurrent streams (**6/6 contract PASS**, **238 → 169 tok/s** decode, **890 tok/s** C8 aggregate).

| | |
|---|---|
| Hardware | 4× NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e per GPU; `54.4 GiB` / `55,740 MiB` peak per GPU), x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.0 runtime |
| Engine | Stock `vLLM 0.35.0` in a `uv` venv (`torch 2.14.0+cu130`, `transformers 5.25.1`), no patches, `trust_remote_code: false` |
| Model | [`shardiolabs/MiMo-V2.6-Flash-RL-MXFP4`](https://huggingface.co/shardiolabs/MiMo-V2.6-Flash-RL-MXFP4) at `6fdb1338d22106223bcd10e6cd1b5b3dcf0790a1` (74 pinned files, 65 byte-identical `.safetensors` shards / `161.06 GiB` from `XiaomiMiMo/MiMo-V2.6-Flash-RL@9ab15d2b55a7c40b0886b26ca22ef3b52f1d9f92`, rebuilt by [convert/patch_mimo_compat.py](convert/patch_mimo_compat.py)) |
| Speculative decoding | Native bundled MTP head (`model_mtp.safetensors`), `--speculative-config '{"method":"mtp","num_speculative_tokens":1}'` |
| Topology & KV cache | `TP=4, PP=1`, `131,072` context, `8` concurrent streams, BF16 (`auto`) KV cache (`kv_cache: 12GiB`), text-only `language_model_only: true` |
| Parsers | `reasoning_parser: mimo`, `tool_call_parser: mimo` |
| Keystone | `0.4.0`, `keystone start standalone` |
| Measured | 2026-12-16 |

## Compatibility and sizing notes

- **Zero remote code on stock vLLM 0.35.0:** Upstream `XiaomiMiMo/MiMo-V2.6-Flash-RL` sets `"model_type": "mimo_v2"` with `auto_map.AutoConfig -> configuration_mimo_v2.MiMoV2Config`, requiring `trust_remote_code: true` even though stock vLLM already executes its native `MiMoV2OmniForCausalLM` and `MiMoV2MTPModel` implementations. [convert/patch_mimo_compat.py](convert/patch_mimo_compat.py) changes `model_type` to `mimo_v2_flash`, removes `auto_map`, omits all `.py` files, and copies all 65 text + MTP `.safetensors` shards byte-for-byte.
- **2× GB10 / 2× 96 GiB portability:** At `TP=2`, the same zero-remote-code checkpoint (`shardiolabs/MiMo-V2.6-Flash-RL-MXFP4@6fdb1338d22106223bcd10e6cd1b5b3dcf0790a1`) can be used as a drop-in replacement in [vllm/mimo-v2.6-flash-mxfp4-2xgb10](../mimo-v2.6-flash-mxfp4-2xgb10/) without `trust_remote_code: true`.

## Run it

```bash
keystone engine add ~/vllm-0.35.0-venv --name vllm \
  --approve-option=--enable-prefix-caching \
  --approve-option=--enable-prompt-tokens-details \
  --approve-option=--moe-backend \
  --approve-option=--speculative-config
keystone deploy model --file deployment.yaml
keystone start deployment mimo-v2.6-flash-mxfp4-4xa100 --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"mimo-v2.6-flash-mxfp4-4xa100","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.4.0

All benchmarks use `temperature: 0`. Context rows report 3-request medians (128 output tokens); concurrency rows report 5-round medians (512 output tokens).

| | |
|---|---|
| Decode median, 0.5k / 1k / 2k / 4k / 8k / 16k / 32k / 48k prompt (3 runs/point) | **232 / 238 / 233 / 227 / 207 / 199 / 183 / 169** tokens/s |
| Prompt processing median, 0.5k / 2k / 4k / 8k / 16k / 32k / 48k (3 runs/point) | 5,783 / 9,802 / 10,120 / 9,990 / 9,397 / 8,272 / 7,347 tokens/s |
| Time to first token median, 0.5k / 2k / 8k / 16k / 32k / 48k (3 runs/point) | 0.089 / 0.208 / 0.804 / 1.70 / 3.90 / 6.57 s |
| Concurrency aggregate median (1 / 2 / 4 / **8** streams, 5 rounds, 512 tok) | **228 / 374 / 605 / 890** tokens/s |
| Per-stream decode median, pooled across 5 rounds (1 / 2 / 4 / **8** streams) | 238 / 200 / 161 / **121** tokens/s |
| TTFT p50, pooled across 5 rounds (1 / 2 / 4 / 8 streams) | 0.090 / 0.135 / 0.177 / 0.189 s |
| Peak sampled used GPU memory per GPU (`bench/results.json`) | **54.4 GiB** (`55,740 MiB` on each of the 4 TP workers observed via `nvidia-smi` outside `bench/`) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-16 through Keystone 0.4.0 with [verify_chat_contract.py](../../tools/chat-contract/) on 4× NVIDIA A100-SXM4-80GB (**6/6 PASS**).

| Manifest | Thinking on | Thinking off (`enable_thinking`) | Tool call | JSON schema | Prefix cache (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (11 reasoning tok, `391`) | pass (`0` reasoning tok, `399`) | pass (`mimo`) | pass | pass (**97.26%** cached, `2304/2369`, `0.251 → 0.088 s`, **2.87×** speedup) | pass at 59,603 tokens (TTFT 8.70 s) | [JSON](bench/contract/deployment.json) |
