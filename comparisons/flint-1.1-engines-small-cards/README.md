# Flint 1.1: engine matrix for 8, 12 and 16 GB cards

Which engine serves [Flint 1.1](https://huggingface.co/RecursiveSI/flint-v1.1) (39.8B
parameters, about 2.5B active per token) best on a small NVIDIA card? The answer differs by
memory tier and by concurrency, so this page keeps the whole matrix: every engine and
checkpoint considered, what was measured, what was ruled out and why, and which cells became
recipes.

[Charts and tables](bench/summary.md) · [report](bench/report.html) · [raw results](bench/results/)

## Bottom line

| Cell | Winner | Recipe |
|---|---|---|
| 8 GB, one stream | **Atomic Engine**, `UD-IQ3_XXS`: 89.9 tokens/s on varied prompts against 38.6 for llama.cpp with the smaller `UD-IQ1_M`; a 30k prompt reaches its first token in 7.8 s against 29.3 s | [custom/flint-1.1-atomic](../../custom/flint-1.1-atomic/) |
| 12 GB, one stream | **Atomic Engine**, `UD-IQ3_XXS`: 111 against 104 tokens/s on varied prompts, with the larger checkpoint, and 127 against 78 after a 30k prompt | [custom/flint-1.1-atomic](../../custom/flint-1.1-atomic/) |
| 16 GB, one stream | **Atomic Engine** by a small margin on the same checkpoint (`UD-IQ3_XXS`): 145 against 137 tokens/s on varied prompts. Prompt processing is within about 2% from 8k up; llama.cpp is faster on short prompts (3,793 against 2,068 tokens/s at 0.5k). llama.cpp with the smaller `UD-IQ1_M` is as fast or faster (151 tokens/s at one stream in the 8×16k recipe) and scored lower on GSM8K (234 against 242) | [custom/flint-1.1-atomic](../../custom/flint-1.1-atomic/) |
| 16 GB, concurrent | **llama.cpp**, `UD-IQ1_M` 8×16k: 347 tokens/s aggregate at 4 streams and 495 at 8. The only Atomic Engine figure is a first pass with a larger checkpoint (`UD-IQ3_XXS`, 210 at 4 streams, direct launch), so this is the measured recipe, not a like-for-like engine ranking | [llamacpp/flint-1.1-iq1m-16gib-8x16k](../../llamacpp/flint-1.1-iq1m-16gib-8x16k/) |
| 8 and 12 GB, concurrent | not measured | none |

## Matrix

| Engine | Checkpoint | 8 GB, 1 stream | 12 GB, 1 stream | 16 GB, 1 stream | 16 GB, concurrent |
|---|---|---|---|---|---|
| Atomic Engine `0.1.66` | `UD-IQ3_XXS` (13.58 GiB) | measured, **recipe** | measured, **recipe** | measured, **recipe** | 4 streams, direct launch: 210 tokens/s aggregate |
| Atomic Engine `0.1.66` | `UD-Q3_K_XL` (17.27 GiB) | measured, recipe variant | measured, recipe variant | measured, recipe variant | not measured |
| Atomic Engine `0.1.66` | `UD-Q4_K_XL` (23.38 GiB) | direct launch under CPU load: 67 tokens/s, 20 GiB host RAM | direct launch under CPU load: 80 | direct launch under CPU load: 90 | not measured |
| llama.cpp `8b8662c` | `UD-IQ3_XXS` | not measured: needs most experts on the CPU (45 tokens/s at `--n-cpu-moe 20`, 9.7 GiB, direct launch) | not measured, same reason | measured | does not fit 8×16k |
| llama.cpp `8b8662c` | `UD-IQ1_M` (10.62 GiB) | measured (`--n-cpu-moe 24`) | measured (`--n-cpu-moe 6`) | direct launch: 152 tokens/s, 11.43 GiB | measured, **recipe** |
| llama.cpp `8b8662c` | `UD-Q2_K_XL` (12.68 GiB) | not measured | direct launch: 43 tokens/s (`--n-cpu-moe 13`) | direct launch: 149 tokens/s, 13.45 GiB | 4×16k, direct launch: 363 tokens/s aggregate at 4; 8×16k does not fit |
| SGLang, vLLM | BF16 (74 GiB), NVFP4 (21.3 GiB) | ruled out: no checkpoint fits | ruled out | ruled out | ruled out |
| TensorFold | int4 (23.3 GiB) | ruled out: no checkpoint fits | ruled out | ruled out | ruled out |
| Transformers | none | ruled out: the model card states that Transformers modeling code is not included yet | | | |

"Direct launch" cells ran the engine's own server without Keystone, as a first pass to choose
what to measure properly. Their speed and memory figures were read from those runs as they
happened and have no raw record in [bench/](bench/); they are not comparable digit for digit
with the Keystone rows, and the "under CPU load" cells ran while another job used the CPU.
The direct-launch accuracy runs do have raw records ([bench/accuracy/](bench/accuracy/)).

