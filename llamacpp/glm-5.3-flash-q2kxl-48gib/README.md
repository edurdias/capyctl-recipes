# GLM-5.3-Flash UD-Q2_K_XL on llama.cpp 1.1.1-dev, 48 GiB `-cmoe` tier

Measured through Keystone 0.4.0 on a single NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e) as a projected 48 GiB discrete GPU fit (**36.5 GiB** peak sampled GPU VRAM; `request: 43GiB`). Uses native `engine: llamacpp` with `llama.cpp 1.1.1-dev` (`0da2b846c`) MoE LRU caching (`--cpu-moe --moe-cache-mib 28000 --moe-cache-cpu-share 0 --no-host --load-mode mmap` + `LLAMA_MOE_CACHE_DIRECT_IO=1`) to serve the `101.25 GiB` **Unsloth `UD-Q2_K_XL`** GGUF directly from NVMe without pinning experts in host RAM (`Q8_0` KV cache, `2` concurrent streams × `32k` context).

| | |
|---|---|
| Target hardware | Projected 48 GiB discrete GPU fit + fast NVMe storage (host RAM overhead stays under ~4 GiB with `--no-host` + Direct I/O) |
| Measured on | 1x NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e), 98 GiB host RAM, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.5 toolkit (`g++-12` / GNU 12.3.0) |
| Engine | Native `engine: llamacpp`, `llama.cpp 1.1.1-dev` (build `13326`, commit `0da2b846c5ab3a009f8ee022e065c95a3c4f4ac4`) |
| Model | [`unsloth/GLM-5.3-Flash-GGUF`](https://huggingface.co/unsloth/GLM-5.3-Flash-GGUF) at `a38483c8cd5df544f53d70fb281afe97369d5ab6` (`UD-Q2_K_XL`, 4 pinned shards, `101.25 GiB`) |
| Context & KV cache | `32,768` tokens/slot × `2` slots, `Q8_0` KV cache (`kv_cache: 2GiB`), `--flash-attn on` |
| MoE LRU cache | `--load-mode mmap --no-host --cpu-moe --moe-cache-mib 28000 --moe-cache-cpu-share 0`, `LLAMA_MOE_CACHE_DIRECT_IO: "1"` |
| Keystone | `0.4.0` (native `--cpu-moe` / `--moe-cache-mib` / `--no-host` support), `keystone start standalone` |
| Measured | 2026-12-15 |

## Sizing and memory notes

- **Projected 48 GiB fit:** Measured on an 80 GiB A100 with `memory: {request: 43GiB, kv_cache: 2GiB, startup: 43GiB}` and `--moe-cache-mib 28000`. Sampled GPU memory peaked at **36.5 GiB** (`37,324 MiB` observed via `nvidia-smi` outside `bench/`), leaving comfortable headroom on a 48 GiB discrete card.
- **Throughput trade-off:** With a `28,000 MiB` GPU LRU expert cache over a `101.25 GiB` checkpoint, single-stream decode runs at **3.89–4.85 tok/s** and prompt prefill at **35.2–83.3 tok/s**. Step up to [llamacpp/glm-5.3-flash-q2kxl-64gib](../glm-5.3-flash-q2kxl-64gib/) (`--moe-cache-mib 42000`, `6.43–7.85 tok/s`) on 64 GiB+ cards, or [llamacpp/glm-5.3-flash-q2kxl-gb10](../glm-5.3-flash-q2kxl-gb10/) (`17.7–18.7 tok/s`) when all layers fit in memory.

## Run it

```bash
keystone engine add /path/to/llama.cpp-0da2b84/build/bin/llama-server \
  --name llamacpp \
  --approve-env LLAMA_MOE_CACHE_DIRECT_IO
keystone deploy model --file deployment.yaml
keystone start deployment glm-5.3-flash-48gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"glm-5.3-flash-48gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.4.0

All benchmarks use `temperature: 0`. Context rows report 3-request medians (128 output tokens); concurrency rows report 3-round medians (512 output tokens).

| | |
|---|---|
| Decode median, 0.5k / 1k / 2k / 4k / 8k / 16k / 24k prompt (3 runs/point) | **3.89 / 4.85 / 4.18 / 4.79 / 4.41 / 4.08 / 4.75** tokens/s |
| Prompt processing median, 0.5k / 1k / 2k / 4k / 8k / 16k / 24k (3 runs/point) | 35.2 / 61.4 / 71.9 / 77.1 / 81.0 / 82.9 / 83.3 tokens/s |
| Time to first token median, 0.5k / 1k / 2k / 4k / 8k / 16k / 24k (3 runs/point) | 14.4 / 16.3 / 28.0 / 52.1 / 98.6 / 194 / 290 s |
| Concurrency aggregate median (1 / 2 streams, 3 rounds, 512 tok) | **3.53 / 3.36** tokens/s |
| Per-stream decode median, pooled across 3 rounds (1 / 2 streams) | 3.75 / 1.78 tokens/s |
| TTFT p50, pooled across 3 rounds (1 / 2 streams) | 8.95 / 18.0 s |
| Peak sampled used GPU memory (`bench/results.json`) | **36.5 GiB** (`37,324 MiB` observed via `nvidia-smi` outside `bench/`) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-15 through Keystone 0.4.0 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA A100-SXM4-80GB (**6/6 PASS**).

| Manifest | Thinking on | Thinking off (`always_on`) | Tool call | JSON schema | Prefix cache (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (content `391`, no tag leak) | pass (always-on reasoning; content `399`, no tag leak) | pass | pass | pass (**99.08%** cached tokens; 51.04 → 4.02 s, **12.7×** speedup) | pass at 23,248 tokens (TTFT 334.7 s) | [JSON](bench/contract/deployment.json) |
