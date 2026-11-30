# Managed deployment draft — not qualified

I keep `launch.sh`, the installer and loader patch unchanged. This draft targets CapyCTL origin/main `7c0aa39` (0.2.0-rc.1), built from source. ADR 0014 A25 expresses the exact 0.80 share; A26 accounts for loop visits and restricts residency/precision/layout; ADR 0017's amendment adds the protected mapping for the pinned PR's ServerArgs layout. These CPU changes do not qualify FP8 loading or inference.

**Do not launch this draft yet.** Document validation passes, but memory admission fails under the safety policy. Code reading also found a unified-device-total gate that must be fixed and CPU-tested before live qualification. I do not reduce the share, bypass the gate or relax the safety envelope.

## Register the exact patched installation

Use the recipe's already installed noneditable build at `92e894ef904bfdb5c0cf2f2a541cbd4eec023573`, reporting `0.0.0.dev1+g92e894ef9`. Apply the exact three-file loader patch to **installed package files as well as retained source before registration**. No installation or patch application was performed for this draft. Do not register a generic release, an editable checkout, a custom-engine escape hatch or a source-only patch.

```sh
capyctl engine add /home/me/sglang-inkling-pr51926-venv/bin/python3 \
  --name sglang-inkling --deep-park disabled --drift refuse \
  --approve-env MAX_JOBS \
  --approve-env SGLANG_OPT_INKLING2_VERIFY_REL_BIAS_KERNEL \
  --approve-env SGLANG_OPT_DSV41_DSPARK_MID_FOLD \
  --approve-env SGLANG_OPT_DSV41_DSPARK_PREPARE_INPUTS_ONCE \
  --approve-env SGLANG_OPT_DSV41_DSPARK_SKIP_PREFILLED_INPUTS
capyctl validate config --file deployment.yaml
capyctl validate config --file deployment.yaml --host /home/me/host.yaml
# Only after the memory and unified-launch preconditions have been resolved:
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
| `MAX_JOBS=2` | `engine_config.env`; allowed only with `--approve-env MAX_JOBS`; not forced. |
| `SGLANG_OPT_INKLING2_VERIFY_REL_BIAS_KERNEL=1` | `engine_config.env`; approve exact name; allowed, not forced. |
| `SGLANG_OPT_DSV41_DSPARK_MID_FOLD=1` | Same, exact-name approval; allowed, not forced. |
| `SGLANG_OPT_DSV41_DSPARK_PREPARE_INPUTS_ONCE=1` | Same, exact-name approval; allowed, not forced. |
| `SGLANG_OPT_DSV41_DSPARK_SKIP_PREFILLED_INPUTS=1` | Same, exact-name approval; allowed, not forced. |
| `PYTHONDONTWRITEBYTECODE=1` | Reserved; CapyCTL forces 1. Host-context validation refused an attempted approval, so it is deliberately absent from deployment env. |
| `source inkling-env`, `VIRTUAL_ENV`, environment `PATH` | Shell sourcing is not expressible in a deployment. Register the exact interpreter; CapyCTL constructs its closed toolchain environment. Audit the sourced file for additional required variables on the GB10; never assume shell inheritance. |
| `INKLING_BIND` | Shell-only input for native host flag; unnecessary under the owned listener. |

A26 requires restart-only, BF16 KV/convolution storage, page 128, separate full/SWA pools at ratio 0.1, fixed loops and the bundled DSpark block. Do not add unified-pool, loop/pass/cache overrides or change draft precision to make a fit. This draft leaves native scheduling defaults unstated; compare the resolved running limit with the native log (retained pool evidence has R=48). It disables LMCache, sets explicit activation, 1800s initialization and 2400s request deadline; the host queue deadline must allow 2400s.

CapyCTL forces the protected Python frontend, standard HTTP app, no alternate gRPC/sidecar, no attention DP (`attn_dp_size=1` on this pin), no weight-cache daemon/client and no HTTP socket reuse where available. `SGLANG_RUST_SERVER`, `SGLANG_HTTP_SERVER_APP_PATH`, `SGLANG_GRPC_PORT`, plugin controls and dump/profiler variables are reserved even under approval. None of the four optimization variables above is a dump/debug escape hatch.

The 262144 context is sufficient to *attempt* the published 110k decode and 220k retrieval lengths, not evidence of native pool capacity or equivalent numbers. Both published retrieval rows fail strict completeness (56/60). User requests retain default effort 0.9; readiness deliberately disables effort for its cheap probe. Do not use that probe setting in benchmarks, or claim `enable_thinking:false` changes this template.

## Validation and charge versus native memory

Requested source build succeeded. Final document-only validation: exit 0, `valid: true`, `resolved_against: null`. Synthetic 121GiB unified host (101GiB managed + 20GiB reserve): exit 2:

```text
unsupported_combination at engine_config.memory.share:
fixed share requires a startup charge of 115212497716 bytes, above the managed memory limit; lower memory.share or raise the managed limit
```

A separate **render-only** 110GiB managed / 11GiB reserve fixture resolves, but violates the live reserve rule and must never be launched: context 262144, explicit parsers, share units 8000000000 / total 129922760704. Static-pool ceiling = **103938208564B**; unified margin **8589934592B**; graph placeholder **1342177280B**; device allowance **1342177280B**; communication = 0; cold charge = **115212497716B (107.30GiB)**. It is checkpoint-digest-pending and reports actual native capacity unknown. `kv_cache_bytes` in this preview is an upper bound, not a rendered byte grant or a measured KV pool. The CLI provides no offline frozen native ServerArgs preview; installed-parser resolution remains live work.

[INFERENCE] Retained main-shard bytes 18882995072 plus bundled MTP 635801416 = 19518796488B, below the 26.7GiB margin crossover. Known weights therefore keep the 8GiB unified floor. The 2.25×weights + 8GiB loader branch is 52507226690B, below share+margin+graph, so it adds no further cold charge. Source formulas: `engine_config.rs:154-185,225-233,2230-2241`.

Native elected warm run `bench/runs/sg-fp8-dspark-host-a/memory.jsonl`: minimum available **21293559808B (19.83GiB)**, system-used peak **109369610240B (101.86GiB)**. Native cold-JIT run: minimum available **4685668352B (4.36GiB)**, system-used peak **125977501696B (117.32GiB)**. These are system-wide availability-derived figures, not process/cgroup peaks. Retained `run-sglang.py` launches `Popen` with a 3GiB watcher, **not a recorded 95GiB cgroup cap**; I cannot claim one was enforced by an unrecorded outer supervisor. The cold-JIT start used swap and is not evidence of compliance with swap-disabled 95GiB operation.

The managed charge exceeds sampled warm system use by **5842887476B (5.44GiB)** but is **10765003980B (10.03GiB) below** sampled cold system use. Neither delta isolates engine allocation, and neither authorizes lowering a declared startup peak. Current stricter conditions are not met by the published memory evidence.

| Policy on a 121GiB machine | Original 0.80 share, offline result | Largest host-admitted share; native sizing impact [INFERENCE] |
|---|---|---|
| Actual defaults: 64961380350B managed / 25984552140B reserve (60.5 / 24.2GiB) | Refused: startup charge **84031035144B**, above managed limit | 0.5903187721; policy pool ceiling 53687091195B. SGLang available-memory term is about 73.79% of the original at identical availability. |
| 101GiB managed / 20GiB reserve | Refused: **115212497716B** | 0.7479338842; pool ceiling 97173635060B. Available-memory term about 93.49% of original. |
| 95GiB managed / 26GiB reserve, maintaining the full physical ceiling | Refused: **115212497716B** | 0.6983471074; pool ceiling 90731184124B. Available-memory term about 87.29% of original. |

Refusal wording is the block above with each row's bytes. Boundary candidates passed host validation separately; none replaces the measured-share deployment. Defaults come from `standalone_config.rs:24-25,226,243-244`; a 109.5GiB/12.2GiB role is configured differently, not this version's default. The denominator is policy managed+reserve (`effective.rs:2237-2239`), so defaults supply only about 84.7GiB, not the full physical 121GiB. That is another reason schema admission is not launch admission. Under default policy the host-wide observation can exceed the ceiling.

Native observed pools were full F=1181824, local S=118144, main convolution slots M=1060 and R=48. Target global K/V each 18.04GiB, target local each 9.02GiB; draft global each 2.25GiB, draft local each 0.45GiB; convolution 2.48GiB plus speculative scratch 0.92GiB (ADR 0014 A26 retained-log table). **Do not multiply these token counts by share ratios.** SGLang subtracts weights and other allocations and sizes convolution alongside pools; reduced share may change slots/concurrency and leave insufficient space for the declared context. Exact lower-share context/concurrency costs are unknown until inspected and measured. No currently launchable maximum share is established because the unified gate remains blocked.

## Cgroup and unified-launch preconditions

[INFERENCE, code reading] `effective.rs:976-983` demands per-device totals for fixed shares even on unified memory. Standalone `roles.rs:854-863` supplies an empty unified map; host `native_execution.rs:3583-3590` yields none for integrated devices. Protected launch must be corrected and CPU-tested before any live attempt.

The role observes cgroup-v2-limited capacity (`host_memory.rs:1-16`); its derived policy and fixed-share ceiling can shrink inside a 95GiB scope. SGLang uses host-wide psutil available memory. The protected Python check at `sglang_server_args.py:258-294,536-540` compares **MemAvailable**, not unified MemTotal, to the ceiling. Above-ceiling availability refuses; below-ceiling availability can pass even though physical total is larger. A tighter cgroup is not a proven whole-engine allocation contract; do not weaken admission or create host memory pressure just to pass the check. The earlier per-device-total gate currently prevents reaching it.

Open live questions: protected PR import and installed loader-patch identity; BF16 target/draft KV and convolution allocations; actual capacity at context 262144; readiness with probe effort off but benchmark effort unchanged; stop/reinitialize cleanup; accurate startup charge versus measured engine peak; fixed-share overrun guard; both chat modes and parser/tool behavior; throughput 1/8 streams (published 47.31/134.13 aggregate tokens/s) under the stricter safety envelope. Until these pass, published native numbers are not managed results.
