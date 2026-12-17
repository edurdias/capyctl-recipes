# Gemma 4 31B full ladder on GB10 (24 GiB to 128 GiB, Keystone 0.2.3)

Four qualified, self-contained recipes for [`google/gemma-4-31B-it`](https://huggingface.co/google/gemma-4-31B-it) (31B dense, hybrid 50 sliding-window + 10 full-attention layers) measured on one NVIDIA GB10 through published **Keystone 0.2.3**, spanning **24 GiB**, **32 GiB**, **48 GiB**, and **96–128 GiB** GPU memory tiers across **llama.cpp 1.1.0** and **vLLM 0.34.0**. All throughput numbers are measured on GB10; discrete 24, 32, 48, and 96 GiB card fits are **projected** from the GB10 engine memory observations (recorded via `nvidia-smi` outside `bench/`).

Every tier passed the full six-point [chat serving contract](../../tools/chat-contract/) (thinking ON + OFF cleanly separated with zero tag leakage, tool calling, strict JSON schema, prefix caching, and long-context needle retrieval), **30/30 (100%) Tools-30**, and **97.6%–98.4% GSM8K-250** with **zero truncations and zero HTTP errors**.

| Target tier *(discrete projected)* | Recipe | Engine | Checkpoint (40-char pin) | KV cache | Context / Streams | Observed Engine GPU VRAM *(GB10)* | GB10 C1 decode (0.5k) | GB10 Peak aggregate | GB10 32k TTFT | GSM8K-250 | Tools-30 | Contract |
|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **24 GiB** | [`llamacpp/gemma-4-31b-qat-24gib`](../../llamacpp/gemma-4-31b-qat-24gib/) | llama.cpp 1.1.0 | `google/gemma-4-31B-it-qat-q4_0-gguf@59dde245` | `q8_0` (2×32k) | 32k / C2 | **21.19 GiB** | **11.8 tok/s** | 22.8 tok/s (C2) | 46.2 s *(30k)* | 244/250 (97.6%) | **30/30** | 6/6 (26.6k ret) |
| **32 GiB** | [`vllm/gemma-4-31b-nvfp4-32gib`](../../vllm/gemma-4-31b-nvfp4-32gib/) | vLLM 0.34.0 | `RedHatAI/gemma-4-31B-it-NVFP4@254f1346` | `fp8` (8 GiB, 117k tok) | 64k / C8 | **29.85 GiB** | 10.7 tok/s | 84.0 tok/s (C8) | **19.3 s** | **246/250 (98.4%)** | **30/30** | 6/6 (53.2k ret) |
| **48 GiB** | [`vllm/gemma-4-31b-fp8-48gib`](../../vllm/gemma-4-31b-fp8-48gib/) | vLLM 0.34.0 | `RedHatAI/gemma-4-31B-it-FP8-dynamic@260f2143` | `fp8` (12 GiB, 225k tok) | 131k / C8 | **43.62 GiB** | 6.63 tok/s | 52.4 tok/s (C8) | 25.5 s | **246/250 (98.4%)** | **30/30** | 6/6 (91.2k ret) |
| **96–128 GiB** | [`vllm/gemma-4-31b-fp8-96gib`](../../vllm/gemma-4-31b-fp8-96gib/) | vLLM 0.34.0 | `RedHatAI/gemma-4-31B-it-FP8-dynamic@260f2143` | **BF16** (48 GiB, 451k tok) | 131k / C16 | **79.66 GiB** | 6.52 tok/s | **93.3 tok/s (C16)** | 34.7 s | **246/250 (98.4%)** | **30/30** | 6/6 (91.2k ret) |

## Which tier to pick

- **24 GiB target (`llamacpp/gemma-4-31b-qat-24gib`, projected discrete fit)**: The only tier that fits 24 GiB VRAM (`21.19 GiB` post-run `nvidia-smi` allocation on GB10; `resources.gpu: 22400MiB` clears Keystone 0.2.3's default 8% standalone reserve of `22.08 GiB`) and the **fastest single-stream decode** on GB10 (**11.8 tok/s** at 0.5k) thanks to compact 16.44 GiB QAT Q4_0 weights. Observed warm start is 18.3 s (outside `bench/`); runs two concurrent 32k slots.
- **32 GiB target (`vllm/gemma-4-31b-nvfp4-32gib`, projected discrete fit)**: Best overall speed-to-memory sweet spot on GB10 (**29.85 GiB** observed `VLLM::EngineCore` allocation). Delivers **3.6× faster 32k prefill** (`19.3 s` vs. `70.0 s`) and **3.8× higher peak aggregate throughput** (`84.0` vs. `22.3 tok/s`) on GB10 than the earlier vLLM 0.30 W4A16 32 GiB recipe, with double the context (`65,536` tokens) and **246/250 (98.4%)** GSM8K. Note: on a discrete 32 GiB card, Keystone 0.2.3's default derived charge (`33.08 GiB`) exceeds the 8% standalone limit (`29.44 GiB`); see the recipe README for the standalone reserve or `kv_cache` override.
- **48 GiB target (`vllm/gemma-4-31b-fp8-48gib`, projected discrete fit)**: Full **131,072-token** context with FP8-dynamic weights (**43.62 GiB** observed `VLLM::EngineCore` allocation on GB10, `225,363` FP8 KV tokens, C8). Trades 4-bit memory-bandwidth speed (`10.7 → 6.63 tok/s` C1 on GB10's 273 GB/s unified bus) for 8-bit weight fidelity and 131k context. Note: on a discrete 48 GiB card, Keystone 0.2.3's default derived charge (`47.33 GiB`) exceeds the 8% standalone limit (`44.16 GiB`); see the recipe README for the standalone reserve or `kv_cache` override.
- **96–128 GiB target (`vllm/gemma-4-31b-fp8-96gib`, projected 96 GiB discrete fit; verified on 128 GB GB10)**: Replaces FP8 KV with **48 GiB of unquantized BF16 KV cache** (`450,817` KV tokens, `3.44×` concurrency at 131k) and doubles concurrency to **C16**, reaching **93.3 tok/s aggregate** on GB10 (**79.66 GiB** observed `VLLM::EngineCore` allocation; derived discrete charge `83.33 GiB` clears a 96 GiB card's `88.32 GiB` default standalone limit). Unquantized BF16 KV removes FP8 KV scale-default artifacts while adding ~36% prefill latency at 32k (`34.7 s` vs. `25.5 s`) and ~67% at 64k (`113 s` vs. `67.8 s`) on GB10's unified memory bus.

## Combined benchmark report

Combined `shardiolabs-bench 0.3.1` comparison across all four tiers: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv).

![Context decode speed across tiers](bench/charts/context-decode_tps.png)

![Aggregate concurrency throughput across tiers](bench/charts/concurrency-aggregate_tps.png)

![Time to first token by prompt length](bench/charts/context-ttft_s.png)