## One stream, through Keystone 0.2.3

Decode speed in tokens/s by prompt size (`shardiolabs-bench` 0.3.1, 3 runs a point, 128 output
tokens, `temperature: 0`), then one stream on the benchmark's varied prompts (512 output
tokens, median of 3 rounds). All six runs used a 32k context and ran back to back on a quiet
machine. The 8 and 12 GB tiers ran under an external `cudaMalloc` pin that left 7.05 GiB and
11.28 GiB of the 16 GB card free.

| Tier | Engine | Checkpoint | 0.5k | 2k | 8k | 16k | 30k | Varied prompts | Peak GPU memory |
|---|---|---|---|---|---|---|---|---|---|
| 8 GB | Atomic Engine | `UD-IQ3_XXS` | 114 | 117 | 109 | 107 | 95.9 | **89.9** | 6.85 GiB |
| 8 GB | llama.cpp, `--n-cpu-moe 24` | `UD-IQ1_M` | 40.2 | 38.4 | 36.3 | 36.2 | 33.0 | 38.6 | 6.87 GiB |
| 12 GB | Atomic Engine | `UD-IQ3_XXS` | 160 | 164 | 152 | 141 | 127 | **111** | 10.86 GiB |
| 12 GB | llama.cpp, `--n-cpu-moe 6` | `UD-IQ1_M` | 101 | 97.9 | 94.1 | 87.7 | 78.4 | 104 | 10.81 GiB |
| 16 GB | Atomic Engine | `UD-IQ3_XXS` | 176 | 177 | 168 | 154 | 137 | **145** | 14.27 GiB |
| 16 GB | llama.cpp, all layers on the GPU | `UD-IQ3_XXS` | 134 | 128 | 121 | 112 | 97.3 | 137 | 14.31 GiB |

Time to first token in seconds:

| Tier | Engine | 0.5k | 2k | 8k | 16k | 30k |
|---|---|---|---|---|---|---|
| 8 GB | Atomic Engine | 0.61 | 1.05 | 2.32 | 4.04 | 7.81 |
| 8 GB | llama.cpp | 0.64 | 2.17 | 7.71 | 15.3 | 29.3 |
| 12 GB | Atomic Engine | 0.39 | 0.79 | 2.09 | 3.92 | 7.86 |
| 12 GB | llama.cpp | 0.21 | 0.70 | 2.57 | 5.22 | 10.4 |
| 16 GB | Atomic Engine | 0.25 | 0.45 | 1.62 | 3.31 | 6.99 |
| 16 GB | llama.cpp | 0.14 | 0.44 | 1.61 | 3.32 | 6.86 |

- **The context-sweep prompts are repeated filler sentences.** Atomic Engine guesses repeated
  token runs ahead, so those columns flatter it: at 16 GB it leads by 31 to 41% there and by
  6% on varied prompts. The varied-prompt column is the fairer one.
- **8 GB:** llama.cpp must move about half of the MoE layers to the CPU (`--n-cpu-moe 24`)
  even with the smallest checkpoint; Atomic Engine keeps the most used experts of a larger checkpoint in VRAM and
  reads prompts 3.7× as fast (3,859 against 1,033 tokens/s at 30k).
- **12 GB:** on varied prompts the two are within 7%, but Atomic Engine serves `UD-IQ3_XXS`
  where llama.cpp at this speed serves `UD-IQ1_M`, and it holds its speed after long prompts.
- llama.cpp answers short prompts sooner (0.14 against 0.25 s at 0.5k on 16 GB).
- The Atomic Engine rows are from its final configuration, measured a few minutes after the
  llama.cpp rows: a 512 MiB margin added to its VRAM cap after an earlier pass went 200 to
  350 MiB over the reservation. That earlier pass read speeds within 8% of these, apart from
  one point that did not repeat (8 GB at 8k: 30.7 tokens/s). The earlier pass is not in
  [bench/](bench/); those three figures are from notes taken during it.
- The free memory left by the pin (7.05 and 11.28 GiB) was read from `nvidia-smi` before each
  launch and is not in the raw results.

## Concurrency at 16 GB

llama.cpp `UD-IQ1_M`, 8×16k, through Keystone, varied prompts, 512 output tokens:

| Streams | 1 | 2 | 4 | 8 |
|---|---|---|---|---|
| Aggregate tokens/s | 148 | 257 | 347 | 495 |
| Per stream tokens/s | 151 | 131 | 88.5 | 62.8 |

