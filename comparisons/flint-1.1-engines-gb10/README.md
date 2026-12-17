# Flint 1.1: engine, checkpoint and drafter matrix on a GB10 (24 GiB to whole machine)

Which engine, checkpoint, drafter and KV-cache layout serves
[Flint 1.1](https://huggingface.co/RecursiveSI/flint-v1.1) (39.8B parameters, about 2.5B
active per token) best on a GB10 from 24 GiB up? The goal per memory tier is the highest
concurrent stream count that holds a usable per-stream decode rate (target floor: 40 tokens/s
per stream for 16 GiB and up) while passing tool calling, JSON schema, reasoning separation,
prefix caching, and accuracy checks.

This page records the whole GB10 matrix: every path pruned before or at startup, the direct
engine screening ladders ([bench/direct-ladders.jsonl](bench/direct-ladders.jsonl)), and the
four recipes verified through Keystone `0.2.3`. For 8, 12 and 16 GiB discrete cards, see the
companion [small-card comparison](../flint-1.1-engines-small-cards/).

## Bottom line

| Memory tier | Winner | Layout | Varied-prompt per-stream (agg) | 30k shared-prompt slowest stream | Peak memory | GSM8K / Tools | Recipe |
|---|---|---|---|---|---|---|---|
| **24 GiB** | **llama.cpp `1.1.0`**, `UD-Q3_K_XL` | 4 × 32k, `q8_0` KV | **48.8** (189) @ C4 | 55.1 @ C1 / 16.1 @ C4 | 20.00 GiB | 237/250 · 27/30 | [llamacpp/flint-1.1-q3kxl-24gib-gb10](../../llamacpp/flint-1.1-q3kxl-24gib-gb10/) |
| **32 GiB** | **vLLM `0.34.0`**, `NVFP4` | 8 streams, 32k ctx, 8 GiB BF16 KV (shared) | **42.4** (334) @ C8 | **40.6** @ C8 | 30.94 GiB | 237/250 · 27/30 | [vllm/flint-1.1-nvfp4-32gib-gb10](../../vllm/flint-1.1-nvfp4-32gib-gb10/) |
| **48 GiB** | **vLLM `0.34.0`**, `NVFP4` | 8 × 64k, 20 GiB BF16 KV | **43.2** (340) @ C8 | **40.2** @ C8 | 42.95 GiB | 237/250 · 28/30 | [vllm/flint-1.1-nvfp4-48gib-gb10](../../vllm/flint-1.1-nvfp4-48gib-gb10/) |
| **Whole GB10** | **vLLM `0.34.0`**, `NVFP4` | 8 × 128k, 40 GiB BF16 KV | **42.8** (337) @ C8 | 35.4 @ C8 | 62.95 GiB | 237/250 · 28/30 | [vllm/flint-1.1-nvfp4-gb10](../../vllm/flint-1.1-nvfp4-gb10/) |

- **vLLM `0.34.0` + NVFP4 is the clear concurrent winner from 32 GiB up:** it holds ≥ 40 tokens/s per stream up to **10 streams** at 6.3k prompts (41.7 tok/s direct) and **8 streams** at 29.8k prompts on the direct screen (40.3 tok/s) and the deployed **32 GiB** and **48 GiB** recipes (40.6 and 40.2 tok/s through Keystone), with shared prefix caching across requests and ~7,300 tok/s cold prefill. The **whole-GB10** 8×128k recipe measured **35.4 tok/s** on the same 8×29.8k test (below 40; cause not investigated) while still holding 42.8 tok/s at 8 streams on varied prompts.
- **24 GiB belongs to llama.cpp `UD-Q3_K_XL`:** in the direct vLLM startup log (not stored in `bench/`), NVFP4 weights + runtime took 22.7 GiB before KV allocation (~1 GiB left under 24 GiB, estimated ~20k total KV tokens — too tight for multi-stream 32k). `UD-Q3_K_XL` (17.27 GiB) fits 4 × 32k `q8_0` KV in 20.00 GiB and ties NVFP4 on GSM8K (237/250).
- **No drafter won for concurrent serving:** `incoai/Flint-DFlash2` (trained on Flint 1.0) failed to start on vLLM, gave no speedup on SGLang BF16, and helped llama.cpp only at 1–2 streams while slowing 4–8 streams.

## Full matrix and pruned paths

Every engine × checkpoint × drafter × KV combination considered on GB10 (`aarch64`, SM 12.1):

