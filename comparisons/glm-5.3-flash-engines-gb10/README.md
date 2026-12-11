# GLM-5.3-Flash on GB10: Engine, Checkpoint & Drafter Matrix (2× GB10 & 1× GB10)

Structured evaluation of **GLM-5.3-Flash** (320B total / 18B active hybrid linear-attention + sparse-MLA MoE, MIT) across **two GB10 unified-memory hosts** (`2×121.7 GiB` over 200GbE dual-rail RoCE) and **one GB10 host** (`121.7 GiB`), measured through **CapyCTL `0.2.3`** on 2026-12-10–11.

## Winners & Shipped Recipes

| Hardware tier | Shipped recipe | Engine & drafter | Checkpoint | C1 / C4 / C8 decode (10.6k shared prompt, slowest stream) | Short-prompt agg (C1 / C4 / C8) | Peak memory | Quality |
|---|---|---|---|---|---|---|---|
| **2× GB10** (`TP=2, PP=1`, 200GbE RoCE) | [vllm/glm-5.3-flash-nvfp4-2xgb10](../../vllm/glm-5.3-flash-nvfp4-2xgb10/) | `vLLM 0.34.0` + native `glm5_next_mtp` (`k=3`) | `RedHatAI/GLM-5.3-Flash-NVFP4` (`184.26 GiB`) | **29.9 / 13.9 / 8.8** tok/s (`66.2` agg @ C8) | **28.9 / 55.8 / 75.7** tok/s | `104.1 GiB`/host (`399k` shared KV = `6.09×` 64k) | **GSM8K 244/250 (97.6%)**, **Tools 30/30** |
| **1× GB10** (`128 GiB` unified) | [llamacpp/glm-5.3-flash-q2kxl-gb10](../../llamacpp/glm-5.3-flash-q2kxl-gb10/) | `llama.cpp v1.1.0` (`1715275`, no drafter) | `unsloth/GLM-5.3-Flash-GGUF` `UD-Q2_K_XL` (`101.26 GiB`) | **18.3 / 8.1 / —** tok/s (`15.1` agg @ C4) | **17.4 / 33.3 / —** tok/s | `101.5 GiB` (`4×32k` `Q8_0` KV) | **GSM8K 243/250 (97.2%)**, **Tools 30/30**, **HumanEval 145/164** (`145/147` non-trunc) |

Overlay `capyctl-bench 0.3.1` report comparing the two shipped deployments: [bench/report/report.html](bench/report/report.html) · [bench/report/summary.md](bench/report/summary.md).

## Full Candidate Matrix & Prune Reasons

Every candidate in the `(hardware × checkpoint × engine × drafter)` cross product was pruned at the cheapest stage (existence/support → memory fit → startup/decode → contract → full qualification):