Peak GPU memory 13.32 GiB ([raw results](../../llamacpp/flint-1.1-iq1m-16gib-8x16k/bench/results.json)).
Atomic Engine's server answers one request at a time by default; with 4 batch slots, launched
directly, it reached 210 tokens/s aggregate at 4 streams on `UD-IQ3_XXS` (first pass, no raw
record). That is a larger checkpoint than the llama.cpp row, so the two do not rank the
engines on concurrency.

## Accuracy

GSM8K (250 pinned questions, 4,096-token cap) and 30 tool calls (2,048-token cap),
`temperature: 0`, with the repo's
[chat comparison scorer](../qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py):

| Engine | Checkpoint | Launched | GSM8K | Truncated | Tool calls |
|---|---|---|---|---|---|
| Atomic Engine | `UD-IQ3_XXS` | through Keystone, 8 GB tier | **242/250 (96.8%)** | 0 | 29/30 |
| Atomic Engine | `UD-Q3_K_XL` | through Keystone, 16 GB tier (GSM8K) and 8 GB tier (tool calls) | 239/250 (95.6%) | 0 | 29/30 |
| llama.cpp | `UD-IQ1_M`, 8×16k | through Keystone, 8 streams | 234/250 (93.6%) | 6 | 29/30 |
| Atomic Engine | `UD-IQ3_XXS` | directly | 242/250 (96.8%) | 0 | 29/30 |
| llama.cpp | `UD-IQ3_XXS` | directly | 237/250 (94.8%) | 5 | 29/30 |
| llama.cpp | `UD-Q2_K_XL` | directly | 235/250 (94.0%) | 7 | not run at this cap |
| llama.cpp | `UD-IQ1_M` | directly | 234/250 (93.6%) | 8 | not run at this cap |

Raw results for the direct launches are in [bench/accuracy/](bench/accuracy/); the Keystone
runs are with [each](../../custom/flint-1.1-atomic/bench/accuracy/)
[recipe](../../llamacpp/flint-1.1-iq1m-16gib-8x16k/bench/).

- The one tool case every run misses is `schedule_meeting`, which ends without a call.
- With the tool scorer's default 256-token cap, 3 or 4 of 30 cases ended with
  `finish_reason: length` in earlier runs that are not kept here: Flint always thinks, and
  the cap cut the thinking before the call.
- A difference of a few questions out of 250 between checkpoints is within what one run can
  show; these runs do not rank `UD-IQ3_XXS` against `UD-Q3_K_XL`.

## Serving contract

Every deployment measured through Keystone passes the six
[chat-contract](../../tools/chat-contract/) checks (llama.cpp single-stream cells in
[bench/contract/](bench/contract/); the recipes carry their own): reasoning arrives in
`reasoning_content`, a tool call returns `finish_reason: tool_calls`, a strict `json_schema`
is honoured, 99.2 to 99.3% of prompt tokens come from cache on turn 2, and a fact is
retrieved from a 24,734-token prompt (11,454 tokens for the 8×16k recipe, whose slots hold
16,384).

Those runs use the verifier's `always_on` mode, which sends no switch. Thinking could not be
turned off in the three runs that did send one
([bench/contract/thinking-off/](bench/contract/thinking-off/)): with
`chat_template_kwargs: {"enable_thinking": false}` on both engines (direct launch) and with
`reasoning_effort: "none"` on Atomic Engine through Keystone, `reasoning_content` came back
with the same 67 characters as with no switch. `reasoning_effort: "none"` was not tried on
llama.cpp.

## What running Atomic Engine through Keystone costs

Keystone has no built-in Atomic Engine integration; the recipe registers it as a custom
engine with a launcher. Compared with the llama.cpp recipe that means: a separate install
(checkout, binary, Python environment) and four paths to edit; engine options fixed in the
manifest; no deep parking and no LMCache; a VRAM cap enforced through the launcher rather
than by the engine; x86_64 only (no Linux `aarch64` release); and Atomic Engine's own setup
lists Flint as experimental.

## Hardware and versions

- NVIDIA GeForce RTX 4090 Laptop GPU 16 GB (Keystone card limit 14.7 GiB), 61 GiB RAM, Intel
  Core i9-14900HX, x86_64, Ubuntu 26.04.1, driver 620.70.10, CUDA 13.5. The 8 and 12 GB
  figures come from this card with part of its memory pinned, not from 8 and 12 GB cards.
- Keystone 0.2.3. llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`.
- Atomic Engine `0.1.66`, tag `atomic-v0.1.66-r5`, `strata-poly` built from that tag by the
  project's setup, served by its OpenAI-compatible server.
- Checkpoints: `unsloth/flint-v1.1-GGUF` at `3a53d35c54c9cc25c24d535df4d262e10ab04b33`.
- The llama.cpp single-stream manifests are in [manifests/](manifests/); they are comparison
  inputs, not recipes.
- Measured 2026-12-09.
