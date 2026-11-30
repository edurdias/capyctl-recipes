# Managed deployment draft — not qualified

I keep `launch.sh`, the installer and loader patch unchanged. This draft was validated with CapyCTL `fix/fixed-share-unified-memory` at `a755da5828e95688ec3f191d8fda06996ce6df77` (0.2.0-rc.1), built from source. Updated ADR 0014 A25 makes the declared peak authoritative; A26 retains the looped-model restrictions and ADR 0017 the protected PR-layout support. None is native engine qualification.

I keep the published **0.80 share**, declare the published warm peak rounded upward to **102GiB**, and deliberately use **one compile job**, not the measured two. The owner elected to attempt this fixed-share launch and let the overrun guard fail it if it exceeds its charge. The live policy is **104GiB managed / 12GiB free reserve**. The mathematical minimum managed limit remains 103.25GiB, but reserving the entire remaining 17.75GiB would require all 121GiB available, which even an idle machine does not have.

## Register the exact patched installation

Use the recipe's already installed noneditable build at `92e894ef904bfdb5c0cf2f2a541cbd4eec023573`, reporting `0.0.0.dev1+g92e894ef9`. Apply the exact three-file loader patch to **installed package files as well as retained source before registration**. No installation or patch application was performed for this draft. Do not register a generic release, an editable checkout, a custom-engine escape hatch or a source-only patch.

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
capyctl validate config --file deployment.yaml
capyctl validate config --file deployment.yaml --host /home/me/host.yaml
# Resolve the CLI offline-capacity limitation below; pre-warm kernels before the real start:
capyctl deploy model --file deployment.yaml
capyctl inspect deployment inkling-2-mini --effective-config --json
capyctl start deployment inkling-2-mini --wait
```

These approvals write `security.approved_env`. No extra here needs `--approve-option` or `--approve-path`: all are ordinary flags and the bundled MTP head has no external draft path. A patched registered installation is executable code, not an extra path approval. Keep `--drift refuse`; re-register intentionally after any package change.

## Every measured argument and variable

“Extra” means unchanged in `engine_config.extra_args` with `accept_extra_args: true`; host option/path approval: **none** for each such row.

| Native argument or environment | Managed treatment |
|---|---|
| `$VIRTUAL_ENV/bin/sglang serve` | Replaced by CapyCTL's protected Python entry in the registered PR environment. Native import/loader compatibility remains a live gate. |
| `--model-path <pinned directory>` | CapyCTL resolves/provisions `model.hf` at the exact public weights revision. |
| `--served-model-name inkling-2-mini` | CapyCTL sets the frozen internal served identity; public route remains `name: inkling-2-mini`. Inspect the actual internal alias rather than assume equality. |
| `--tp 1` | CapyCTL forces one rank (`tp_size=1`) with no multi-GPU topology; matches. Raw aliases are reserved. |
| `--ep 1` | CapyCTL forces `ep_size=1`; matches. Raw aliases are reserved. |
| `--attention-backend fa4` | Extra; no approval. |
| `--dtype bfloat16` | Typed `engine_config.dtype`. FP8 attention weights do not mean FP8 KV. |
| `--page-size 128` | Extra; no approval; supported A26 geometry. |
| `--mem-fraction-static 0.80` | Typed `engine_config.memory.share: 0.80`, numeric value unchanged. Raw share options remain reserved. |
| `--grammar-backend xgrammar` | Extra; no approval. |
| `--enable-multimodal` | Extra; no approval. Does not qualify image/video quality. |
| `--reasoning-parser inkling` | Typed `engine_config.sglang.reasoning_parser`; explicit, not `auto`. |
| `--tool-call-parser inkling2` | Typed `engine_config.sglang.tool_call_parser`; explicit, not `auto`. |
| `--host "$INKLING_BIND"` | CapyCTL forces a private loopback listener; operator-supplied bind is not forwarded. |
| `--port 18120` | CapyCTL allocates its private engine port from host policy, not fixed 18120. |
| `--enable-metrics` | CapyCTL forces true; matches. It additionally forces cache reporting and protected logging/authentication policy. |
| `--speculative-algorithm DSPARK` | Extra; no approval. |
| `--speculative-num-draft-tokens 8` | Extra; no approval. Eight-token block implies gamma 7 in this implementation; no invented gamma flag. |
| No context override (model default 1048576) | **Not preserved**: typed `engine_config.context_length: 262144`. Fixed-share mode requires an explicit context. This is a different configuration, not a new measured maximum. |
| Native default BF16 KV | Explicit typed `engine_config.kv_cache_dtype: bfloat16`; preserves storage. |
| `MAX_JOBS=2` | **Managed deviation:** typed environment `MAX_JOBS=1`, approved by exact name. One job for pre-warm and real starts; do not restore 2 through profile, CLI or shell settings. Native cold/warm startup timings are not reproduced by this change. |
| `SGLANG_OPT_INKLING2_VERIFY_REL_BIAS_KERNEL=1` | `engine_config.env`; approve exact name; allowed, not forced. |
| `SGLANG_OPT_DSV41_DSPARK_MID_FOLD=1` | Same, exact-name approval; allowed, not forced. |
| `SGLANG_OPT_DSV41_DSPARK_PREPARE_INPUTS_ONCE=1` | Same, exact-name approval; allowed, not forced. |
| `SGLANG_OPT_DSV41_DSPARK_SKIP_PREFILLED_INPUTS=1` | Same, exact-name approval; allowed, not forced. |
| `PYTHONDONTWRITEBYTECODE=1` | Reserved; CapyCTL forces 1. Host-context validation refused an attempted approval, so it is deliberately absent from deployment env. |
| `source inkling-env`, `VIRTUAL_ENV`, environment `PATH` and cache directories | Shell sourcing is not expressible. Register the exact interpreter; CapyCTL owns toolchain PATH. Registration pins the permitted XDG, torch, Triton, FlashInfer, CUTE, CUDA and temporary cache paths for both stages. `TORCH_EXTENSIONS_DIR` is reserved and cannot reproduce the native override; record the managed effective/default directory and keep it unchanged between starts. |
| `INKLING_BIND` | Shell-only input for native host flag; unnecessary under the owned listener. |

A26 requires restart-only, BF16 KV/convolution storage, page 128, separate full/SWA pools at ratio 0.1, fixed loops and the bundled DSpark block. Do not add unified-pool, loop/pass/cache overrides or change draft precision to make a fit. This draft leaves native scheduling defaults unstated; compare the resolved running limit with the native log (retained pool evidence has R=48). It disables LMCache, sets explicit activation, 1800s initialization and 2400s request deadline; the host queue deadline must allow 2400s.

CapyCTL forces the protected Python frontend, standard HTTP app, no alternate gRPC/sidecar, no attention DP (`attn_dp_size=1` on this pin), no weight-cache daemon/client and no HTTP socket reuse where available. `SGLANG_RUST_SERVER`, `SGLANG_HTTP_SERVER_APP_PATH`, `SGLANG_GRPC_PORT`, plugin controls and dump/profiler variables are reserved even under approval. None of the four optimization variables above is a dump/debug escape hatch.

The 262144 context is sufficient to *attempt* the published 110k decode and 220k retrieval lengths, not evidence of native pool capacity or equivalent numbers. Both published retrieval rows fail strict completeness (56/60). User requests retain default effort 0.9; readiness deliberately disables effort for its cheap probe. Do not use that probe setting in benchmarks, or claim `enable_thinking:false` changes this template.

## Declared peak, minimum policy and validation

Native warm elected `bench/runs/sg-fp8-dspark-host-a/memory.jsonl` has system-used peak **109369610240B = 101.858387GiB**, derived from host MemTotal minus minimum MemAvailable (21293559808B = 19.83GiB). I round **up to 102GiB = 109521666048B**, adding 152055808B, and declare that as startup beside unchanged share 0.80.

Updated A25 charges only that declaration plus the fixed device allowance **1342177280B**, in cold and Ready: **110863843328B = 103.25GiB**. There is no additional derived request, unified margin, loader or graph placeholder. Measured main+MTP weights total **19518796488B**, below the declaration. A stored measurement cannot silently enlarge this declared charge.

The **smallest exact managed limit** admitting the charge is **103.25GiB (110863843328B)**. The live check instead uses the owner-selected **104GiB managed / 12GiB free reserve**: the 103.25GiB charge plus reserve needs **115.25GiB available**, fitting approximately 118GiB on the idle machine. The 0.75GiB difference between managed limit and charge is admission slack, not permission to exceed the declared charge. A 17.75GiB reserve would require all 121GiB available, so it is not the live policy. Physical capacity remains independently observed; the unused portion of capacity is not a fabricated smaller share basis. Keep the pre-warm step and independent 4GiB watchdog.

Requested source build succeeded; both updated document validations exit 0 with `valid: true`, `resolved_against: null`. Actual host-context CLI command:

```sh
capyctl validate config --file deployment.yaml --host /home/me/updated-inkling-host.yaml --json
```

Observed exit 2, `code: invalid_config`, message:

```text
unsupported_combination at `engine_config.memory.share`: a fixed share requires one physical memory domain with a positive total
```

This is an **offline input gap**, not this charge exceeding the policy. The role schema has no `capacity_bytes` setting. `validate.rs:581-592` has no observed unified total and falls back only to `CheckpointFacts::provisional()`; updated `effective.rs:2268` needs the physical capacity. The CLI already reports unknown checkpoint sizing as provisional and lists remaining checks. It should likewise report physical fit unknown/not checked when capacity cannot be known offline, rather than declare the deployment invalid.

I separately ran the real CPU resolver with **stated 121GiB capacity and 19518796488B weight facts**, this deployment and the synthetic exact-minimum policy. It returned valid, cold/Ready **110863843328B**, margin 0, request/startup **109521666048B**, share 0.80. Reducing the managed limit by **one byte** to 110863843327B returned `fixed share requires a startup charge of 110863843328 bytes, above the managed memory limit`. These are resolver-with-stated-facts results, **not successful CLI host validation or live measurements**. Native installed ServerArgs, actual pool capacities and availability admission remain untested.

## Pre-warm, memory safety and qualification boundary

The published cold-JIT peak was **125977501696B (117.32GiB)**, with minimum available **4685668352B (4.36GiB)** and MAX_JOBS=2; it is not covered by the warm declaration. The retained native supervisor has a 3GiB watcher, not a recorded 95GiB cgroup cap. The managed plan first compiles at **share 0.45, unchanged context 262144 and one compile job**, without claiming that preparation is a measured warm-peak run. It then stops fully and starts this real 0.80/102GiB deployment with **MAX_JOBS=1**, retaining the same engine build and kernel cache directories. The live runbook contains commands and the required cache-identity checks. Do not reduce effort or change the model, dtype, backend, draft block, page geometry or loader patch to get a pre-warm pass.

ADR 0014 A12 excludes reported compiler spans from stored startup measurements. The fixed-share guard compares the resulting peak after a fresh final sample (`coordinator/worker.rs:3149-3185`), not an allocator cap. Record raw cold and warm host/cgroup peaks, compiler spans, the measured peak used by the guard, the guard result and minimum MemAvailable. A warm cache may still miss kernels: preserve that failure rather than silently increase the declaration or change the share.

The computed compilation default near this Ready charge would be two jobs at fully available 121GiB, but the approved explicit **MAX_JOBS=1** wins (`engine_env.rs:46-56,124-129`). It is deliberate for both stages and is different from the published MAX_JOBS=2.

The updated branch fixes missing integrated per-card totals and uses published physical capacity. A role under a tighter cgroup is now refused because SGLang sees host-wide memory. **Do not use a 95GiB role scope**. [INFERENCE] A systemd MemoryMax cap cannot be relied on to bound every GPU/unified allocation; the retained evidence does not establish the exact kernel accounting path. Use the independent **4GiB MemAvailable watchdog**, started before the engine, as a last-resort stop, not a prevention guarantee.

Native pools were F=1181824 full tokens, S=118144 local, M=1060 main state slots and R=48. Target global K/V each18.04GiB, local each9.02GiB; draft global each2.25GiB, local each0.45GiB; convolution2.48GiB plus scratch0.92GiB. The same share need not reproduce these pools with different availability. Record all of them, requested262144 context, BF16 KV/convolution and DSpark gamma7/block8 before requests.

Open live questions: protected PR import/installed patch identity; actual capacities; cold versus warm charge compliance and cache reuse; readiness with probe effort off but user effort unchanged; both chat modes and tools; 1/8-stream speed; long published lengths; full stop/reinitialize cleanup. Published native numbers remain separate, especially after the context and compile-job deviations.