| # | Hardware | Engine | Checkpoint | Drafter | Stage | Outcome & Exact Evidence |
|---|---|---|---|---|---|---|
| 1 | 2× GB10 | any | `zai-org/GLM-5.3-Flash` (`305.8 GiB` BF16/FP8) | any | Fit | **Pruned (fit):** `305.8 GiB` exceeds combined usable memory of two GB10 hosts (`~243.4 GiB`). |
| 2 | 2× GB10 | `vLLM 0.34.0` | `nvidia/GLM-5.3-Flash-FP4-Local` (`165.3 GiB`) | any | Support | **Pruned (upstream support):** model card explicitly notes upstream vLLM does not yet support its new lossless scale-factor compression format. |
| 3 | 2× GB10 | `SGLang 0.0.0.dev1+g37bc771d2` | `RedHatAI/GLM-5.3-Flash-NVFP4` (`184.26 GiB`) | none | Startup | **Pruned (startup, direct screen):** `ValueError: Unable to find matching target for model.layers.0.self_attn.f_a_proj in the compressed-tensors config.` |
| 4 | 2× GB10 | `vLLM 0.34.0` | `RedHatAI/GLM-5.3-Flash-NVFP4` (`184.26 GiB`) | `incoai/GLM-5.3-Flash-DFlash2` (`k=7`, `2.18 GiB`) | Startup | **Pruned (startup, direct screen + CapyCTL):** `Glm5NextForConditionalGeneration` forces `kv_cache_dtype=fp8_ds_mla` for `FLASHINFER_MLA_SPARSE_SM120`, which the non-MLA sliding-window `DFlash2DraftModel` inherits (`ValueError: No valid attention backend found ... kv_cache_dtype=fp8_ds_mla not supported`). Separately, CapyCTL `0.2.3` dropped multi-node `TP=2` host sessions (`host session authorization failed`) whenever an external drafter was configured. |
| 5 | 2× GB10 | `vLLM 0.34.0` | `RedHatAI/GLM-5.3-Flash-NVFP4` (`184.26 GiB`) | none | Measured baseline | **Superseded by #6:** `101.7 / 99.7 GiB` resident, `804,076` KV tokens (`12.27×` 64k), contract + 46.5k retrieval PASS ([bench/contract/vllm-plain-deployment.json](bench/contract/vllm-plain-deployment.json)). 10.6k ladder: **C1 17.7 · C2 14.2 · C4 10.5 · C8 7.1 tok/s** (`54.4` agg @ C8; [bench/vllm-plain-ladder-10k.jsonl](bench/vllm-plain-ladder-10k.jsonl)). |
| 6 | **2× GB10** | **`vLLM 0.34.0`** | **`RedHatAI/GLM-5.3-Flash-NVFP4`** | **Native `glm5_next_mtp` (`k=3`)** | **Qualified & shipped** | **2× GB10 winner:** **+69%** C1 (`17.7 → 29.9`), **+27%** C2 (`14.2 → 18.0`), **+32%** C4 (`10.5 → 13.9`), **+24% min / +38% med** C8 (`7.1 → 8.8 min / 9.8 med`, `66.2` agg, `+22%`). `104.1 GiB`/host, `398,998` KV tokens (`6.09×` 64k). GSM8K **244/250 (97.6%)**, Tools **30/30**, 24k prefix cache **97.08%**, 46.5k retrieval PASS. |
| 7 | 1× GB10 | `llama.cpp v1.1.0` (`1715275`) | `unsloth/GLM-5.3-Flash-GGUF` `UD-Q2_K_XL` (`101.26 GiB`) | `Anbeeld/GLM-5.3-Flash-DFlash2-GGUF` `Q8_0` (`1.17 GiB`, `k=7`) | First decode | **Pruned (runtime + CapyCTL):** CapyCTL `0.2.3` rejects `model.draft` for `llama.cpp` (`invalid_config`: requires local `--model-draft` in `approved_paths`). Direct `llama-server` loads the drafter cleanly (`103 s`, `106,173 MiB`, `draft-dflash2`, `block_size=8, n_extract=5`) then aborts on first decode: `llama-graph.cpp:4664: GGML_ASSERT(src != nullptr && "layer input tensor is null") failed` in `llm_graph_context::build_layer_inp_dev()`. |
| 8 | **1× GB10** | **`llama.cpp v1.1.0` (`1715275`)** | **`unsloth/GLM-5.3-Flash-GGUF` `UD-Q2_K_XL` (`101.26 GiB`)** | **none** | **Qualified & shipped** | **1× GB10 winner:** Fits a single 128 GiB GB10 (`101.5 GiB` peak, `12 GiB` free), ready `150 s`, `4×32k` `Q8_0` KV. Context sweep `1k / 8k / 24k`: **18.7 / 18.4 / 17.7 tok/s**; short-prompt C1/C2/C4 agg **17.4 / 25.8 / 33.3 tok/s**; 10.6k C1 **18.3 tok/s** (`0.52 s` cached TTFT, `99.8%` cached). GSM8K **243/250 (97.2%)**, Tools **30/30**, HumanEval **145/164** (`145/147` non-truncated at `max_tokens: 8192`), prefix cache **99.08%**, 23.2k retrieval PASS. |