| Engine | Checkpoint | Drafter / KV | Status | Outcome / prune reason |
|---|---|---|---|---|
| **vLLM `0.34.0`** | `RecursiveSI/flint-v1.1-nvfp4` (21.3 GiB) | None, BF16 KV | **Winner (32 / 48 / 121 GiB)** | Holds 40 tok/s floor to 10 streams @ 6.3k (41.7 direct) and 8 streams @ 29.8k on direct (40.3) and 32/48 GiB (40.6/40.2); whole-GB10 8×128k measured 35.4 @ 29.8k and 42.8 on varied prompts; 22.7 GiB base (direct startup log, not in `bench/`) leaves too little KV for 24 GiB |
| **vLLM `0.34.0`** | `RecursiveSI/flint-v1.1-nvfp4` | `incoai/Flint-DFlash2` (`dflash` / `dflash2`) | **Pruned (startup)** | `dflash`: `RuntimeError: Model does not support EAGLE3 interface`; `dflash2`: `ValidationError: Unknown speculative method 'dflash2'` |
| **vLLM `0.34.0`** | `RecursiveSI/flint-v1.1-nvfp4` | None, `--kv-cache-dtype fp8` | **Pruned (startup)** | Engine core exited at startup with `AssertionError` (`Engine core initialization failed`) |
| **SGLang `37bc771d`** *(source build, open PR)* | `RecursiveSI/flint-v1.1-nvfp4` | None or `Flint-DFlash2` | **Pruned (startup on SM 12.1)** | No runnable MoE backend on GB10: `triton` rejected by NVFP4 (`Unsupported moe_runner_backend`), `flashinfer_cutlass` rejected by Flint (`requires 'auto', 'triton', 'flashinfer_trtllm_routed'`), and `flashinfer_trtllm_routed` crashes in `TrtllmGenBatchedGemmRunner`: `The trtllm-gen batched GEMM cubin manifest contains no kernels runnable on sm121; this backend currently ships cubins for sm100, sm103 and sm107` (may work on SM 100 GPUs; not testable here) |
| **SGLang `37bc771d`** | `RecursiveSI/flint-v1.1` (BF16, 74 GiB) | None | **Measured, outranked** | Bandwidth-bound on GB10: 33.8 tok/s at C1, 17.2 at C8 (88.3 GiB); never reaches 40 tok/s |
| **SGLang `37bc771d`** | `RecursiveSI/flint-v1.1` (BF16, 74 GiB) | `incoai/Flint-DFlash2` (768 MiB) | **Measured, outranked** | Acceptance 24–42% (accept len 2.70–3.91, read from engine logs, not stored in `bench/`); 34.2 tok/s at C1 vs 33.8 plain, slower from C2 up (24.9 vs 30.7 at C2; 12.7 vs 17.2 at C8; 90.2 GiB) |
| **llama.cpp `v1.1.0`** (`1715275`, CUDA) | `unsloth/flint-v1.1-GGUF` `UD-Q3_K_XL` (17.27 GiB) | None, `q8_0` KV | **Winner (24 GiB)** | Fits 4 × 32k in 20.00 GiB; 48.8 tok/s/stream @ C4 varied prompts, GSM8K 237/250 |
| **llama.cpp `v1.1.0`** | `UD-Q4_K_XL` (23.38 GiB) | None, `q8_0` KV | **Measured, outranked** | 65.9 / 47.4 / 35.2 / 25.2 tok/s at C1/2/4/8 (33.1 GiB at 8×32k; 28.0 GiB at 4×32k); holds 40 tok/s only to C2 |
| **llama.cpp `v1.1.0`** | `UD-Q4_K_XL` | `incoai/Flint-DFlash2-GGUF` | **Measured, outranked** | Acceptance 41–55% (mean len 2.23–2.65, read from engine logs, not stored in `bench/`); +35% at C1 (89.1 vs 65.9) and +18% at C2 (55.8 vs 47.4), but loses at C4 (34.2 vs 35.2) and C8 (21.3 vs 25.2) for +2.6 GiB (35.7 GiB) |
| **llama.cpp `v1.1.0`** | `UD-Q6_K_XL` (33.87 GiB) | None, `q8_0` KV | **Measured, outranked** | 62.1 / 42.2 / 40.4 / 34.2 tok/s at C1/2/3/4 (38.5 GiB at 4×32k); outranked by vLLM NVFP4 at 48 GiB (8 streams @ 43.2 tok/s) |
| **llama.cpp `v1.1.0`** | `Q8_0` (39.44 GiB) | None, `q8_0` KV | **Measured, outranked** | 60.6 / 40.5 / 38.1 / 31.2 tok/s at C1/2/3/4 (44.1 GiB at 4×32k); outranked by vLLM NVFP4 at 48 GiB |
| **TensorFold `1.3.7`** | `RecursiveSI/flint-v1.1-int4` (MLX int4, 23.3 GiB) | None | **Pruned (startup)** | `no registered Zig family serves model_type flint; the 0.6 line may: tensorfold@0.6` (no 0.6 build installed on this host; `1.0.0`, `1.1.5`, `1.2.6` not tested) |
| **Atomic Engine `0.1.66`** | GGUF | None | **Pruned (platform)** | No Linux `aarch64` build |

