# Inkling 2 Mini CapyCTL FP8 attention on GB10

I use the pinned CapyCTL checkpoint with the patched SGLang PR build and bundled DSpark. The managed measurements below are distinct from the retained published native comparison. [Full comparison](../../comparisons/inkling-2-mini-builds-gb10/) · [Model card](convert/MODEL_CARD.md).

| Item | Pinned setup |
|---|---|
| Hardware | NVIDIA GB10, unified memory; other hardware unmeasured |
| Weights | [capyctl/Inkling-2-Mini-NVFP4-FP8](https://huggingface.co/capyctl/Inkling-2-Mini-NVFP4-FP8) at `f3a7d6f69777e2713adaffbda1460581b1dabf60` |
| Engine | [SGLang PR #51926](https://github.com/sgl-project/sglang/pull/51926) at `92e894ef904bfdb5c0cf2f2a541cbd4eec023573`, plus the supplied three-file loader patch (+81/−13) |
| Draft | Bundled, unchanged `mtp.safetensors`; DSpark gamma 7 / eight tokens per verify block |
| Memory | Managed share 0.80, startup 102 GiB, BF16 KV, MAX_JOBS=1 |
| Context | Managed 262,144; native alternative keeps model default 1,048,576 |
| Lifecycle | Stop/restart only; parking/waking unqualified |

Exactly 144 attention projection matrices become E4M3 FP8 with per-output-channel FP32 scales. Thinking Machines' native NVFP4/MXFP8 experts, BF16 head, DSpark draft and tokenizer remain byte-identical. This is not a full-model FP8 conversion.

## Run through CapyCTL

I tested ordinary managed deployments on CapyCTL main `678a5159da7a720c1c680a545f91dab0842f93b8` on 2026-12-01. Its version string is `0.2.0-rc.1`, but it is **not the published 0.2.0-rc.1**. This recipe requires **0.2.0-rc.2 or later containing the fixed-share changes**; the published rc.1 does not suffice.

I served a local copy of the same pinned revision. The `model.hf` form in `deployment.yaml` is the portable source declaration, not a completed managed-download receipt. CapyCTL's Nemotron download started correctly, including the empty publisher file, but I cancelled it before completion. I did not qualify Inkling Hub provisioning.

Run only this engine on an otherwise idle machine, without a tighter memory cgroup. Managed admission and startup-overrun enforcement are not allocator caps. I used independent memory/process guards; polling cannot guarantee prevention of a freeze. On the tested build, a stop during loading waits behind initialization: it was accepted but processes remained after 120 seconds. I do not rely on stop as an emergency memory-recovery control or promise different behavior in an untested candidate.

Install and patch both source and installed package as below **before registration**. I use the noneditable pinned PR build, not a generic release or custom-engine manifest. I keep share 0.80, declared startup 102 GiB and explicit context 262,144, BF16 KV/convolution, FA4, page 128, separate full/SWA ratio 0.1 and DSpark gamma 7/block 8. Native scheduling produced 48 running slots (not a new explicit override), 1,189,376 full tokens, 118,912 local tokens and 1,066 states. The parsers and four optimization variables are explicit in the YAML.

The host needs **104 GiB managed / 12 GiB free reserve**, and at least 115.25 GiB available to admit the 103.25 GiB cold/Ready charge. The 0.75 GiB policy slack does not increase that charge. About **19.8 GiB remains free at peak: this deployment needs the machine to itself**.

```sh
export INKLING_CACHE=/home/me/sglang-inkling-pr51926-venv/.cache
capyctl engine add /home/me/sglang-inkling-pr51926-venv/bin/python3 \
  --name sglang-inkling --deep-park disabled --drift refuse \
  --approve-env MAX_JOBS \
  --approve-env SGLANG_OPT_INKLING2_VERIFY_REL_BIAS_KERNEL \
  --approve-env SGLANG_OPT_DSV41_DSPARK_MID_FOLD \
  --approve-env SGLANG_OPT_DSV41_DSPARK_PREPARE_INPUTS_ONCE \
  --approve-env SGLANG_OPT_DSV41_DSPARK_SKIP_PREFILLED_INPUTS \
  --env XDG_CACHE_HOME="$INKLING_CACHE" --env TORCH_HOME="$INKLING_CACHE/torch" \
  --env TRITON_CACHE_DIR="$INKLING_CACHE/triton" \
  --env FLASHINFER_WORKSPACE_BASE="$INKLING_CACHE/flashinfer" \
  --env CUTE_DSL_CACHE_DIR="$INKLING_CACHE/cute-dsl" \
  --env CUDA_CACHE_PATH="$INKLING_CACHE/cuda" --env TMPDIR="$INKLING_CACHE/tmp"
```

Only those five environment approvals are needed: no remote-code, option or path approval. Managed engines do not source `inkling-env`. Keep the same interpreter, patched installation, user, CUDA toolkit and absolute cache directories through preparation and real starts. `TORCH_EXTENSIONS_DIR` is reserved: do not set or approve it. I observed its default build root under `/home/me/sglang-inkling-pr51926-venv/.cache/torch_extensions`.

First pre-warm with **one compile job**: copy `deployment.yaml` to `/home/me/inkling-prewarm.yaml`, change only `memory: {share: 0.80, startup: 102GiB}` to `memory: {share: 0.45}`, and omit the warm peak declaration. Do not change context, storage, backend, parser, optimization or draft settings. Start the role:

```sh
capyctl start standalone --set host.lifecycle.activation=explicit \
  --set host.lmcache=off --set host.resource_policy.queue.request_deadline=2400s \
  --set host.resource_policy.memory.system.managed_limit=104GiB \
  --set host.resource_policy.memory.system.free_reserve=12GiB
# In another terminal:
capyctl deploy model --file /home/me/inkling-prewarm.yaml
capyctl start deployment inkling-2-mini --wait
# Send one short streamed request, then fully stop and verify GPU empty.
capyctl stop deployment inkling-2-mini
capyctl delete deployment inkling-2-mini --stop
# Preserve the installation and caches, then use the real declaration:
capyctl deploy model --file deployment.yaml
capyctl start deployment inkling-2-mini --wait
```

I observed preparation Ready in 273.579 s, compiler-excluded peak 61.358 GiB and whole-host peak 64.886 GiB. Real startup reused persistent kernel artifacts; this does not prove every kernel is compiled. Keep MAX_JOBS=1 in both stages (published native runs used 2); FlashInfer used one NVCC thread. A cold cache miss is not permission to raise the warm declaration. I observed collected/streamed `42`, separate reasoning, native usage/DONE and a structured Paris weather call, without reducing default effort 0.9. Restart-only is mandatory; parking remains unqualified.

## Managed against published

| Short metric | Published | Managed | Difference |
|---|---:|---:|---:|
| Aggregate tokens/s, c1 | 47.308 | 49.698 | +5.05% |
| Aggregate tokens/s, c2 | 66.587 | 72.225 | +8.47% |
| Aggregate tokens/s, c4 | 89.058 | 93.869 | +5.40% |
| Aggregate tokens/s, c8 | 134.132 | 141.206 | +5.27% |
| Decode tokens/s, c1 | 48.078 | 50.676 | +5.40% |
| Decode tokens/s, c2 | 37.394 | 38.120 | +1.94% |
| Decode tokens/s, c4 | 26.045 | 27.124 | +4.14% |
| Decode tokens/s, c8 | 20.187 | 21.257 | +5.30% |
| TTFT seconds, c1 | 0.194804 | 0.218060 | +11.94% |
| TTFT seconds, c2 | 0.245190 | 0.255404 | +4.17% |
| TTFT seconds, c4 | 0.302001 | 0.294056 | −2.63% |
| TTFT seconds, c8 | 0.446666 | 0.531541 | +19.00% |

| Full-chat input tokens | Published decode tokens/s | Managed decode tokens/s | Difference | Managed TTFT s |
|---|---:|---:|---:|---:|
| 8000 | 42.670 | 49.270 | +15.47% | 2.182 |
| 32000 | 40.568 | 39.382 | −2.92% | 9.020 |
| 64000 | 40.988 | 49.190 | +20.01% | 19.949 |
| 110000 | 32.723 | 37.674 | +15.13% | 38.790 |

| Memory/readiness metric | Published elected run | Managed |
|---|---:|---:|
| Warm Ready seconds | 247.133 | 224.610 first / 234.890 restart |
| First-ever cold-JIT Ready seconds | 881.58 | Not run; caches deliberately retained |
| Availability-derived whole-run host-use peak, GiB | 101.858 | 101.926 |
| Minimum MemAvailable, GiB | 19.831 | 19.763 |
| CapyCTL compiler-excluded startup peak, GiB | Not measured | 97.204 recorded maximum |
| Fixed charge, GiB | No managed charge | 103.25, unchanged |

“First” means a newly started engine with retained/pre-warmed caches, not first-ever cold JIT. I do not have a separate compiler-excluded restart peak: the store retains the revision maximum. Successful restart passed the unchanged overrun ceiling; I do not relabel the retained maximum as a restart measurement.

I do not claim uniform agreement: c1/c2 aggregate ranges overlap; c4 **93.437–97.721 versus 87.908–89.974** and c8 **140.400–146.338 versus 133.439–140.278** do not. Managed short medians are 5.1–8.5% higher but c8 first-token time is 19% slower. All four long-decode ranges overlap, yet medians differ by up to 20%; fresh seeds, reduced context (262,144 versus 1,048,576), preparation, compile jobs and protected warmup differ. This is not proof of a CapyCTL speedup or statistical equivalence.

Beyond smoke checking, I repeated the paired published retrieval/copy corpus: strict retrieval remained **56/60**, copy **100/100**, with zero HTTP or prompt-count errors. Four one-line variants exhausted the unchanged output cap; I retain them as accuracy failures. I did not repeat full GSM8K/HumanEval or qualify million-token context, vision or parking. The independent GPU guard had a shutdown zombie-ownership false positive; I preserved it, reproduced and corrected the harness before the successful restart. No foreign GPU process or emergency kill was observed.

After Ready, set `API` to the public CapyCTL inference base ending in `/v1` and load the owner credential into `CAPYCTL_API_KEY` without printing it:

```sh
curl --fail-with-body --silent --show-error "$API/chat/completions" \
  -H "Authorization: Bearer $CAPYCTL_API_KEY" -H 'Content-Type: application/json' \
  -d '{"model":"inkling-2-mini","messages":[{"role":"user","content":"What is 6 times 7?"}],"temperature":0,"max_tokens":512,"stream":true,"stream_options":{"include_usage":true}}'
```

## Evidence and validation boundary

[`bench/managed/`](bench/managed/) contains sanitised raw receipts and comparison data. `qualification.txt` records the complete live notes; `receipts.json` retains selected original evidence entries with their original relative names. The comparison tables above use the timing and memory sections of those notes, backed by `speed.json`, Ready/start receipts and guard timelines in `receipts.json`. Physical peak is MemTotal minus minimum MemAvailable, not isolated engine allocation and not CapyCTL's compiler-excluded baseline-drop startup measurement. I do not equate those metrics.

The CI workflow `.github/workflows/validate.yml` installs the **latest stable release**, without a version pin, using `curl -fsSL https://edurdias.github.io/capyctl/install.sh | sh`, then validates every deployment. This cannot select a release candidate automatically. Once rc.2 exists, change only that installation command to `curl -fsSL https://edurdias.github.io/capyctl/install.sh | sh -s -- --version 0.2.0-rc.2` (or a later qualified release). I leave the workflow unchanged here. Older released validators do not understand this fixed-share document. Offline document validation is not a live memory-fit check; capacity must come from the target observation, not an invented role field.

## Install and apply the required patch

Prerequisites are Linux aarch64, Python 3.12 and the existing CUDA 13.0 toolkit. The installer creates an isolated environment and does not change system packages, drivers or the toolkit. **`install.sh` and `patches/sglang-inkling-fp8-attention.diff` are byte-for-byte copies of the exact files used for the measurements**, not a new installation recipe. Their SHA-256 identities are:

```text
3ae7f48baae032d85c65c6f09b645642746f259ae47f7e90251e7b50b476249f  install.sh
46ec5d560bd8507c2a5f935092af98c1d803bb10d2c2cf872b6c68a1c0bf02d8  patches/sglang-inkling-fp8-attention.diff
```

From this directory, install once, then apply the patch to both the pinned source and installed package:

```bash
export PYTHONDONTWRITEBYTECODE=1
bash install.sh
PATCH="$PWD/patches/sglang-inkling-fp8-attention.diff"
source /home/me/sglang-inkling-pr51926-venv/bin/inkling-env
patch --directory "$VIRTUAL_ENV/.cache/src/sglang-92e894ef904bfdb5c0cf2f2a541cbd4eec023573" -p1 < "$PATCH"
patch --directory "$VIRTUAL_ENV/lib/python3.12/site-packages" -p2 < "$PATCH"
```

Do not apply it to another SGLang version or environment. The unpatched PR does not load these FP8 attention weights. The patch reuses the existing compressed-tensors dynamic-per-token FP8 linear method, returns BF16 activations to unchanged attention kernels and retains strict tensor/dtype/completeness checks.

## Download the pinned runtime files

The Hugging Face repository is private until the recipe PR merges; links use its final public URL. This Hub download path was not reproduced while private. The measured local payloads and repaired index were audited separately.

```bash
hf download capyctl/Inkling-2-Mini-NVFP4-FP8 \
  --revision f3a7d6f69777e2713adaffbda1460581b1dabf60 \
  --local-dir /home/me/models/Inkling-2-Mini-capyctl-fp8attn \
  --include model-00001-of-00001.safetensors model.safetensors.index.json \
  mtp.safetensors config.json generation_config.json hf_quant_config.json \
  chat_template.jinja processor_config.json special_tokens_map.json \
  tiktoken/tokenizer.model tokenizer.json tokenizer_config.json
```

| File | SHA-256 |
|---|---|
| Main shard | `b7fbb2591af534e7124254af7f4c5e92a9909ec555a48208b4b75b11969b2b5d` |
| Bundled draft | `7c3b651317f01f73bcf4e1dceba66ef8b7e1a1eac6bc171e882e690a4b10a1d2` |
| Repaired index | `299eec2ea8fd903cd2cafe74c3c09e5baa6161b5c85359b5f911712a32da7f71` |

The pin includes the index repair: 1,388 tensor names, including all 144 new scales, mapped to the actual main shard. Later model-card-only commits do not replace this weights pin.

## Run outside CapyCTL (alternative)

Run with the GPU otherwise idle. Set `INKLING_BIND` to your local loopback bind value before starting; no machine-specific bind value is published. `launch.sh` preserves the measured SGLang arguments and four DSpark optimization variables, with only the local checkpoint/interpreter paths and bind value supplied by the operator. It deliberately adds no context override.

```bash
bash launch.sh
# In another terminal, set INKLING_API_URL to the engine's local API endpoint.
curl -s "$INKLING_API_URL/v1/chat/completions" \
  -H 'Content-Type: application/json' \
  -d '{"model":"inkling-2-mini","messages":[{"role":"user","content":"Hello"}],"temperature":0,"max_tokens":512}'
```

Keep the model's default high effort (0.9) when reproducing the measurements. `enable_thinking:false` is not an Inkling template switch. Gamma 2 failed before readiness; gamma 4 is **[INFERENCE]** excluded by the same exact-size guard and was not redundantly launched. Only gamma 7 is supported by this implementation.

## Measured results

Short values are aggregate completion tokens / round wall span, median of three measured rounds after one warm-up. Context values are single-stream post-first-token decode, also three rounds. All use default high effort, temperature zero and a 512-total-output-token cap including reasoning.

| Measurement | Elected FP8 DSpark | Community standard (`tv-std`) |
|---|---:|---:|
| Aggregate tokens/s, 1 / 2 / 4 / 8 streams | 47.31 / 66.59 / 89.06 / 134.13 | 48.58 / 62.51 / 84.34 / 129.86 |
| Decode tokens/s, 8k / 32k / 64k / 110k | 42.67 / 40.57 / 40.99 / 32.72 | 41.42 / 40.79 / 34.75 / 31.92 |
| Short TTFT s, 1 / 2 / 4 / 8 streams | 0.195 / 0.245 / 0.302 / 0.447 | 0.231 / 0.274 / 0.303 / 0.384 |
| GSM8K / tools / HumanEval | 240/250 / 28/30 / 149/164 | 241/250 / 28/30 / 154/164 |
| Truncations, same task order | 2 / 0 / 12 | 2 / 0 / 7 |
| Retrieval, all-three-code / ordered exact | 56/60 / 56/60 — strict fail | 56/60 / 56/60 — strict fail |
| Strict copy | 100/100 | 100/100 |

The elected setup passes the declared baseline-relative Wilson/no-new-tool-type gates, not a claim of equal quality. Full HumanEval on original-weight SGLang is 151/164 with 10 truncations. **[INFERENCE] Both the engine stack and FP8 contribute to the observed 154 → 151 → 149 gap**; this single greedy cohort does not prove a causal split or statistical significance.

## Cold start and limits

One fresh-JIT start at 0.80 with `MAX_JOBS=2` reached readiness in **881.58 s (about 882 s)**, with minimum observed **4.36 GiB MemAvailable** across 444 two-second samples and 22.50 GiB at ready. The isolated JIT cache was moved aside and restored; the filesystem page cache was not dropped. This is cold-JIT, not cold-machine/download qualification. Measurements used a 3 GiB memory watcher; `launch.sh` is the engine command, not that benchmark supervisor. Monitor MemAvailable and keep the machine otherwise idle during first compilation.

An earlier original-checkpoint plain cold start at 0.80 was stopped below the safety floor. The elected success does not qualify plain-mode cold startup. Warm elected speed-start readiness was 247.13 s, with 20.48 GiB available at ready and 19.83 GiB minimum; these are not total model allocations.

Only GB10 was measured. The model's default limit remains 1,048,576 tokens, but nothing beyond 220k was tested on the elected setup. Both recipes fail strict retrieval completeness; no arbitrary long-context accuracy claim is made. Vision/multimodal quality, other hardware, other engine versions and parking/waking remain unqualified. CPU/offline checks are not engine qualification.

Apache-2.0 derivative of Thinking Machines' model. Retain upstream licenses and notices; this independent conversion implies no upstream endorsement. See the [model card](convert/MODEL_CARD.md) for conversion details and attribution.
