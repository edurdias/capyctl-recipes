# MiMo-V2.6-Flash IQ2_XS_M-v2.1 on llama.cpp 1.1.1-dev, 48 GiB `-cmoe` tier

Measured through Keystone 0.4.0 on a single NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e) as a projected 48 GiB discrete GPU fit (**38.4 GiB** peak sampled GPU VRAM; `request: 43GiB`). Uses native `engine: llamacpp` with `llama.cpp 1.1.1-dev` (`0da2b846c`) MoE LRU caching (`--cpu-moe --moe-cache-mib 32000 --moe-cache-cpu-share 0 --no-host --load-mode mmap` + `LLAMA_MOE_CACHE_DIRECT_IO=1`) to serve the `91.91 GiB` **TrevorJS `IQ2_XS_M-v2.1`** GGUF directly from NVMe without pinning experts in host RAM (default F16 KV cache, `2` concurrent streams × `32k` context).

| | |
|---|---|
| Target hardware | Projected 48 GiB discrete GPU fit + fast NVMe storage (host RAM overhead stays under ~4 GiB with `--no-host` + Direct I/O) |
| Measured on | 1x NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e), 98 GiB host RAM, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.5 toolkit (`g++-12` / GNU 12.3.0) |
| Engine | Native `engine: llamacpp`, `llama.cpp 1.1.1-dev` (build `13326`, commit `0da2b846c5ab3a009f8ee022e065c95a3c4f4ac4`) |
| Model | [`TrevorJS/MiMo-V2.6-Flash-RL-GGUF`](https://huggingface.co/TrevorJS/MiMo-V2.6-Flash-RL-GGUF) at `dce9d8c8e576159b1e21c849b494fd1e4e550da2` (`IQ2_XS_M-v2.1`, 10 pinned shards, `91.91 GiB`) |
| Context & KV cache | `32,768` tokens/slot × `2` slots, default F16 KV cache (`kv_cache: 2GiB`), `--flash-attn on` (omit `q8_0` KV on `mimo2`; only 9 of 48 layers use global attention) |
| MoE LRU cache | `--load-mode mmap --no-host --cpu-moe --moe-cache-mib 32000 --moe-cache-cpu-share 0`, `LLAMA_MOE_CACHE_DIRECT_IO: "1"` |
| Keystone | `0.4.0` (native `--cpu-moe` / `--moe-cache-mib` / `--no-host` support), `keystone start standalone` |
| Measured | 2026-12-15 |

## Sizing and memory notes

- **Projected 48 GiB fit:** Measured on an 80 GiB A100 with `memory: {request: 43GiB, kv_cache: 2GiB, startup: 43GiB}` and `--moe-cache-mib 32000`. Sampled GPU memory peaked at **38.4 GiB** (`39,362 MiB` observed via `nvidia-smi` outside `bench/`), leaving comfortable headroom on a 48 GiB discrete card.
- **Default F16 KV cache:** `mimo2` has uneven K/V head dimensions (`d_k=192, d_v=128`) and only 9 global-attention layers (39 are SWA-128), so `kv_cache_dtype` is left at default F16 (`kv_cache: 2GiB` covers `2 × 32k` slots).
- **Throughput trade-off:** With a `32,000 MiB` GPU LRU expert cache over the `91.91 GiB` checkpoint, single-stream decode runs at **5.98–8.12 tok/s** and prompt prefill up to **162 tok/s**. Step up to [llamacpp/mimo-v2.6-flash-iq2xsm-64gib](../mimo-v2.6-flash-iq2xsm-64gib/) (`--moe-cache-mib 44000`, `11.5–15.9 tok/s`) on 64 GiB+ cards, or [llamacpp/mimo-v2.6-flash-iq2xsm-gb10](../mimo-v2.6-flash-iq2xsm-gb10/) (`27.5–30.5 tok/s`) when all layers fit in memory.

## Run it

```bash
keystone engine add /path/to/llama.cpp-0da2b84/build/bin/llama-server \
  --name llamacpp \
  --approve-env LLAMA_MOE_CACHE_DIRECT_IO
keystone deploy model --file deployment.yaml
keystone start deployment mimo-v2.6-flash-48gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"mimo-v2.6-flash-48gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.4.0

All benchmarks use `temperature: 0`. Context rows report 3-request medians (128 output tokens); concurrency rows report 5-round medians (512 output tokens).

| | |
|---|---|
| Decode median, 0.5k / 1k / 2k / 4k / 8k / 16k / 24k prompt (3 runs/point) | **6.82 / 5.98 / 7.30 / 8.12 / 7.95 / 7.37 / 7.91** tokens/s |
| Prompt processing median, 0.5k / 1k / 2k / 4k / 8k / 16k / 24k (3 runs/point) | 48.7 / 81.2 / 136 / 160 / 162 / 160 / 162 tokens/s |
| Time to first token median, 0.5k / 1k / 2k / 4k / 8k / 16k / 24k (3 runs/point) | 10.4 / 12.2 / 15.0 / 25.3 / 49.8 / 99.9 / 149 s |
| Concurrency aggregate median (1 / 2 streams, 5 rounds, 512 tok) | **5.52 / 5.33** tokens/s |
| Per-stream decode median, pooled across 5 rounds (1 / 2 streams) | 6.03 / 2.84 tokens/s |
| TTFT p50, pooled across 5 rounds (1 / 2 streams) | 7.99 / 11.4 s |
| Peak sampled used GPU memory (`bench/results.json`) | **38.4 GiB** (`39,362 MiB` observed via `nvidia-smi` outside `bench/`) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-15 through Keystone 0.4.0 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA A100-SXM4-80GB (**6/6 PASS**).

| Manifest | Thinking on | Thinking off (`enable_thinking`) | Tool call | JSON schema | Prefix cache (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (content `391`, no tag leak) | pass (`0` reasoning tok; content `399`, no tag leak) | pass | pass | pass (**99.25%** cached tokens; 28.16 → 3.30 s, **8.54×** speedup) | pass at 23,828 tokens (TTFT 167.6 s) | [JSON](bench/contract/deployment.json) |
