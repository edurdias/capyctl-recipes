# Nemotron 3.5 Super VL NVFP4 with native MTP on GB10

I elect NVIDIA's unchanged checkpoint on SGLang 0.5.22 with native MTP and the measured bounded pools. **Retrieval is measured through 64k input tokens, not 96k/111k.** The corrected longer MTP retrieval run caused a hard freeze; no log was recovered for that attempt. Earlier the same day, a separate vLLM automatic-KV launch caused a confirmed OOM. I retain both findings and both seeded retrieval misses in the [comparison](../../comparisons/nemotron-3.5-super-vl-drafters-gb10/).

| Item | Value |
|---|---|
| Hardware | One GB10, 128 GB unified memory |
| Checkpoint | [NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4/tree/9838c91537e6be21dec2f5276b784211a06fbeea) |
| Revision | `9838c91537e6be21dec2f5276b784211a06fbeea` |
| Engine | Installed SGLang 0.5.22; no engine patch |
| Drafter | Checkpoint's native MTP; EAGLE, 3 steps, top-k 1, 4 draft-tree tokens |
| Pools | Static fraction 0.78; 262,144 total tokens; 32 Mamba states |
| Attention / state | FlashInfer; FP8 E4M3 KV; BF16 Mamba state |
| Scheduling | 2 running requests; 1,024-token prefill chunks; 8,192 maximum prefill tokens |
| Parsers | `nemotron_3` reasoning; `qwen3_coder` tool calls |
| Context setting | 73,728 total tokens: the 65,536-token qualified input plus 8,192 output tokens (measured runs used 114,688; lowered so the engine rejects much longer inputs) |
| Measured | Managed: 2026-11-30, main 678a5159; published native: 2026-11-23; greedy/default thinking |

## Run through CapyCTL

I tested ordinary managed deployments on CapyCTL main `678a5159da7a720c1c680a545f91dab0842f93b8` on 2026-11-30. Its version string is `0.2.0-rc.1`, but it is **not the published 0.2.0-rc.1**. This recipe requires **0.2.0-rc.2 or later containing the fixed-share changes**; the published rc.1 does not suffice.

I served a local copy of the same pinned revision. The `model.hf` form in `deployment.yaml` is the portable source declaration, not a completed managed-download receipt. CapyCTL's Nemotron download started correctly, including the empty publisher file, but I cancelled it before completion. I did not qualify Inkling Hub provisioning.

Run only this engine on an otherwise idle machine, without a tighter memory cgroup. Managed admission and startup-overrun enforcement are not allocator caps. I used independent memory/process guards; polling cannot guarantee prevention of a freeze. On the tested build, a stop during loading waits behind initialization: it was accepted but processes remained after 120 seconds. I do not rely on stop as an emergency memory-recovery control or promise different behavior in an untested candidate.

Use the unpatched SGLang 0.5.22 installation. I keep share 0.78, declared startup 89 GiB, 73,728 context, two running slots, 262,144 pooled tokens and 32 BF16 Mamba states. FP8 KV, FlashInfer, 1,024/8,192 prefill, EAGLE steps 3/top-k 1/draft tokens 4 and both parsers are recorded in the YAML. The 89 GiB declaration rounds the published whole-host peak upward; the cold/Ready charge is 90.25 GiB. It requires 101 GiB managed and 20 GiB free reserve (at least 110.25 GiB available at admission).

```sh
capyctl engine add /home/me/sglang-0.5.22-venv/bin/python \
  --name sglang-super --deep-park disabled --drift refuse \
  --allow-remote-code --approve-env MAX_JOBS
capyctl start standalone --set host.lifecycle.activation=explicit \
  --set host.lmcache=off --set host.resource_policy.queue.request_deadline=2400s \
  --set host.resource_policy.memory.system.managed_limit=101GiB \
  --set host.resource_policy.memory.system.free_reserve=20GiB
# In another terminal:
capyctl deploy model --file deployment.yaml
capyctl start deployment nemotron-super --wait
```

No extra option/path approval is needed. Remote-code approval and exact-name MAX_JOBS approval are required. CapyCTL owns PATH, bytecode policy, private listener, authentication and protected logging. I observed Ready, collected and streamed answers `42`, native usage/SSE completion and a structured Paris weather call. Stop/restart frees and reloads the engine; parking is not qualified.

## Managed against published

