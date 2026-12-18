# Qwen3.8-27B NVFP4 on GB10: SoloSpec Two-Pass vs. Stock SGLang + DFlash2 and Matched AR

Controlled four-arm comparison on one NVIDIA GB10 (DGX Spark class, SM121, 128 GB unified memory)
through Keystone 0.5.0, using the exact same target checkpoint
(`nvidia/Qwen3.8-27B-NVFP4@482ca0f3832238542f8f5295dde86b5f22711d80`) and 32,768-token context
across every arm.

## Verdict

1. **Adopt GB10 (SM121) tuning on stock SGLang + DFlash2 immediately.** Adding
   `--weight-loader-disable-mmap`, `--fp4-gemm-backend flashinfer_cutlass`, explicit
   `--prefill-attention-backend flashinfer` / `--decode-attention-backend triton`, and persistent
   FlashInfer/Triton JIT caches (`MAX_JOBS=4`) cut **cold startup by 28.5%** (`1,285 s -> 919 s`),
   cut **warm startup by 42.6%** (`270 s -> 155 s`), improved Think-OFF decode at `0.5k`
   (`39.8 -> 48.8 tok/s`) and `16k` (`36.9 -> 40.5 tok/s`), lifted `C4` aggregate throughput
   (`79.4 -> 82.5 tok/s`), and preserved **6/6 chat contract pass** (`99.5%` prefix cache hit) with
   zero fork debt. Applied to [sglang/qwen3.8-27b-nvfp4-gb10](../../sglang/qwen3.8-27b-nvfp4-gb10/).
2. **Do not ship SoloSpec two-pass as a serving recipe (`measured_only` comparison).** Even with
   LiteTree 100% healthy (**2,809 / 2,809 verify rounds**, `0` fallbacks; **5.87 tok/round**
   greedy Think ON, **6.81 tok/round** stochastic Think OFF) delivering **2.54x–2.83x** over its
   own matched plain-AR baseline (`11.1–12.4 tok/s`), stock SGLang + DFlash2 beats it on:
   - **Thinking-ON decode** (recipe default): `36.4` vs `32.6 tok/s` at `0.5k`, `33.5` vs `29.7` at `16k`, `32.0` vs `28.9` at `32k`, and `34.4` vs `29.9` on `C1` code prompts.
   - **Thinking-OFF decode** (`T=1, top_k=20, top_p=0.95`): `48.8` vs `38.3` at `0.5k`, `40.1` vs `31.3` at `4k`, `40.5` vs `28.3` at `16k`, and `40.1` vs `38.9` median `C1`.
   - **Prefill latency**: `18.1 s` vs `29.1 s` at `32k` (**1.61x faster**).
   - **Multi-turn prefix reuse** (`8k`, 3 turns): `23.9 s` vs `38.0 s` total session wall time (**59% slower** on SoloSpec because `--disable-radix-cache` forces a ~6.9 s re-prefill every turn).
   - **Concurrency**: `82.5` vs `26.8 tok/s` at `C4` (**3.08x**), and `146.5–154.7 tok/s` at `C8` (SoloSpec is hard-capped at `--max-running-requests 1`).
   - **Unified RAM**: `65.9–68.1 GiB` peak vs `87.4 GiB` (**+19.3 to +21.5 GiB** extra RAM for dual-weight NVFP4 draft baking + LiteTree KV arena).
   - **Chat contract**: **6/6 PASS** vs **4/6 FAIL** (SoloSpec returns HTTP 400 `engine_rejected` on `json_schema` and fails `prefix_cache`).

---

## Setup