## Head-to-Head: 10.6k Shared-Prompt Ladder

All three surviving deployments measured on the same `10,644`-token shared prompt (`300` output tokens, slowest stream / aggregate tok/s):

| Path | Hardware | Cold prefill (tok/s) | C1 slowest (agg) | C2 slowest (agg) | C4 slowest (agg) | C8 slowest (agg) | Source |
|---|---|---:|---:|---:|---:|---:|---|
| `vLLM 0.34.0` plain NVFP4 | 2× GB10 | 1,687 | 17.7 (16.6) | 14.2 (26.9) | 10.5 (40.3) | 7.1 (54.4) | [vllm-plain-ladder-10k.jsonl](bench/vllm-plain-ladder-10k.jsonl) |
| **`vLLM 0.34.0` NVFP4 + `glm5_next_mtp` (`k=3`)** | **2× GB10** | **1,446** | **29.9 (27.4)** | **18.0 (33.8)** | **13.9 (48.9)** | **8.8 (66.2)** | [vllm-mtp3-ladder-10k.jsonl](bench/vllm-mtp3-ladder-10k.jsonl) |
| **`llama.cpp v1.1.0` `UD-Q2_K_XL`** | **1× GB10** | **453** | **18.3 (17.8)** | **8.3 (13.3)** | **8.1 (15.1)** | — | [llamacpp-q2kxl-ladder-10k.jsonl](bench/llamacpp-q2kxl-ladder-10k.jsonl) |

## Architectural Findings

1. **Hybrid attention/Mamba KV block alignment (`vLLM 0.34.0`):** vLLM aligns attention block size to `4,352` tokens (plain) and `4,608` tokens (with MTP `k=3`) to match the Mamba state page size. Short prompts (`< 4,608` tokens) therefore do not trigger prefix caching (`0%` at `2.3k`), while agentic/system-prompt workloads above `4,608` tokens cache cleanly (**97.08%** at `23.7k`, **91.2%** at `30.3k`). By contrast, `llama.cpp` caches token-granularity prefixes per slot (**99.08%** at `2.3k`, **99.8%** at `10.6k` single-stream) but does not share KV cache across slots (`C2`/`C4` cold-prefill new slots).
2. **Native MTP (`k=3`) beats plain NVFP4 at every concurrency level:** Even at `C8` on `10.6k` and `30.3k` shared prompts, `glm5_next_mtp` delivers `+22%` aggregate throughput (`54.4 → 66.2 tok/s`), and during real C8 math reasoning (`GSM8K-250`) achieves mean acceptance lengths of `3.49–3.68` tokens/step (`83–89.5%` acceptance, `~95–103 tok/s` aggregate).
3. **Always-on thinking contract:** `GLM-5.3-Flash`'s chat template unconditionally emits `<think>`. Both `vLLM` (`reasoning_parser: glm47`) and `llama.cpp` (`--reasoning-format auto`) separate `reasoning_content` cleanly with zero `<think>` leakage; `reasoning_effort: "low"` shortens reasoning cleanly on vLLM.
4. **Prefill & concurrency scaling (2× GB10 vs 1× GB10):** Two GB10s with NVFP4 + MTP run `3.7–4.2×` faster prefill (`1,796–1,833` vs `436–491 tok/s`), `1.5–1.9×` faster single-stream decode (`27.7–33.6` vs `17.7–18.7 tok/s`), `2.3×` higher peak aggregate throughput (`75.7` at C8 vs `33.3` at C4), and `2×` longer context (`64k` vs `32k`). One GB10 with `UD-Q2_K_XL` makes the full 320B model runnable on a single 128 GiB machine with **30/30** tool calling.