| Metric | Published | Managed | Difference |
|---|---:|---:|---:|
| c1 aggregate tokens/s | 35.501 | 35.585 | +0.24% |
| c1 decode tokens/s | 36.241 | 36.346 | +0.29% |
| c1 TTFT seconds | 0.2573 | 0.3302 | +28.3%, +0.073 s |
| c8 aggregate tokens/s | 50.796 | 50.185 | -1.20% |
| c8 decode tokens/s | 26.381 | 26.501 | +0.45% |
| c8 TTFT seconds | 29.225 | 30.078 | +2.92% |
| Decode 8,192 input tokens/s | 33.74 | 35.697 | +5.80% |
| Decode 32,768 input tokens/s | 35.42 | 35.700 | +0.79% |
| Decode 65,536 input tokens/s | 36.43 | 34.931 | -4.12% |

| Memory metric | Published | Managed |
|---|---:|---:|
| Availability-derived peak host use, GiB | 88.077 | 87.881 |
| Minimum MemAvailable, GiB | 33.612 | 33.809 |
| CapyCTL reported startup peak, GiB | Not measured | 82.617 cold / 83.729 restart |
| Token / state / request slots; context | 262144 / 32 / 2; measured 114688 | 262144 / 32 / 2; 73728 |
| Retrieval 32k / 64k | 5/6 / 6/6 published fixtures | 1/1 / 1/1 separate smoke fixtures; not equivalent accuracy evidence |

| Readiness | Published | Managed |
|---|---|---|
| Newly started engine, retained kernel caches | Not measured | 321.085 s |
| Restart | Not measured | 280.898 s |
| First-ever cold JIT | Not measured | Not measured |
| Fixed charge | No managed charge | 90.25 GiB cold and Ready |

Short throughput medians differ by at most 1.2%, but I do not claim uniform agreement: one-stream TTFT is **0.33 s versus 0.26 s**; eight-stream aggregate rounds **50.110–50.699 versus 50.771–51.018** do not overlap despite the 1.2% median difference. Published measured context was 114,688 versus managed 73,728. CapyCTL skips native warmup and performs its own readiness probe; seeds and protected launch policy also differ. I do not infer statistical equivalence.

I smoke-checked retrieval at 32k/64k (2/2 separate code fixtures); I did not re-measure published retrieval accuracy. Keep retrieval at or below 64k; 65,536 was a decode probe only. The historical 96k/111k freeze is not qualified by these results. Full task accuracy, vision and endurance were not re-run.

After Ready, set `API` to the public CapyCTL inference base ending in `/v1` and load the owner credential into `CAPYCTL_API_KEY` without printing it:

```sh
curl --fail-with-body --silent --show-error "$API/chat/completions" \
  -H "Authorization: Bearer $CAPYCTL_API_KEY" -H 'Content-Type: application/json' \
  -d '{"model":"nemotron-super","messages":[{"role":"user","content":"What is 6 times 7?"}],"temperature":0,"max_tokens":512,"stream":true,"stream_options":{"include_usage":true}}'
```

## Evidence and validation boundary

[`bench/managed/`](bench/managed/) contains sanitised raw receipts and comparison data. `qualification.txt` records the complete live notes; `receipts.json` retains selected original evidence entries with their original relative names. The comparison tables above use the timing and memory sections of those notes, backed by `speed.json`, Ready/start receipts and guard timelines in `receipts.json`. Physical peak is MemTotal minus minimum MemAvailable, not isolated engine allocation and not CapyCTL's compiler-excluded baseline-drop startup measurement. I do not equate those metrics.

The CI workflow `.github/workflows/validate.yml` installs the **latest stable release**, without a version pin, using `curl -fsSL https://edurdias.github.io/capyctl/install.sh | sh`, then validates every deployment. This cannot select a release candidate automatically. Once rc.2 exists, change only that installation command to `curl -fsSL https://edurdias.github.io/capyctl/install.sh | sh -s -- --version 0.2.0-rc.2` (or a later qualified release). I leave the workflow unchanged here. Older released validators do not understand this fixed-share document. Offline document validation is not a live memory-fit check; capacity must come from the target observation, not an invented role field.

## Run outside CapyCTL (alternative)

Use an installed SGLang 0.5.22 environment with its compatible CUDA/FlashInfer stack. `huggingface_hub` is needed for download. The manifest pins the full Hub revision and lists every runtime file explicitly: all 88 weight shards, their index, tokenizer/chat files, processor configurations, and publisher Python modules. NVIDIA's checkpoint is used as is, including its pinned processor correction; there is no conversion or checkpoint upload. The [weight audit](../../comparisons/nemotron-3.5-super-vl-drafters-gb10/checkpoint-audit.json) matched all 88 weight hashes (75,010,188,240 bytes).