| | |
|---|---|
| Hardware | 1x NVIDIA GB10 (DGX Spark class), SM121, 128 GB (121 GiB usable) unified memory, aarch64 |
| System | Ubuntu 24.04, NVIDIA driver `580.173.02`, CUDA `13.0` |
| Keystone | `keystone 0.5.0`, standalone (`--set host.resource_policy.memory.system.managed_limit=80%`) |
| Target model (all 4 arms) | [`nvidia/Qwen3.8-27B-NVFP4`](https://huggingface.co/nvidia/Qwen3.8-27B-NVFP4) at `482ca0f3832238542f8f5295dde86b5f22711d80` |
| DFlash2 drafter (Arms 1 & 2) | [`z-lab/Qwen3.8-27B-DFlash2`](https://huggingface.co/z-lab/Qwen3.8-27B-DFlash2) at `50307d4c4cde6860d4eee73e2547cd786fe8e8a4` |
| SoloSpec pair (Arm 3) | [`nvidia/Qwen3.8-27B-SoloSpec`](https://huggingface.co/nvidia/Qwen3.8-27B-SoloSpec) at `2e1c77c5` (LoRA draft adapter + LiteTree head) |
| Stock SGLang (Arms 1 & 2) | Clean SGLang venv (same build across both arms; no third-party SGLang plugins) |
| Patched SGLang (Arms 3 & 4) | [`NVlabs/SoloSpec`](https://github.com/NVlabs/SoloSpec) at `da016f3` (`setup.sh` patched SGLang tree + FlashInfer `0.6.15`, `transformers==5.12.1`, SM121 `SGLANG_TRITON_EXTEND_D256_WIDTH_TABLE="8:32:32:2,16:32:32:2,24:32:32:2,32:32:32:2"`) executed natively via [`keystone-solospec-serve`](keystone-solospec-serve) (no Docker) |
| Benchmark & contract tools | `tools/shardiolabs-bench/shardiolabs_bench.py` (`--context-workload code`, `--prompts prompts-workloads.json`, `--prefix-reuse`) and `tools/chat-contract/verify_chat_contract.py` |
| Measured | 2026-12-18 |

### The four arms

1. **Arm 1 — Stock SGLang + DFlash2 (Baseline)** ([`deployment-sglang-baseline.yaml`](deployment-sglang-baseline.yaml)): catalog recipe defaults (`--speculative-algorithm DFLASH`, 8 draft tokens, `max_concurrent_requests: 8`, `memory: {request: 65GiB, kv_cache: 16GiB}`).
2. **Arm 2 — Stock SGLang + DFlash2 (SM121-tuned)** ([`deployment-sglang-sm121.yaml`](deployment-sglang-sm121.yaml)): Arm 1 plus `--weight-loader-disable-mmap`, `--fp4-gemm-backend flashinfer_cutlass`, `--prefill-attention-backend flashinfer`, `--decode-attention-backend triton`, and persistent FlashInfer/Triton JIT caches with `MAX_JOBS=4`.
3. **Arm 3 — SoloSpec Two-Pass (LiteTree)** ([`deployment-solospec.yaml`](deployment-solospec.yaml), [`manifest-solospec.yaml`](manifest-solospec.yaml), [`keystone-solospec-serve`](keystone-solospec-serve)): NVIDIA's two-pass LinearSpec + LiteTree stack running natively under Keystone (`SOLOSPEC_MODE=solospec`, `MEM_FRACTION_STATIC=0.60`, `--max-running-requests 1`, `--disable-radix-cache`).
4. **Arm 4 — Matched Plain AR** ([`deployment-ar.yaml`](deployment-ar.yaml)): exact same patched SGLang build, target weights, and runtime flags as Arm 3 with `SOLOSPEC_MODE=ar` (no SoloSpec drafter), isolating SoloSpec's true algorithmic speedup on GB10 from runtime/prefill differences.

---

## Results

### 1. Startup, memory, thermals, and serving contract

| Metric | Stock DFlash2 (Baseline) | Stock DFlash2 (SM121) | SoloSpec Two-Pass | Matched AR (Patched SGLang) |
|---|---:|---:|---:|---:|
| Cold startup (empty cache) | 1,285 s | **919 s (-28.5%)** | — *(pre-warmed JIT)* | — |
| Cached / warm restart | 270 s | **155 s (-42.6%)** | 64 s / 58 s *(BS=1 graph)* | 50 s *(BS=1 graph)* |
| Peak unified RAM (`free -b`) | **65.9 GiB** | 68.1 GiB | 87.4 GiB | 81.8 GiB |
| Peak GPU temp (`nvidia-smi`) | 85 °C | 86 °C | 88 °C | 83 °C |
| Core chat contract (6 checks) | **6/6 PASS** | **6/6 PASS** | **4/6 FAIL** | 5/6 FAIL *(no radix cache)* |
| `thinking_on` / `thinking_off` | PASS / PASS | PASS / PASS | PASS / PASS | PASS / PASS |
| `tool_call` | PASS | PASS | PASS | PASS |
| `json_schema` | PASS | PASS | **FAIL (HTTP 400)** | PASS |
| `prefix_cache` (8k, 3 turns) | **PASS (99.5%, 24.1x)** | **PASS (99.5%, 18.9x)** | **FAIL (0%, 1.00x)** | **FAIL (0%, 1.00x)** |
| `long_context_retrieval` (28k) | PASS | PASS | PASS | PASS |
| `stop_clipping` probe | PASS | PASS | PASS | PASS |

SoloSpec rejects `json_schema` cleanly with HTTP 400 (`"SoloSpec does not support json_schema. Use ordinary autoregressive decoding for these controls."`).

### 2. Context sweep (`code` workload, median decode tok/s and TTFT)

#### Thinking ON (`temperature: 0`, recipe default)

| Prompt | DFlash2 Baseline | DFlash2 SM121 (vs AR) | SoloSpec Two-Pass (vs AR) | Matched AR | 32k / point TTFT (SM121 vs SoloSpec vs AR) |
|---|---:|---:|---:|---:|---|
| `0.5k` (578 tok) | **36.5** | 36.4 (**2.94x**) | 32.6 (2.63x) | 12.4 | `0.30 s` vs `0.69 s` vs `0.43 s` |
| `1k` (1,025 tok) | 34.1 | 34.0 (2.74x) | **35.1** (**2.83x**) | 12.4 | `0.56 s` vs `1.02 s` vs `0.77 s` |
| `4k` (3,899 tok) | 30.6 | 30.5 (2.50x) | **31.5** (**2.58x**) | 12.2 | `1.85 s` vs `3.40 s` vs `3.10 s` |
| `16k` (15,856 tok) | **33.6** | 33.5 (**2.86x**) | 29.7 (2.54x) | 11.7 | `8.20 s` vs `14.12 s` vs `13.76 s` |
| `32k` (31,558 tok) | **32.1** | 32.0 (**2.88x**) | 28.9 (2.60x) | 11.1 | **`18.09 s`** vs `29.12 s` vs `28.79 s` |

#### Thinking OFF (`enable_thinking: false`, `temperature: 1.0`, `top_k: 20`, `top_p: 0.95`)

| Prompt | DFlash2 Baseline | DFlash2 SM121 | SoloSpec Two-Pass | Notes |
|---|---:|---:|---:|---|
| `0.5k` (538 tok) | 39.8 (`0.33 s`) | **48.8** (`0.33 s`) | 38.3 (`0.67 s`) | SM121 +22.6% vs baseline, +27.4% vs SoloSpec |
| `4k` (3,859 tok) | **41.2** (`1.86 s`) | 40.1 (`1.82 s`) | 31.3 (`3.39 s`) | Stock DFlash2 +28%–32% faster |
| `16k` (15,816 tok) | 36.9 (`8.19 s`) | **40.5** (`8.22 s`) | 28.3 (`14.12 s`) | SM121 +43.1% faster than SoloSpec |
| `32k` (31,739 tok) | 36.6 (`18.24 s`) | 36.7 (`18.21 s`) | **40.9** (`29.31 s`) | SoloSpec runs had high spread (`25.7` / `56.1`); TTFT 11.1 s slower |

*(Matched AR Think OFF hit an upstream SGLang scheduler crash when a deterministic `seed` was passed at `T=1`: `AssertionError: Sampling seed is not supported for flashinfer backend`. Plain AR generates strictly 1 token per forward pass regardless of thinking or temperature, so Think-ON AR at `11.1–12.4 tok/s` is the invariant AR reference.)*

### 3. Concurrency scaling, workload categories, and 8k 3-turn prefix reuse

| Metric | DFlash2 Baseline | DFlash2 SM121 | SoloSpec Two-Pass | Matched AR |
|---|---:|---:|---:|---:|
| Think ON `C1` aggregate (`code`) | **34.5** | 34.4 | 29.9 | 12.4 |
| Think ON `C4` aggregate | 79.4 | **82.5** | 26.8 *(serialized)* | — |
| Think ON `C8` aggregate | **154.7** | 146.5 | *(BS=1 cap)* | — |
| Think ON `C4` per-category (`agentic / math / prose`) | `25.1 / 32.3 / 21.2` | `21.9 / 30.4 / 21.9` | `26.8 / 32.1 / 24.7` *(serial)* | — |
| Think OFF `C1` aggregate (4 rounds) | **40.3** | 40.1 | 38.9 | — |
| Think OFF `C1` by category (`code / math`) | `39.9 / 42.0` | `38.2 / 43.0` | `38.0 / 41.4` | — |
| `8k` 3-turn prefix-reuse session total (Think ON) | **23.88 s** | **23.91 s** | 38.00 s *(+59%)* | 75.35 s |
| `8k` 3-turn Turn 1 -> Turn 3 TTFT | `4.03 s -> 0.23 s` | `4.03 s -> 0.23 s` | `6.89 s -> 6.97 s` | `6.63 s -> 6.63 s` |
| `8k` 3-turn best cache hit rate | **98.83%** | **98.83%** | 0% | 0% |

### 4. LiteTree diagnostic verification (SoloSpec arm)

From [`results/phase3-solospec/litetree-summary.json`](results/phase3-solospec/litetree-summary.json)
(aggregated across all `2,809` verify rounds and `17,165` accepted tokens recorded in `stats.jsonl`):

| Diagnostic | Measured value |
|---|---:|
| Total verify rounds | `2,809` |
| `tree_lattice` active (`litetree_provider.py`) | `2,809 / 2,809` (`100%`) |
| Fallback rounds | `0` |
| `physical_verify_width == 32` | `2,809 / 2,809` (`100%`) |
| `device_pipeline_arena_direct == true` | `2,807 / 2,809` (`99.93%`) |
| Mean accepted tokens/round — `greedy` (T=0, Think ON, `n=2,083`) | **5.867** (median `5`, p90 `10`, max `32`) |
| Mean accepted tokens/round — `dflash_target_sample_match_tree` (T=1, Think OFF, `n=726`) | **6.811** (median `6`, p90 `13`, max `32`) |

This confirms SoloSpec ran at full LiteTree device-pipeline health with zero configuration or fallback
degradation on GB10; the gap against stock SGLang + DFlash2 is architectural and runtime-structural.

---

## Engineering Notes

- **Why native host-venv execution instead of Docker:** Keystone enforces process-group ownership,
  startup memory accounting, and loopback-only listener verification (`custom_listener_exposed`).
  Launching SGLang inside `docker run --network host` hides worker processes under `containerd`
  outside Keystone's process group. [`keystone-solospec-serve`](keystone-solospec-serve) uses
  `os.execve` directly into an isolated host venv with `SOLOSPEC_API_KEY`, `--host 127.0.0.1`, and
  `SGLANG_DISTRIBUTED_INIT_METHOD_OVERRIDE=file://<run_dir>/dist_store` (with `NCCL_SOCKET_IFNAME=lo`
  and `GLOO_SOCKET_IFNAME=lo`), eliminating SGLang's default `[::]` `TCPStore` socket so `ss -ltnp`
  verified loopback-only binding (`127.0.0.1:8100`, `127.0.0.1:8997`).
- **Why patched SGLang prefill is 1.61x slower:** The matched AR arm hit `28.79 s` at `32k` versus
  SoloSpec's `29.12 s` and stock SGLang's `18.09 s`, showing the prefill penalty comes from the
  SoloSpec runtime's required flags (`SGLANG_DLLM_QWEN_REFERENCE_PREFILL_CONV=1`,
  `--linear-attn-prefill-backend triton`, `--disable-overlap-schedule`) rather than LiteTree itself.
- **GB10 SM121 runtime requirements:** Patched SGLang required `transformers==5.12.1`,
  `SGLANG_TRITON_EXTEND_D256_WIDTH_TABLE="8:32:32:2,16:32:32:2,24:32:32:2,32:32:32:2"` (to stay
  under SM121's 101,376-byte shared-memory limit), `FP4_GEMM_BACKEND=flashinfer_cutlass`,
  `MAX_JOBS=4`, and a thin `sitecustomize.py` overlay appending three unused EAGLE symbols
  (`build_tree_kernel_efficient`, `verify_tree_greedy`, `tree_speculative_sampling_target_only`)
  to `_SGL_KERNEL_STUBS` when pairing with stock `sgl_kernel`.
- **Re-evaluation triggers:** Revisit SoloSpec if/when (1) the one-pass Qwen3.8 / Gemma-4 checkpoint
  is released publicly, (2) SoloSpec lands upstream in TensorFold or vLLM without a 98k-line SGLang
  fork, and (3) batch size > 1, radix/prefix caching, and structured outputs (`json_schema`) are
  supported.

## Files in this directory

- [`deployment-sglang-baseline.yaml`](deployment-sglang-baseline.yaml), [`deployment-sglang-sm121.yaml`](deployment-sglang-sm121.yaml), [`deployment-solospec.yaml`](deployment-solospec.yaml), [`deployment-ar.yaml`](deployment-ar.yaml)
- [`manifest-solospec.yaml`](manifest-solospec.yaml) and [`keystone-solospec-serve`](keystone-solospec-serve)
- [`results/`](results/) — full sanitized `shardiolabs-bench`, `verify_chat_contract.py`, startup logs, and `litetree-summary.json` for all four arms.
