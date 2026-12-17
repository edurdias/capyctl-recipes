# MiMo-V2.6-Flash IQ2_XS_M-v2.1 on llama.cpp 1.1.1-dev, 64 GiB `-cmoe` tier

Measured through Keystone 0.4.0 on a single NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e) as a projected 64 GiB discrete GPU fit (**50.2 GiB** peak sampled GPU VRAM; `request: 58GiB`). Uses native `engine: llamacpp` with `llama.cpp 1.1.1-dev` (`0da2b846c`) MoE LRU caching (`--cpu-moe --moe-cache-mib 44000 --moe-cache-cpu-share 0 --no-host --load-mode mmap` + `LLAMA_MOE_CACHE_DIRECT_IO=1`) to serve the `91.91 GiB` **TrevorJS `IQ2_XS_M-v2.1`** GGUF directly from NVMe without pinning experts in host RAM (default F16 KV cache, `2` concurrent streams × `32k` context).

| | |
|---|---|
| Target hardware | Projected 64 GiB discrete GPU fit + fast NVMe storage (host RAM overhead stays under ~4 GiB with `--no-host` + Direct I/O) |
| Measured on | 1x NVIDIA A100-SXM4-80GB (SM80 Ampere, 80 GiB HBM2e), 98 GiB host RAM, x86_64 |
| System | Ubuntu 22.04.5 LTS, NVIDIA driver 595.91.07, CUDA 13.5 toolkit (`g++-12` / GNU 12.3.0) |
| Engine | Native `engine: llamacpp`, `llama.cpp 1.1.1-dev` (build `13326`, commit `0da2b846c5ab3a009f8ee022e065c95a3c4f4ac4`) |
| Model | [`TrevorJS/MiMo-V2.6-Flash-RL-GGUF`](https://huggingface.co/TrevorJS/MiMo-V2.6-Flash-RL-GGUF) at `dce9d8c8e576159b1e21c849b494fd1e4e550da2` (`IQ2_XS_M-v2.1`, 10 pinned shards, `91.91 GiB`) |
| Context & KV cache | `32,768` tokens/slot × `2` slots, default F16 KV cache (`kv_cache: 2GiB`), `--flash-attn on` (omit `q8_0` KV on `mimo2`; only 9 of 48 layers use global attention) |
| MoE LRU cache | `--load-mode mmap --no-host --cpu-moe --moe-cache-mib 44000 --moe-cache-cpu-share 0`, `LLAMA_MOE_CACHE_DIRECT_IO: "1"` |
| Keystone | `0.4.0` (native `--cpu-moe` / `--moe-cache-mib` / `--no-host` support), `keystone start standalone` |
| Measured | 2026-12-15 |

## Sizing and memory notes

- **Projected 64 GiB fit:** Measured on an 80 GiB A100 with `memory: {request: 58GiB, kv_cache: 2GiB, startup: 58GiB}` and `--moe-cache-mib 44000`. Sampled GPU memory peaked at **50.2 GiB** (`51,242 MiB` observed via `nvidia-smi` outside `bench/`), with only `~2.4 GiB` host RAM used during serving.
- **Default F16 KV cache:** `mimo2` has uneven K/V head dimensions (`d_k=192, d_v=128`) and only 9 global-attention layers (39 are SWA-128), so `kv_cache_dtype` is left at default F16 (`kv_cache: 2GiB` easily covers `2 × 32k` slots).
- **Throughput trade-off vs full-VRAM:** With a `44,000 MiB` GPU LRU expert cache over the `91.91 GiB` checkpoint, single-stream decode runs at **11.5–15.9 tok/s** and prompt prefill up to **204 tok/s** (vs. `27.5–30.5 tok/s` when all layers stay resident on a 128 GiB GB10 in [llamacpp/mimo-v2.6-flash-iq2xsm-gb10](../mimo-v2.6-flash-iq2xsm-gb10/)).
- **Smaller tier:** See [llamacpp/mimo-v2.6-flash-iq2xsm-48gib](../mimo-v2.6-flash-iq2xsm-48gib/) (`--moe-cache-mib 32000`, `38.4 GiB` peak VRAM).

## Run it

```bash
keystone engine add /path/to/llama.cpp-0da2b84/build/bin/llama-server \
  --name llamacpp \
  --approve-env LLAMA_MOE_CACHE_DIRECT_IO
keystone deploy model --file deployment.yaml
keystone start deployment mimo-v2.6-flash-64gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"mimo-v2.6-flash-64gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.4.0

All benchmarks use `temperature: 0`. Context rows report 3-request medians (128 output tokens); concurrency rows report 5-round medians (512 output tokens).

| | |
|---|---|
| Decode median, 0.5k / 1k / 2k / 4k / 8k / 16k / 24k prompt (3 runs/point) | **12.0 / 11.5 / 14.1 / 15.9 / 14.6 / 14.4 / 14.3** tokens/s |
| Prompt processing median, 0.5k / 1k / 2k / 4k / 8k / 16k / 24k (3 runs/point) | 65.0 / 102 / 182 / 200 / 204 / 201 / 201 tokens/s |
| Time to first token median, 0.5k / 1k / 2k / 4k / 8k / 16k / 24k (3 runs/point) | 7.76 / 9.83 / 11.0 / 20.0 / 40.0 / 79.6 / 121 s |
| Concurrency aggregate median (1 / 2 streams, 5 rounds, 512 tok) | **8.48 / 8.40** tokens/s |
| Per-stream decode median, pooled across 5 rounds (1 / 2 streams) | 9.48 / 4.63 tokens/s |
| TTFT p50, pooled across 5 rounds (1 / 2 streams) | 5.84 / 9.28 s |
| Peak sampled used GPU memory (`bench/results.json`) | **50.2 GiB** (`51,242 MiB` observed via `nvidia-smi` outside `bench/`) |

Full `shardiolabs-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

## Serving contract

Checked 2026-12-15 through Keystone 0.4.0 with [verify_chat_contract.py](../../tools/chat-contract/) on the NVIDIA A100-SXM4-80GB (**6/6 PASS**).

| Manifest | Thinking on | Thinking off (`enable_thinking`) | Tool call | JSON schema | Prefix cache (cold → cached) | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass (content `391`, no tag leak) | pass (`0` reasoning tok; content `399`, no tag leak) | pass | pass | pass (**99.25%** cached tokens; 23.50 → 2.05 s, **11.44×** speedup) | pass at 23,828 tokens (TTFT 138.4 s) | [JSON](bench/contract/deployment.json) |