From this directory:

```sh
/home/me/sglang-0.5.22-venv/bin/python -B launch.py download \
  --model-dir /home/me/models/Nemotron-3.5-Super-VL-120B-A12B-NVFP4

python3 -B launch.py serve \
  --model-dir /home/me/models/Nemotron-3.5-Super-VL-120B-A12B-NVFP4 \
  --python /home/me/sglang-0.5.22-venv/bin/python
```

The launcher preserves the measured model arguments, served model name `nemotron-super`, port 8350, and loopback binding via SGLang's default. It sets `MAX_JOBS=2`, puts the engine environment on `PATH` for kernel compilation, and disables Python bytecode. It refuses an occupied compute device and requires a working user systemd manager. Each invocation gets its own scope with `MemoryMax=95G` and swap disabled. A 90 GiB planned footprint must leave at least 20 GiB available before launch; a separate 4 GiB MemAvailable guard stops only that invocation's scope. Ctrl-C also stops that owned scope, not other services.

**Those stricter operator safeguards have not been engine-measured.** The completed measurements used a 100 GiB cap, and the later long-probe attempt still froze despite its cap and guard. [INFERENCE] The 90 GiB plan combines observed weights, bounded pools, and runtime allowance; it is not a measured maximum. Do not rely on polling or cgroup accounting alone to prevent another hard freeze. Run only one engine at a time. **Keep the complete rendered input at or below 64,000 tokens; do not launch 96k/111k probes from this recipe.** This recipe sets `--context-length 73728` (the measured runs used 114,688) so the engine itself rejects longer inputs; the memory pools are set separately and unchanged, and the lower limit was not re-measured.

Once the engine reports readiness, set `ENDPOINT` to its loopback API endpoint and send a short request, for example:

```sh
curl "$ENDPOINT/v1/chat/completions" \
  -H 'Content-Type: application/json' \
  -d '{"model":"nemotron-super","messages":[{"role":"user","content":"What is 6 times 7?"}],"temperature":0,"max_tokens":512}'
```

This is a reproduction command, not an observed output. Thinking remains at the model default. For request budgeting, MTP reserves four slots: `max_tokens <= min(32768, 73728 - input_tokens - 4)`.

## Retained measurements

| Metric | NVIDIA NVFP4 · SGLang 0.5.22 native MTP |
|---|---:|
| c1 aggregate / post-first-token decode | 35.50 / 36.24 tokens/s |
| c1 time to first token | 0.26 s |
| c2 aggregate / per-user decode | 51.44 / 26.49 tokens/s |
| c4 / c8 aggregate, two engine slots | 49.75 / 50.80 tokens/s |
| 8,192 / 32,768 / 65,536 input-token decode | 33.74 / 35.42 / 36.43 tokens/s |
| Sampled peak system use / minimum available | 88.08 / 33.61 GiB, completed phases only |
| GSM8K / tools / HumanEval | 242/250 / 30/30 / 161/164 |
| Retrieval 32k / 64k | 5/6 / 6/6 |
| Copy, 100 deterministic 2k-token cases | 100/100 |

Timings are medians of three measured rounds after warmup, with a 512-output-token cap; aggregate includes time to first token, decode excludes it. c4/c8 include queuing at the two-request engine limit. Memory is sampled system-wide unified memory, not a GPU-only allocation or the later frozen phase's peak.

The full task gate passes against **the same NVIDIA checkpoint on SGLang 0.5.22 without a drafter** using the established Wilson95 accuracy/truncation bounds, complete matching methods and case sets, zero HTTP errors, tools 30/30, and explicit output review. All full suites have zero HTTP errors and truncations. b has two paired GSM8K losses and one HumanEval gain; both rows share helper-function HumanEval limitations. The [comparison](../../comparisons/nemotron-3.5-super-vl-drafters-gb10/) gives the cases, bounds, and retained scores without rescoring them.

The 32k MTP retrieval miss is real; the no-drafter row misses the analogous seeded document at 64k. Neither is erased. A successful 110k decode-speed probe is retained in the comparison, but it does not qualify 96k/111k retrieval or safe operation. Image/video, endurance, maximum context/concurrency, and parking remain unqualified. The existing `vllm/nemotron-3.5-super-vl-120b-a12b-nvfp4-gb10` recipe needs a memory-safety review; its earlier success is not evidence that it meets this reserve.
