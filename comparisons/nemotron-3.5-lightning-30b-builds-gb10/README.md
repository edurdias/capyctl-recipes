# Nemotron 3.5 Lightning 30B-A3B: faster decoding, but no replacement

I publish **no checkpoint and no new recipe**. Both selective NVFP4 builds pass the full accuracy, truncation, HTTP-error and tool gates, but both fail the required HumanEval looping gate. I keep [NVIDIA's NVFP4 checkpoint](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4/tree/bee7596271d1495f6992ae224aefde4410e816b8), `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-NVFP4 @ bee7596271d1495f6992ae224aefde4410e816b8`.

![Measured throughput and quality verdict](summary.svg)

## What I tried and why

NVIDIA's checkpoint already packs its experts and output head in NVFP4, but leaves 23 Mamba input projections and 23 Mamba output projections in FP8, and 24 attention matrices in BF16. I tried converting the **Mamba input projections only**, and **those plus attention**, to W4A16 NVFP4. Attention is BF16 in the source checkpoint, not FP8. [INFERENCE] Reading fewer weight bytes per generated token could improve memory-bound decoding; that is the motivation, not a measured bandwidth claim.

I quantized selected matrices from the pinned [BF16 source](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16/tree/a9904d24bcc1d289a1950fa9d2b978c47cf903b9), `nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16 @ a9904d24bcc1d289a1950fa9d2b978c47cf903b9`, rather than requantizing reconstructed FP8 values. The converter searches 21 block-scale multipliers from 0.60 through 1.10, uses 16-weight blocks, FP8 E4M3 block scales and nearest-even E2M1 weights. Attention Q/K/V share a global FP32 scale for native fusion. There is no new activation quantizer or activation calibration. This is a direct PyTorch converter, not a ModelOpt export; the upstream OpenMDW 1.1 license is retained.

Mamba output projections, output head, experts, embeddings, routers, convolution, norms, recurrence parameters, KV scales and MTP remain byte-identical to NVIDIA's checkpoint. Quantized projections do not mean quantized recurrence or state.

## Stored-weight ablation and build checks

I selected the layouts using next-token agreement with BF16 on 11,937 fixed answer positions from 200 prompts. These are reconstructed-weight diagnostics, **not task accuracy or native runtime results**. Deterministic BF16 continuations have reasoning disabled and a 64-token cap; teacher forcing uses the same positions, Transformers SDPA and grouped experts, with MTP inactive.

| Layout | Agreement with BF16 | Estimated active bytes/token [INFERENCE] | Bytes saved against NVIDIA [INFERENCE] |
|---|---:|---:|---:|
| NVIDIA's NVFP4 checkpoint | 95.920% | 2,435,473,452 | — |
| Input only | 95.392% | 2,156,770,768 | 278,702,684 |
| Output only | 94.655% | 2,324,684,752 | 110,788,700 |
| Attention only | 95.543% | 2,233,680,012 | 201,793,440 |
| Input + attention | 95.141% | 1,954,977,328 | 480,496,124 |
| Input + output | 94.907% | 2,045,982,068 | 389,491,384 |
| All three | 94.312% | 1,844,188,628 | 591,284,824 |

Input plus attention saves 19.73% of estimated active serialized reads for a 0.779-percentage-point agreement loss against NVIDIA. Adding output conversion loses another 0.829 points for 110.8 MB/token saved, so I keep the sensitive output projections unchanged. Attention-only offers less saving and slightly higher agreement; it is recorded, not discarded from the evidence. The byte estimate counts six of 128 routed experts, shared experts, projections, head, scales and small retained tensors; it excludes embedding, MTP, activation/KV/state traffic and cache reuse.

Both selected candidates were built twice. **Each candidate's checkpoint files are byte-identical across the two builds**: every file size and SHA-256 matches, and conversion manifests differ only in elapsed time. Input-only changes 23 matrices and contains 21,280,886,912 tensor payload bytes; input plus attention changes 47 and contains 21,079,093,472. Complete untouched-tensor preservation and BF16 reconstruction audits pass. Fresh source downloads and inventories also reproduce the pinned audits. Both candidates execute every changed packed-NVFP4 fused module in short native checks on SGLang 0.5.22 and vLLM 0.32.0: 23 modules for input-only, 35 for input plus attention. This proves coverage, not quality qualification.

Evidence: [layout-bytes.json](layout-bytes.json), [stored-weight results](tensors/results/), [conversion script](convert.py), [first build manifests](bench/), and [repeat build/native audits](bench/host-a-phase1/).

## Matched GB10 speed

All measurement rows below come from the final GB10 only. An earlier partial run on another GB10 is retained as history, not mixed into these tables. All three checkpoints use **SGLang 0.5.22 with the same engine settings and unchanged clients**.

| Aggregate tokens/s | NVIDIA's NVFP4 checkpoint | Input only | Input + attention |
|---|---:|---:|---:|
| Short, one stream | 69.545 | 88.652 | 99.548 |
| Short, two streams | 108.297 | 133.048 | 140.515 |
| Short, four streams | 161.444 | 184.327 | 191.838 |
| Short, eight streams | 225.301 | 244.743 | 251.861 |
| Exact 24k, one stream | 20.625 | 20.636 | 21.024 |
| Exact 24k, four streams | 25.630 | 24.115 | 24.039 |
| Exact 8k, one stream | 58.439 | 70.411 | 77.004 |
| Exact 32k, one stream | 38.258 | 41.498 | 43.458 |
| Exact 64k, one stream | 24.612 | 25.080 | 25.685 |
| Exact 110k, one stream | 15.015 | 14.737 | 14.846 |

Rounded to one decimal, one-stream throughput is **69.5 / 88.7 / 99.5 tokens/s**, and eight-stream throughput is **225.3 / 244.7 / 251.9**. Input plus attention is the speed leader, but neither candidate is universally faster: both lose aggregate throughput at 110k and at 24k with four streams.

| Exact input | NVIDIA decode tok/s / TTFT s | Input-only decode tok/s / TTFT s | Input + attention decode tok/s / TTFT s |
|---|---:|---:|---:|
| 8k | 69.126 / 1.369 | 88.562 / 1.494 | 99.412 / 1.516 |
| 32k | 67.569 / 5.824 | 85.838 / 6.388 | 96.204 / 6.473 |
| 64k | 65.557 / 13.013 | 82.727 / 14.242 | 92.074 / 14.389 |
| 110k | 62.878 / 25.969 | 78.612 / 28.238 | 86.874 / 28.604 |

Both candidates have worse time to first token at **every measured long context**, despite faster decode. Aggregate throughput includes prefill; faster decode does not establish lower end-to-end latency.

Evidence: [NVIDIA run](bench/runs/host-a-nvidia-current-r1/), [input-only speed](bench/runs/host-a-mamba-in-speed-r1/), [input-plus-attention speed](bench/runs/host-a-in-attention-speed-r1/).

## Full quality gates: repeated output prevents publication

I use the full matched GSM8K-250, tools-30 and HumanEval-164 sets, not the passing preliminary screens. Bounds are NVIDIA's ordinary two-sided 95% Wilson endpoints with **z = 1.96**. Candidate observed accuracy must reach the lower endpoint; truncation and looping rates must not exceed their respective upper endpoints. HTTP errors must be zero and tools must score 30/30. Every length-limited result counts as wrong.

| Full gate / task | NVIDIA's NVFP4 checkpoint | Required bound | Input only | Input + attention |
|---|---:|---:|---:|---:|
| Accuracy: GSM8K | 236/250 | ≥90.821% | 237/250 (94.800%), pass | 238/250 (95.200%), pass |
| Accuracy: tools | 30/30 | ≥88.648%, also 30/30 | 30/30, pass | 30/30, pass |
| Accuracy: HumanEval | 158/164 | ≥92.249% | 152/164 (92.683%), pass | 152/164 (92.683%), pass |
| Truncation: GSM8K | 0/250 | ≤1.513% | 0/250, pass | 3/250 (1.200%), pass |
| Truncation: tools | 0/30 | ≤11.352% | 0/30, pass | 0/30, pass |
| Truncation: HumanEval | 2/164 | ≤4.337% | 2/164 (1.220%), pass | 2/164 (1.220%), pass |
| HTTP errors: every task | 0 | 0 | 0, pass | 0, pass |
| Tools exact gate | 30/30 | 30/30 | 30/30, pass | 30/30, pass |
| Looping: GSM8K | 20/250 | ≤12.033% | 25/250 (10.000%), pass | 24/250 (9.600%), pass |
| Looping: tools | 0/30 | ≤11.352% | 0/30, pass | 0/30, pass |
| **Looping: HumanEval** | **18/164** | **≤16.681%** | **36/164 (21.951%), FAIL** | **37/164 (22.561%), FAIL** |

The candidates' accuracy is **not below the required accuracy bounds**. Their raw HumanEval pass count is lower than NVIDIA's (152 versus 158), so I do not claim equal or better measured coding accuracy. The disqualifying failure is repeated output, not the accuracy gate. [INFERENCE] Repeated output consumes tokens and time even when the eventual answer is correct; this comparison does not isolate its incremental cost.

The [fixed written looping rubric](bench/repetition-definition.json) was written before candidate review. A case counts once if either:

- **A:** substantially the same passage of at least 32 whitespace-delimited words occurs at least three non-overlapping times without a new premise, constraint or implementation change; or
- **B:** across at least 1,000 reasoning words, the response revisits an already-derived answer/implementation choice, or announces that it will now finish, at least five later times without a new constraint.

Ordinary checking once or twice, distinct cases and necessary code/signature reuse are excluded. Wrong answers and truncations are not looping by themselves. I review reasoning and final fields, combining corpus-wide recurrence analysis with model-assisted/manual semantic adjudication. Long-field reviews use recurrence contexts, distributed passages and endings; this is not independent human annotation or a purely automatic detector. Saved reports retain case IDs, quotes, offsets, exclusions and limitations. The final gates explicitly use z = 1.96; older quantile-based interval files remain historical evidence.

Both candidates pass preliminary screens, but those do not qualify a build. Input plus attention was elected for full testing for its speed; after its failure, input-only also received a full run and failed the same required gate. **I publish neither checkpoint, create no recipe, and keep NVIDIA's checkpoint at the pinned revision.**

Evidence: [final matrix](bench/final-matrix.json), [final numeric bounds](bench/host-a-gates-z196.json), [NVIDIA full review](bench/runs/host-a-nvidia-current-r1/output-review.json), [input-only full evidence](bench/runs/host-a-mamba_in-full-r1/), [input-plus-attention full evidence](bench/runs/host-a-in_attention-full-r1/).

## Memory per launch

I sampled system memory every 0.5 seconds. Each row is a separate final-GB10 launch: peak delta from its own preflight, absolute system-used peak and minimum available memory, in GiB. These are **system-wide**, not engine-only allocations; sub-sample peaks are not excluded.

| Launch | Peak delta GiB | Absolute system peak GiB | Minimum available GiB |
|---|---:|---:|---:|
| Convert input only | 4.557 | 8.392 | 113.297 |
| Convert input + attention | 5.180 | 8.981 | 112.708 |
| Input-only native check, SGLang | 27.894 | 31.821 | 89.868 |
| Input-only native check, vLLM | 36.657 | 41.384 | 80.305 |
| Input + attention native check, SGLang | 25.347 | 30.991 | 90.698 |
| Input + attention native check, vLLM | 36.696 | 41.297 | 80.392 |
| NVIDIA matched benchmark | 29.962 | 34.554 | 87.135 |
| Input-only matched speed | 30.744 | 34.275 | 87.414 |
| Input + attention matched speed | 28.533 | 32.869 | 88.820 |
| Input-only quality screen | 29.283 | 32.841 | 88.848 |
| Input + attention quality screen | 28.135 | 31.957 | 89.732 |
| Input + attention full quality | 28.229 | 32.047 | 89.643 |
| Input-only full quality | 93.796 | 97.742 | 23.948 |

The machine was not exclusive during the input-only full quality run: another service, outside this comparison, loaded models while it ran. [INFERENCE] Its contribution follows from that service's own log, which shows it starting with about 30 GiB already in use. That phase measured quality only, with no timing measurements, HTTP errors or timeouts. Its 93.796 GiB peak delta and 23.948 GiB minimum available are system-wide, not attributable to the engine; the other benchmark launches have about 30 GiB peak deltas. Its minimum remained above the 20 GiB reserve and no guard fired. Every launch used a 95 GiB scope ceiling, a planned 48 GiB allowance, at least 20 GiB planned reserve, a 20 GiB reserve guard and a 4 GiB emergency guard. CPU preparation scopes are not engine measurements and have no sampled rows here.

## Method and reproduction

The matched launch uses 131,072 explicit FP8 E4M3 KV tokens, 48 Mamba slots, admission eight, decode graph batches 1/2/4/8 (requested maximum 16), prefix caching, Marlin MoE, FlashInfer attention and Triton linear-attention kernels. K and V allocate 0.19 GiB each; Mamba convolution and SSM state are logged as 0.04 GB and 1.10 GB. There is no drafter or connector. Conversion uses `MAX_JOBS=2` and expandable CUDA segments.

The unchanged timing client uses fixed chat/code prompts, default thinking, temperature zero, normal EOS, one warm-up and three measured rounds at each concurrency. Short and serial long-context outputs cap at 512 tokens including reasoning; exact-24k controls cap at 128. Long inputs have exact native template lengths and three distinct rounds. Native token-count mismatches invalidate a row. Decode excludes the first token; aggregate is native completion-token usage divided by round wall span.

The unchanged quality clients use default thinking and a **32,768-token output cap**. I applied the same opt-in **2,400-second client timeout floor** to all three checkpoints through the experiment's client-only `sitecustomize.py`; the clients and installed packages were not edited. Client hashes reproduce the upstream files. HumanEval executes generated code in unprivileged, resource-limited temporary directories, not a security sandbox.

Retained scripts include [download.py](download.py), [convert.py](convert.py), [run-bench.py](run-bench.py) and [prepare-context.py](prepare-context.py). Use `python3 -B` for Python invocations to avoid `__pycache__`; example checkout paths use `/home/me`. Reproduction requires the pinned source files and the unchanged comparison clients and prompt assets described by the manifests; build equality alone never substitutes for native speed and quality gates.

[publication-audit.json](publication-audit.json) records publication provenance and sanitization. The chart and its generating script are retained alongside this comparison. I archived chronological working notes outside the repository at `/var/tmp/keystone-webui/nemotron30/comparison-archive/`; `NOTES.md` is not published. No checkpoint was uploaded, and no commit or push was made as part of this write-up.
