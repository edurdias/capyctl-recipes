# Managed deployment draft — not qualified

I retain the native launcher unchanged. This draft uses CapyCTL origin/main at `7c0aa39` (0.2.0-rc.1), built from source: the released candidate lacks fixed memory shares. ADR 0014 A25 now expresses the numeric 0.78 share; ADR 0017's amended protected SGLang mapping supports the two ServerArgs layouts. Neither establishes a GB10 launch result.

**Do not launch this draft yet.** Document validation passes, but conservative memory admission fails, and code reading found a unified-device-total launch gate that needs a CPU fix before live qualification. I do not lower the measured share or override admission to make it pass.

## Registration and deployment

Use the already installed, unpatched SGLang 0.5.22 environment. Registration fingerprints it; no install or native inference was performed for this draft.

```sh
capyctl engine add /home/me/sglang-0.5.22-venv/bin/python \
  --name sglang-super --deep-park disabled --drift refuse \
  --allow-remote-code --approve-env MAX_JOBS
capyctl validate config --file deployment.yaml
capyctl validate config --file deployment.yaml --host /home/me/host.yaml
# Only after the memory and unified-launch preconditions have been resolved:
capyctl deploy model --file deployment.yaml
capyctl inspect deployment nemotron-super --effective-config --json
capyctl start deployment nemotron-super --wait
```

No sensitive extra argument needs `--approve-option` or `--approve-path`: the checkpoint path is owned and all the listed extras are ordinary engine options. `--allow-remote-code` is required for the typed remote-code request; it is not an extra-argument approval. `--approve-env MAX_JOBS` writes `security.approved_env`. Never approve a wildcard merely to avoid reviewing environment names. Download/provisioning and pinned-file verification still need live qualification.

## Complete launch accounting

The recipe has **no launch.sh**: its measured-command source is `launch.json` / `launch.py`; the comparison's measured argv is in `results/b-safe-full/run.json`. I read those rather than invent a shell launcher. “Extra” below means passed unchanged under `accept_extra_args: true`; host option/path approval: **none** for every such row.

| Native argument or environment | Managed treatment |
|---|---|
| Python `-B -m sglang.launch_server` | CapyCTL's protected Python entry, not the native module entry; bytecode disabled by CapyCTL. Import/protected wrapper equivalence remains unmeasured. |
| `--model-path <pinned directory>` | CapyCTL provisions/resolves the pinned `model.hf` checkpoint and supplies its path. |
| `--trust-remote-code` | Typed `engine_config.trust_remote_code: true`; registration must allow remote code. |
| `--served-model-name nemotron-super` | CapyCTL sets the internal served identity for the frozen launch; public route is deployment `name: nemotron-super`. Inspect the actual internal alias, not assumed byte-identical. |
| `--host <loopback>` | CapyCTL forces its private loopback listener; same exposure, operator binding is not passed. |
| `--port 8350` | CapyCTL allocates a private endpoint from host policy, not fixed 8350. |
| `--context-length 73728` | Typed `engine_config.context_length: 73728`. **Measured comparison used 114688**, not 73728. |
| `--attention-backend flashinfer` | Extra `--attention-backend flashinfer`; no approval. |
| `--kv-cache-dtype fp8_e4m3` | Typed `engine_config.kv_cache_dtype`. |
| `--mamba-ssm-dtype bfloat16` | Extra; no approval. |
| `--max-running-requests 2` | Typed `engine_config.max_concurrent_requests: 2`. |
| `--chunked-prefill-size 1024` | Typed `engine_config.sglang.chunked_prefill_size`. |
| `--max-prefill-tokens 8192` | Extra; no approval. |
| `--reasoning-parser nemotron_3` | Typed `engine_config.sglang.reasoning_parser`. |
| `--tool-call-parser qwen3_coder` | Typed `engine_config.sglang.tool_call_parser`. |
| `--enable-metrics` | CapyCTL forces true; matches native. Also forces cache reporting and protected request logging/authentication policy. |
| `--speculative-algorithm EAGLE` | Extra; no approval. |
| `--speculative-num-steps 3` | Extra; no approval. |
| `--speculative-eagle-topk 1` | Extra; no approval. |
| `--speculative-num-draft-tokens 4` | Extra; no approval. Native bundled MTP, no external draft path to approve. |
| `--mem-fraction-static 0.78` | Typed `engine_config.memory.share: 0.78`; raw option remains refused. |
| `--max-total-tokens 262144` | Typed `engine_config.sglang.max_total_tokens`. |
| `--max-mamba-cache-size 32` | Extra; no approval. Explicit state pool retained, not replaced by a request-count-derived pool. |
| `MAX_JOBS=2` | `engine_config.env`, host `--approve-env MAX_JOBS`; allowed, not forced. |
| `PYTHONDONTWRITEBYTECODE=1` | Reserved; CapyCTL itself forces 1. Removed from deployment after host-context validation correctly refused an approval. |
| Launcher prepends environment bin to `PATH` | PATH is owned/reserved, not a deployment override. Register the exact interpreter; CapyCTL constructs the toolchain PATH. Check compilation tools in live startup. |
| Native 95GiB systemd scope, swap disabled, 90GiB plan, availability watcher | Operator safeguards, **not expressible as this deployment's engine arguments**. A role-level cgroup is not equivalent to an engine-only scope. See memory gate below. |

