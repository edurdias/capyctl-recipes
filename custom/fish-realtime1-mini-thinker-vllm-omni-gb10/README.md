# Fish Audio Realtime1-Mini-Thinker on vLLM-Omni 0.35.0 (1× NVIDIA GB10)

Single-node Keystone `0.3.2` custom-engine recipes for **[`fishaudio/realtime1-mini-thinker`](https://huggingface.co/fishaudio/realtime1-mini-thinker)** (`36.2B` total / `3B` active hybrid Gated DeltaNet + GQA MoE + 32-layer causal streaming audio encoder) running natively on **`vLLM 0.35.0` + `vLLM-Omni`** (`main` @ `8575b0158`, including [PR #12270](https://github.com/vllm-project/vllm-omni/pull/12270)) directly from the official BF16 safetensors checkpoint — zero wrapper scripts and zero offline quantization required.

Two measured variants are included:

- **[`deployment.yaml`](deployment.yaml) + [`deploy-fp8.yaml`](deploy-fp8.yaml) (Recommended — Online Dynamic FP8 + MTP `k=1`, `64k`, `max_num_seqs: 16`):** Quantizes weights to FP8 online at load time (`82.0 GiB` startup / `~89 GiB` resident at `gpu_memory_utilization: 0.65`), achieving **`66.8 → 54.7 tok/s`** C1 (`+48%` over BF16), **`6,433 tok/s` peak prefill** (`4,504 tok/s` at 30k, `0.180 s` TTFT at 0.5k), **`203.3 tok/s` aggregate at C8** (peak `204.2 tok/s`), and **6/6 serving contract PASS**.
- **[`deployment-bf16.yaml`](deployment-bf16.yaml) + [`deploy-bf16.yaml`](deploy-bf16.yaml) (Unquantized BF16 + MTP `k=1` reference):** `102.0 GiB` startup (`112–115 GiB` resident), `45.2 → 39.1 tok/s` C1, `120.6 tok/s` C8 aggregate, `3,975 tok/s` 30k prefill.

> [!NOTE]
> **Why `custom_engine` (`manifest.yaml`) and pure Triton on 1× GB10:**
> 1. `fishaudio/realtime1-mini-thinker` uses the custom `fish_omni` architecture served via `vllm serve --omni --deploy-config ...`, which Keystone's built-in `engine: vllm` does not invoke directly. Using `kind: custom_engine` (`api: chat`) launches `vllm` directly while retaining Keystone download, digest verification, admission, supervision, and authenticated routing.
> 2. Three stage-level overrides are essential on NVIDIA GB10 (`SM121a`, driver `580.173.02`, CUDA `13.0`):
>    - `attention_config: {backend: TRITON_ATTN}` — bypasses `_vllm_fa2_C`'s `cudaErrorUnsupportedPtxVersion` on CUDA 13.0 drivers with PyPI `vllm 0.35.0` wheels.
>    - `moe_backend: triton` — bypasses FlashInfer `fused_moe_120` parallel `nvcc` JIT compilation, which OOMs unified memory when 68 GiB of BF16 weights are resident.
>    - `additional_config: {gdn_prefill_backend: triton}` — bypasses FlashInfer GDN prefill's optional `cutlass` DSL dependency.

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.3.2` (`custom_engine`, `api: chat`) |
| Engine | `vLLM 0.35.0` + `vLLM-Omni 0.1.dev5+g8575b0158` (`torch 2.14.0+cu130`, `transformers 5.22.2`, `flashinfer-python 0.7.3`) |
| Checkpoint | `fishaudio/realtime1-mini-thinker` @ `ef956067ef3ec89fc59d9391719b5472854d8a59` (`67.39 GiB`, 15 safetensors shards, Fish Audio Community License 1.1) |
| Parsers & Speculative | `--reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser qwen3_coder`, built-in 1-layer MTP (`num_speculative_tokens: 1`) |
| Hardware | One `128 GB` NVIDIA GB10 unified-memory host (`121.7 GiB` usable unified memory, driver `580.173.02`, CUDA `13.0`) |
| Measured | `2026-12-15` |

## Prerequisites & Quickstart

1. Install `vllm==0.35.0` (CUDA 13.0) and `vllm-omni` (`main` @ `8575b0158` or newer, including PR #12270) with audio dependencies (`av`, `soundfile`, `soxr`, `librosa`, `ninja`) in a virtual environment.
2. Update the absolute paths to `deploy-fp8.yaml` and `FLASHINFER_WORKSPACE_BASE` in [`manifest.yaml`](manifest.yaml), then register with Keystone:

```bash
keystone engine add --custom /path/to/vllm-omni-venv/bin/vllm \
  --name vllm-omni-thinker-fp8 \
  --manifest custom/fish-realtime1-mini-thinker-vllm-omni-gb10/manifest.yaml --yes
```

3. Deploy (with Keystone `managed_limit >= 104GiB` for BF16 or `>= 84GiB` for FP8):

```bash
keystone deploy model --file custom/fish-realtime1-mini-thinker-vllm-omni-gb10/deployment.yaml --activate --wait
```

## Benchmark Results (1× NVIDIA GB10, Keystone `0.3.2`)

Full interactive report and PNG charts: [bench/report.html](bench/report.html) · [bench/summary.md](bench/summary.md) · [bench/data.csv](bench/data.csv).

### Context Sweep Medians (`0.5k–30k`, tok/s & TTFT)

| Variant | Startup | 0.5k | 1k | 4k | 8k | 16k | 24k | 30k | 30k prefill |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Online FP8 + MTP `k=1`** | `82.0 GiB` (`191 s`) | **66.8** (`0.180 s`) | **63.5** (`0.242 s`) | **61.6** (`0.629 s`) | **60.7** (`1.24 s`) | **58.3** (`2.83 s`) | **55.2** (`4.89 s`) | **54.7** (`6.71 s`) | **`4,504 tok/s`** |
| BF16 + MTP `k=1` | `102.0 GiB` (`215 s`) | 45.2 (`0.291 s`) | 46.0 (`0.379 s`) | 44.1 (`0.815 s`) | 43.0 (`1.46 s`) | 40.5 (`3.31 s`) | 39.0 (`5.54 s`) | 39.1 (`7.59 s`) | `3,975 tok/s` |

### Concurrency Scaling (`C1–C8`, aggregate tok/s / TTFT p50 / p95)

| Variant | C1 agg | C2 agg | C4 agg | C8 agg (per-stream) | C8 TTFT p50 / p95 | Peak mem |
|---|---:|---:|---:|---:|---:|---:|
| **Online FP8 + MTP `k=1`** | **64.2** | **104.9** | **149.7** | **203.3** (26.2) | **`0.295 / 0.301 s`** | `89.8 GiB` |
| BF16 + MTP `k=1` | 44.5 | 68.0 | 92.6 | 120.6 (15.6) | `0.454 / 0.460 s` | `114.6 GiB` |

### Serving Contract & Direct Audio Verification

- **Online FP8 + MTP `k=1`** ([`deployment.json`](bench/contract/deployment.json)): **6/6 PASS** — `thinking_on` (`391`, `0.469 s`), `thinking_off` (`399`, `0.157 s`), `tool_call` (`get_weather`), `json_schema`, `prefix_cache` (`3.11×` TTFT speedup: `0.449 s → 0.144 s`, needle PASS), `long_context_retrieval` (`ORBIT-9481-COBALT` at `27,838` tokens, **`6.03 s` TTFT** = `4,617 tok/s`).
  - Direct audio chat (`agent_16k.wav`, `7.99 s`): **`0.208 s` TTFT**, `1.607 s` total, exact comprehension ([`audio-agent-fp8.json`](bench/audio-agent-fp8.json)).
- **BF16 + MTP `k=1`** ([`bf16.json`](bench/contract/bf16.json)): 5/6 strict PASS + active prefix caching (`2.45×` TTFT speedup: `0.626 s → 0.256 s`, needle PASS; `vllm-omni` omits `prompt_tokens_details.cached_tokens` in usage JSON, so `verify_chat_contract.py` marks `prefix_cache` pass only when TTFT speedup ≥ `3.0×`). Direct audio verified on both `agent_16k.wav` (`0.335 s` TTFT) and `sample_speech.wav` (`0.328 s` TTFT) ([`audio-agent-bf16.json`](bench/audio-agent-bf16.json), [`audio-sample-bf16.json`](bench/audio-sample-bf16.json)).

See [`comparisons/fish-realtime1-mini-thinker-gb10`](../../comparisons/fish-realtime1-mini-thinker-gb10/) for full head-to-head charts against `llama.cpp` (`Q4_K_M`, `Q8_0`, plain vs MTP) and `SGLang-Omni` screening results.