## Direct-engine screening ladders

All screening runs launched the engine directly on the GB10 (without Keystone) to locate
viable operating points before sizing Keystone deployments. Each ladder sent a shared
6.3k-token prompt (6,329–6,330 tokens) with distinct closing questions and 300 output tokens;
figures below are the **slowest stream's decode rate** (`stream_tps_min` in
[bench/direct-ladders.jsonl](bench/direct-ladders.jsonl)). Memory figures were read from
`nvidia-smi` during the direct runs (not stored in the JSONL).

### 6.3k shared prompt: engines, checkpoints and drafters

| Run (`tag`) | Cold prefill (tok/s) | C1 | C2 | C3 | C4 | C6 | C8 | C10 | C12 | C16 | C32 | Resident memory |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **vLLM NVFP4** (`vllm-nvfp4`, `-fine`) | 6,690–6,863 | **101.6** | **77.8** | — | **69.6** | **53.9** | **45.4** | **41.7** | 38.8 | 32.7 | 23.0 | 37.1 GiB *(33% budget)* |
| llama.cpp `UD-Q4_K_XL` 8×32k (`q4-8x32k`, `q4-4x32k`) | 2,968–3,187 | 65.9 | 47.4 | 38.1 | 35.2 | — | 25.2 | — | — | — | — | 33.1 GiB *(28.0 at 4×32k)* |
| llama.cpp `UD-Q4_K_XL` + DFlash2 (`q4-8x32k-dflash2`) | 2,769 | 89.1 | 55.8 | — | 34.2 | — | 21.3 | — | — | — | — | 35.7 GiB |
| llama.cpp `UD-Q6_K_XL` 4×32k (`q6-4x32k`) | 2,512 | 62.1 | 42.2 | 40.4 | 34.2 | — | — | — | — | — | — | 38.5 GiB |
| llama.cpp `Q8_0` 4×32k (`q8-4x32k`) | 2,664 | 60.6 | 40.5 | 38.1 | 31.2 | — | — | — | — | — | — | 44.1 GiB |
| SGLang BF16 (`sg-bf16`) | 2,581 | 33.8 | 30.7 | — | 22.4 | — | 17.2 | — | — | 12.7 | 10.9 | 88.3 GiB |
| SGLang BF16 + DFlash2 (`sg-bf16-dflash2`) | 3,061 | 34.2 | 24.9 | — | 17.7 | — | 12.7 | — | — | 9.6 | 7.1 | 90.2 GiB |

### 29.8k shared prompt: vLLM NVFP4 floor crossing

At 29,829-token prompts (`vllm-nvfp4-30k`, cold prefill 6,115 tok/s), vLLM NVFP4 crosses the
40 tokens/s per-stream mark right between 8 and 10 streams:

| Streams | Slowest stream (tok/s) | Median stream (tok/s) | Aggregate (tok/s) | TTFT med / max (s) |
|---:|---:|---:|---:|---:|
| 1 | 78.4 | 78.4 | 76.8 | 0.09 / 0.09 |
| 4 | 54.7 | 54.7 | 208.9 | 0.20 / 0.31 |
| **8** | **40.3** | **40.5** | **302.1** | **0.39 / 0.61** |
| 10 | 35.4 | 35.6 | 331.6 | 0.43 / 0.73 |

That sets `max_concurrent_requests: 8` for all three vLLM recipes (32 GiB, 48 GiB, and whole
GB10).

## Verified through Keystone 0.2.3

All four surviving recipes were deployed, benchmarked (`shardiolabs-bench 0.3.1`, varied prompts,
512 output tokens, `temperature: 0`), checked on the 6.3k / 29.8k shared-prompt ladders,
audited with [verify_chat_contract.py](../../tools/chat-contract/), and scored on GSM8K-250
(4,096-token cap) and Tools-30 (invoked with a 2,048-token cap; runner settings are not
stored inside `accuracy-tools.json`):