The deployment additionally disables LMCache, requires explicit activation and restart-only residency, and sets 1800s initialization / 2400s request deadline. The role's queue deadline must be at least 2400s. It does not silently enable parking or alter thinking for user requests. CapyCTL may use its own cheap readiness probe; benchmark requests must retain default thinking.

## CPU validation and memory finding

Build: requested `cargo build -p capyctl-cli -j 4` succeeded. Final `validate config --file deployment.yaml --format json`: exit 0, `valid: true`, `resolved_against: null`. Host-context validation with a synthetic 121GiB unified policy (101GiB managed + 20GiB reserve) exits 2:

```text
unsupported_combination at engine_config.memory.share:
fixed share requires a startup charge of 112614042502 bytes, above the managed memory limit; lower memory.share or raise the managed limit
```

A deliberately **render-only, unsafe-for-this-runbook** policy (110GiB managed + 11GiB reserve) resolves successfully: context 73728; explicit parsers; share units 7800000000 / total 129922760704; static-pool ceiling 101339753350 bytes; margin 8589934592; graph placeholder 1342177280; device allowance 1342177280; cold charge 112614042502 bytes (104.88GiB). These are **checkpoint-digest-pending** values, not a full model inspection. The CLI has no offline frozen native ServerArgs preview; validation exposes effective context/memory/parsers, not the final installed SGLang parser result. Actual rendered/protected arguments must be inspected live after the blockers are fixed.

Retained native `memory.json` peaks at **94572367872 bytes (88.08GiB) system-wide used memory**, not process RSS; minimum available 33.61GiB. The comparison says that completed run used a **100GiB cap**. The later hard-freeze phase has no recovered peak and is not covered by those numbers. The packaged launcher's stricter 95GiB cap was not measured. The preliminary managed charge exceeds that sampled system peak by 18041674630 bytes (16.80GiB), but this is not an allocation-equivalence comparison.

**After checkpoint inspection the problem is larger.** [INFERENCE] The audited weight-file total is 75010188240 bytes. `engine_config.rs:225-233` makes the unified margin `max(8GiB, floor(weights/100)*15 + 4GiB)` = 15546495526 bytes. Share ceiling + that margin = 116886248876 bytes; plus graph placeholder = 118228426156. The loader placeholder is `floor(weights*9/4) + 8GiB` = **177362858132** bytes, so it dominates; add the device allowance 1342177280 for a **178705035412-byte (166.43GiB)** cold charge. Communication allowance is zero for this one-rank setup; no external-drafter allowance applies. This inferred charge exceeds the sampled native system peak by **84132667540 bytes (78.35GiB)**. A first managed measurement could replace a placeholder only after admission; I do not manufacture one or declare a lower startup peak from unrelated system-wide samples.

On a 121GiB machine, current defaults are **60.5GiB managed / 24.2GiB free reserve**, rounded down in bytes (`standalone_config.rs:24-25,226,243-244`), not 109.5/12.2. A previously configured role can retain different values; inspect its effective configuration. Default policy's fixed-share ceiling is only their sum, about 84.7GiB (`effective.rs:2237-2239`), not the full machine total.

