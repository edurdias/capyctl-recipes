# Managed deployment draft — not qualified

I retain the native launcher unchanged. This draft was validated with CapyCTL `fix/fixed-share-unified-memory` at `a755da5828e95688ec3f191d8fda06996ce6df77` (0.2.0-rc.1), built from source. Updated ADR 0014 A25 makes a declared peak authoritative for fixed-share charging and corrects unified physical-total handling; ADR 0017 supports the protected SGLang layouts. CPU admission is not a GB10 launch qualification.

I keep the measured share **0.78** and declare **89GiB** startup. This is the published sampled peak rounded upward to a whole GiB, not a new managed measurement. The CPU resolver admits it under **101GiB managed / 20GiB reserve** with stated 121GiB physical capacity. Live qualification still requires the updated binary, no tighter role cgroup, an independent 4GiB watchdog and the checks below.

## Registration and deployment

Use the already installed, unpatched SGLang 0.5.22 environment. Registration fingerprints it; no install or native inference was performed for this draft.

```sh
capyctl engine add /home/me/sglang-0.5.22-venv/bin/python \
  --name sglang-super --deep-park disabled --drift refuse \
  --allow-remote-code --approve-env MAX_JOBS
capyctl validate config --file deployment.yaml
capyctl validate config --file deployment.yaml --host /home/me/host.yaml
# Resolve the CLI offline-capacity limitation below before treating --host as a fit check:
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
| Native 95GiB systemd scope, swap disabled, 90GiB plan, availability watcher | Not a deployment argument. The managed qualification instead uses 101GiB admission / 20GiB reserve and an independent 4GiB watchdog. A tighter role cgroup is refused by updated A25; do not wrap this role in a 95GiB scope. |

The deployment additionally disables LMCache, requires explicit activation and restart-only residency, and sets 1800s initialization / 2400s request deadline. The role's queue deadline must be at least 2400s. It does not silently enable parking or alter thinking for user requests. CapyCTL may use its own cheap readiness probe; benchmark requests must retain default thinking.

## Declared peak, charge and CPU validation

Retained `comparisons/nemotron-3.5-super-vl-drafters-gb10/results/b-safe-full/memory.json` has maximum `used_bytes` **94572367872B**, or 88.077381GiB. I round **up to the next whole GiB: 89GiB = 95563022336B**, adding 990654464B. This is sampled system-wide memory use, not isolated process memory. The completed native comparison used a 100GiB cap; the later frozen phase has no recovered peak and is not covered by the completed run. The packaged 95GiB safeguard was not measured.

Updated ADR 0014 A25 charges `startup + 1.25GiB` in both cold and Ready, with no derived request, unified margin, loader or graph placeholder. Thus this draft charges **96905199616B = 90.25GiB**. It fits 101GiB managed; the 20GiB reserve requires at least **110.25GiB available at admission**. Physical share basis remains the stated 121GiB capacity, not managed+reserve or free memory at startup. Measured weights 75010188240B are below the declaration. The unchanged numeric share does not guarantee identical native pool allocation at another startup.

The requested build from branch `fix/fixed-share-unified-memory` succeeded. Both final document validations exit 0: `valid: true`, `resolved_against: null`.

The actual CLI host-context command remains blocked by an **offline-capacity input gap**, not by excessive charge:

```sh
capyctl validate config --file deployment.yaml --host /home/me/updated-nemotron-host.yaml --json
```

Observed exit 2, `code: invalid_config`:

```text
unsupported_combination at `engine_config.memory.share`: a fixed share requires one physical memory domain with a positive total
```

The host document cannot declare an observed physical capacity (`capacity_bytes` is not a legal role setting). `crates/capyctl-cli/src/validate.rs:581-592` resolves without observations, then uses `CheckpointFacts::provisional()` for unknown checkpoint sizing; neither supplies the new unified total. Updated `effective.rs:2268` requires that observation. The CLI already labels unknown checkpoint sizing `provisional` and lists unchecked work; missing physical capacity should similarly mean **fit unknown / not checked**, not an invalid deployment. No invented host field or local-machine substitution is used here.

I separately ran the real configuration resolver against this deployment and the synthetic 101/20 policy, supplying **stated facts**: physical capacity 121GiB and measured weight-file bytes 75010188240. It returned valid with both cold and Ready **96905199616B**, margin 0, request/startup **95563022336B** and share **0.78**. This is **CPU resolver admission with explicit facts**, not successful CLI host validation or live observation. The harness and JSON receipt are retained with the qualification runbook. Final installed SGLang ServerArgs still require a live protected launch; the CLI offers no offline native argument render.

## Unified memory and live checks

The updated branch no longer requires a fabricated per-card total for an integrated device. A25 now uses published physical capacity, bounded by an effective cgroup-v2 limit. Because SGLang's integrated profiler reads host-wide memory, **a tighter role cgroup is explicitly refused** with `fixed_share_total_exceeds_ceiling`, even if current host availability is low. Do not use the old 95GiB role scope, a container cap or a fabricated physical total to pass this check.

The live plan uses 101GiB managed / 20GiB reserve, one engine at a time, `MAX_JOBS=2` as in this native recipe, and a watchdog started independently before activation that stops only this deployment below 4GiB MemAvailable. [INFERENCE] A systemd MemoryMax cap cannot be relied on to bound every GPU allocation on unified memory; the retained freeze despite a scope is not proof of the exact kernel accounting path. Admission and a watchdog are not hard-freeze prevention guarantees.

Record cold and warm host/cgroup peaks separately from CapyCTL's compiler-excluded peak, minimum MemAvailable, the fixed-share overrun guard, readiness, both chat modes, tools and cleanup. Require the logged pool 262144 tokens, 32 BF16 states, FP8 KV, two request slots, MTP options and 73728 context to match the table. Do not silently enlarge the declaration if the guard fails.

I do not reuse published 114688-context numbers as managed results. Keep retrieval input at or below **64000**; 65536 is a separate permitted decode-speed point. Do not send the frozen 96k/111k retrieval probes or historical 110k speed request through this lower-context deployment.