| Recipe | Engine & quant | Layout | C1 → max per-stream (agg) | 1k / 8k / 24k / 48k / 96k decode | 30k @ max streams (slowest) | Peak memory | GSM8K | Tools | Cache hit (turn 2) | Retrieval |
|---|---|---|---|---|---|---|---|---|---|---|
| [24 GiB](../../llamacpp/flint-1.1-q3kxl-24gib-gb10/) | llama.cpp `UD-Q3_K_XL` | 4 × 32k | 77.3 → 48.8 (189) | 74.3 / 66.7 / 58.0 / — / — | 16.1 @ C4 *(55.1 @ C1)* | 20.00 GiB | 237/250 | 27/30 | 99.3% | pass @ 21.2k |
| [32 GiB](../../vllm/flint-1.1-nvfp4-32gib-gb10/) | vLLM `NVFP4` | 8 streams, 32k ctx (shared KV) | 111 → 42.4 (334) | 109 / 98.8 / 82.3 / — / — | **40.6** @ C8 | 30.94 GiB | 237/250 | 27/30 | 97.9% | pass @ 21.2k |
| [48 GiB](../../vllm/flint-1.1-nvfp4-48gib-gb10/) | vLLM `NVFP4` | 8 × 64k | 111 → 43.2 (340) | 109 / 99.2 / 82.0 / 65.4 / — | **40.2** @ C8 | 42.95 GiB | 237/250 | 28/30 | 97.9% | pass @ 42.4k |
| [Whole GB10](../../vllm/flint-1.1-nvfp4-gb10/) | vLLM `NVFP4` | 8 × 128k | 110 → 42.8 (337) | 108 / 97.3 / 78.5 / 63.7 / 46.4 | 35.4 @ C8 | 62.95 GiB | 237/250 | 28/30 | 97.9% | pass @ 84.8k |

### Serving-contract finding: `reasoning_parser: deepseek_r1` vs `glm47` on vLLM

Flint 1.1 is an always-thinking model: requests that pass
`chat_template_kwargs: {"enable_thinking": false}` or `reasoning_effort: "none"` still emit
a `<think>...</think>` block before the final answer.

On vLLM `0.34.0`, an earlier check with `reasoning_parser: glm47` separated thinking cleanly
on a default request, but when the caller passed `reasoning_effort: "none"` it returned the
raw `<think>…</think>399` string inside `content` with `reasoning_len: 0`
([bench/contract/vllm-glm47-reasoning-parser-thinking-off.json](bench/contract/vllm-glm47-reasoning-parser-thinking-off.json)).
The published vLLM recipes instead use `reasoning_parser: deepseek_r1` (keeping
`tool_call_parser: glm47`), under which both the default request and the recorded
`chat_template_kwargs: {"enable_thinking": false}` check separated reasoning cleanly with no
tag leak in `content` (`deployment.json` in each recipe). Note that the two records tested
different thinking-off switches (`reasoning_effort: "none"` was not re-run under
`deepseek_r1`).

## Hardware and pinned revisions

- **Hardware:** 1× NVIDIA GB10 (DGX Spark class), compute capability 12.1, 121 GiB unified memory, `aarch64`, Ubuntu 24.04.5 LTS, kernel `6.17.0-1031-nvidia`, NVIDIA driver `580.173.02`, CUDA `13.0.3`.
- **Keystone:** `0.2.3` (`keystone-0.2.3-linux-aarch64`), `keystone start standalone`. The whole-GB10 recipe raises `host.resource_policy.memory.system.managed_limit` to `90GiB` (above the 60.8 GiB default reported by Keystone CLI, not stored in `bench/`).
- **Engines:** vLLM `0.34.0`; llama.cpp `v1.1.0` (commit `1715275`, CUDA); SGLang source build at commit `37bc771d` (torch `2.14.1+cu130`); TensorFold `1.3.7`.
- **Pinned checkpoints & drafters:**
  - `RecursiveSI/flint-v1.1-nvfp4` @ `cfe46781e18094d2cd010f043dafb67c280e6ff1`
  - `RecursiveSI/flint-v1.1` @ `db1fdc0fbffecf3b1df4fa2b0d44b75e5237e469`
  - `RecursiveSI/flint-v1.1-int4` @ `9f9dcd02462e03e17d9a6c6ecee4885fde852697`
  - `unsloth/flint-v1.1-GGUF` @ `3a53d35c54c9cc25c24d535df4d262e10ab04b33`
  - `incoai/Flint-DFlash2` @ `39b0a7f7a12a14461b9eac8d90a9fcec24168889`
  - `incoai/Flint-DFlash2-GGUF` @ `74e6ac0c538cfd393d97bd93694e5c4c6b6aa8c3`
- **Measured:** 2026-12-10.