| Offline policy | Measured-share result before checkpoint inspection | Largest schema/host-admitted share before inspection |
|---|---|---|
| Defaults: 64961380350B managed + 25984552140B reserve | Refused: startup charge **82212116495B**, above managed limit | 0.5903187721; pool ceiling 53687091195B |
| 101GiB managed + 20GiB reserve | Refused: **112614042502B** | 0.7479338842; pool ceiling 97173635060B |
| 95GiB managed + 26GiB reserve (preserves 121GiB total) | Refused: **112614042502B** | 0.6983471074; pool ceiling 90731184124B |

Every refusal uses the same text above with the row's charge. Boundary candidates were validated separately, never substituted into this deployment. [INFERENCE] **With the default loader placeholder and the known weight facts, no share fits any of these policies**: the 166.43GiB loader floor is independent of share. An explicitly declared startup can replace that placeholder, subject to the steady-request floor described below. Lowering share does not resize the explicitly fixed 262144-token / 32-state pools, so it cannot be translated into a proportional context/concurrency loss: it could simply prevent startup. No lower-share capacity or speed was measured.

## Unified memory / cgroup precondition

[INFERENCE, code reading] `effective.rs:976-983` requires observed per-device totals for every selected fixed-share GPU; standalone `roles.rs:854-863` supplies no per-card totals for unified memory, and host `native_execution.rs:3583-3590` also yields none for an integrated GPU. This must be fixed and CPU-tested before any live step; this draft does not bypass it.

CapyCTL's host observer is cgroup-v2 aware (`host_memory.rs:1-16`). The policy sum is the fixed-share ceiling; under a 95GiB role cgroup the observation and derived policy shrink. SGLang still sees host-wide psutil availability. `sglang_server_args.py:258-294,536-540` compares **MemAvailable**, not unified MemTotal, with that ceiling. If available exceeds the ceiling it refuses `fixed_share_total_exceeds_ceiling`; otherwise it can pass despite a larger physical total. A tighter cgroup is therefore neither an automatic safe pool bound nor an unconditional Python refusal. The per-device-total gate currently precedes this. Do not assume a container fixes admission or sizing.

## Live questions

Can the unchanged share and bounded pools be admitted and started under an honest 95GiB cap while retaining 20GiB at the planned peak? Can startup accounting be qualified without replacing a conservative placeholder with incomparable system-used memory? Does the unified fixed-share gate and cgroup contract work end to end? Do logs retain exactly 262144 tokens, 32 BF16 states, FP8 KV, MTP settings and 73728 context? Do protected imports, readiness, both chat modes and tools work? Does the fixed-share overrun guard remain quiet? Are c1/c8 and permitted long requests comparable after the context change?

I do not reuse the published 114688-context numbers as managed measurements. Keep retrieval input at or below **64000**; 65536 is a separate decode-speed point, not a new retrieval qualification. Never run the frozen 96k/111k probes or the historical 110k speed request through this lower-context deployment.

## Declared startup was checked, not overlooked

A25 explicitly permits `memory.startup` alongside `memory.share` (`ADR 0014:1841-1845`); only request, KV byte grants and explicit resources conflict. `engine_config.rs:971-988` returns a declared startup **instead of** the loader placeholder, but refuses a value below `memory.request_bytes`. The fixed-share cold charge is `max(startup, request) + device allowance + communication` (`engine_config.rs:2230-2241`), not startup plus share.

I validated a separate candidate with `memory: {share: 0.78, startup: 94572367872B}`. That exact value is the maximum `used_bytes` in retained `results/b-safe-full/memory.json`; it is a sampled system-wide peak, not isolated engine memory. Both 101/20 and render-only 110/11 host validations exit 2: `unsupported_combination at engine_config.memory.startup: the startup peak cannot be below the steady memory request`. Even the pending request is 109929687942B; after weights it is 116886248876B. The declaration cannot make this unchanged 0.78 share fit. It is therefore not a missing share/startup combination feature.

[INFERENCE] With a separately justified 94572367872B startup declaration and reduced share, the known-facts bound is `(94572367872 - 15546495526) / 129922760704`, rounded down to ten decimal places (about 0.60825). Such a changed-share candidate could avoid the default loader floor under 95/26 or 101/20, but defaults still cannot hold that startup charge. It is not this recipe and its fixed pools may not initialize. I do not replace the measured-share draft with it or claim lower-share capacity.
