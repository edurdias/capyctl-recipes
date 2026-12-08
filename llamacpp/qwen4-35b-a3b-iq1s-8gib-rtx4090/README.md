# Qwen4-35B-A3B UD-IQ1_S on llama.cpp, sized for 8 GiB (fast 1×32k, RTX 4090 Laptop VRAM-capped)

Measured through published CapyCTL 0.2.3 on a 16 GB RTX 4090 Laptop GPU with **8,430 MiB** pinned in a separate CUDA process (`cudaMalloc(8192 MiB)` + CUDA context), leaving **7,451 MiB (7.28 GiB)** of free physical VRAM before launch. Decode speed reflects this laptop's CPU RAM and GPU memory bandwidth rather than a specific physical 8 GB card's; the memory cap enforces the 8 GiB fit with ~1.2 GiB headroom for display/OS overhead on an 8 GB GPU.

For **8 concurrent streams** under the same 8 GiB cap, see the companion [8×16k C8 recipe](../qwen4-35b-a3b-iq1s-8gib-8x16k-rtx4090/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (8,430 MiB pinned externally → 7.28 GiB free VRAM before launch), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) at `400b9113d44de8dfb8541a690aebbeaf8f597d3b`, `UD-IQ1_S`: two shards (19.81 GiB total), the second (10.73 GiB) holding only the PLE table |
| CapyCTL | `0.2.3` (official `capyctl-0.2.3-linux-x86_64.tar.gz`), `capyctl start standalone`. Requires 0.2.3 or later (0.2.1 refuses split PLE manifests, [capyctl#337](https://github.com/edurdias/capyctl/issues/337)) |
| Measured | 2026-12-08 (capped timing & `capyctl-bench`), 2026-12-07–08 (`UD-IQ1_S` Q8 KV accuracy) |

Fitting `UD-IQ1_S` with a full **32,768-token window** inside **6.81 GiB** of VRAM while maximizing single-stream speed combines three settings:

1. `--override-tensor per_layer_token_embd.weight=CPU` keeps the 10.73 GiB PLE shard in host RAM.
2. `kv_cache_dtype: q8_0` halves KV cache VRAM (`q4_0` KV is unsupported by llama.cpp's Qwen4 FlashAttention kernels).
3. `--n-cpu-moe 16` places only 16 MoE expert layers on the CPU (10 fewer than the 8-slot C8 recipe), keeping the remaining MoE layers, attention weights, router, compute buffers, and the 32k Q8 KV cache on the GPU. Host RAM reservation is `20GiB` (PLE shard + CPU MoE layers).

## Run it

```bash
hf download unsloth/Qwen4-35B-A3B-GGUF \
  UD-IQ1_S/Qwen4-35B-A3B-UD-IQ1_S-00001-of-00002.gguf \
  UD-IQ1_S/Qwen4-35B-A3B-UD-IQ1_S-00002-of-00002.gguf \
  --revision 400b9113d44de8dfb8541a690aebbeaf8f597d3b \
  --local-dir ~/models/Qwen4-35B-A3B-UD-IQ1_S
capyctl engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
```

```text
Registered llamacpp (llamacpp 1.1.1-dev)

  Executable     /home/me/llama.cpp/build/bin/llama-server
  Deep park      disabled
```

```bash
capyctl deploy model --file deployment.yaml
capyctl start deployment qwen4-35b-a3b-8gib --wait
```

```text
Waiting for the checkpoint digest of qwen4-35b-a3b-8gib to be measured (at most 900s)
Started qwen4-35b-a3b-8gib: ready

  Ready       1/1
  Operation   initialize succeeded
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/capyctl/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H "Authorization: Bearer $KEY" \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-8gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}'
```

Returned `content: "391"` with separated `reasoning_content` (`41.8 tok/s`). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned through the CapyCTL endpoint with `finish_reason: tool_calls` (`43.6 tok/s`).

## Measured through CapyCTL 0.2.3 (under 7.28 GiB free-VRAM cap)

| | |
|---|---|
| Ready time, cold | 29.2 s (includes measuring the checkpoint digest across both shards) |
| Ready time, warm | 3.7 s |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | 42.5 / 41.3 / 40.5 / 42.6 / 42.9 tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 977 / 1,375 / 1,588 / 1,679 / 1,697 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.520 / 1.47 / 5.02 / 9.53 / 17.8 s |
| One stream, 512 tokens (3 rounds) | 37.0 tokens/s aggregate (38.0 tokens/s per stream; TTFT p50 0.333 s, p95 0.516 s) |
| One stream, 256 tokens (2-round burst screen) | 41.9 tokens/s aggregate (44.0 tokens/s per stream; TTFT p50 0.327 s) |
| Peak GPU memory (`llama-server`) | **6.81 GiB** (`6,924 MiB` at ready, 524 MiB still free under the 7.28 GiB ceiling), against the 7 GiB GPU and 20 GiB RAM reserved |
| Concurrency | 1 request at a time (`max_concurrent_requests: 1`, 32,768-token context) |

Full `capyctl-bench 0.3.1` output (3 runs per context point, 128 output tokens; 3 rounds at 1 stream, 512 output tokens, `temperature: 0`, thinking on): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length under the 8 GiB cap](bench/charts/context-decode_tps.png)

![Time to first token by prompt length under the 8 GiB cap](bench/charts/context-ttft_s.png)

## Concurrent alternative under 8 GiB

If you need multiple concurrent users on an 8 GB card, use [llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k-rtx4090](../qwen4-35b-a3b-iq1s-8gib-8x16k-rtx4090/) (`8×16k`, `--n-cpu-moe 26`, **29.2–31.2 tok/s C1 → 47.5 tok/s C8**, **7.02 GiB** peak VRAM).

## Accuracy

This recipe serves the exact same `UD-IQ1_S` GGUF checkpoint (`400b9113`) and `kv_cache_dtype: q8_0` setting evaluated in the [12 GiB recipe](../qwen4-35b-a3b-iq1s-12gib-rtx4090/#accuracy), differing only in CPU vs. GPU placement of MoE layers (`--n-cpu-moe 16`). On the full suite through CapyCTL 0.2.3 (`temperature: 0`, 2,048-token cap):

- **Q8_0 KV (`UD-IQ1_S`, C8):** GSM8K **243/250 (97.2%)**, tool-call checks **29/30** ([12 GiB accuracy JSON](../qwen4-35b-a3b-iq1s-12gib-rtx4090/bench/accuracy-q8_0.json)).
- **F16 KV (`UD-IQ1_S`, C1):** GSM8K **244/250 (97.6%)**, tool-call checks **29/30** ([12 GiB F16 JSON](../qwen4-35b-a3b-iq1s-12gib-rtx4090/bench/accuracy.json)).
