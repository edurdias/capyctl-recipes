# Qwen3.8-27B NVFP4 on SGLang 0.5.21 with DFlash2 drafts, one GB10

| | |
|---|---|
| Hardware | 1x NVIDIA GB10 (DGX Spark class), compute capability 12.1, 128 GB unified memory, aarch64 |
| System | Ubuntu 24.04, NVIDIA driver 580.173.02, CUDA 13.0 toolkit in `/usr/local/cuda` |
| Engine | SGLang 0.5.21 in a venv (torch 2.13.0+cu130, FlashInfer 0.6.18, sglang-kernel 0.4.7) |
| Model | [`nvidia/Qwen3.8-27B-NVFP4`](https://huggingface.co/nvidia/Qwen3.8-27B-NVFP4) at `482ca0f3832238542f8f5295dde86b5f22711d80`, NVFP4 with FP8 layers, 21.9 GB |
| Drafter | [`z-lab/Qwen3.8-27B-DFlash2`](https://huggingface.co/z-lab/Qwen3.8-27B-DFlash2) at `50307d4c4cde6860d4eee73e2547cd786fe8e8a4`, 3.8 GB |
| Keystone | `main` at `1f2cfc7` (prints `keystone 0.1.1`), release build; `keystone start standalone --set host.resource_policy.memory.system.managed_limit=80%` |
| Measured | 2026-10-04 |

This recipe needs Keystone newer than the 0.1.1 release (`main` at `1f2cfc7`
or later, until the next release). It uses changes made after 0.1.1:
`keystone engine add --approve-option/--approve-path`; `memory.kv_cache` as
SGLang's real KV pool, with Keystone sizing SGLang's recurrent state for the
running requests of this hybrid model; a settable standalone memory limit;
SGLang's CUDA graphs on by default; and, on that build, speculative SGLang
deployments restarting instead of parking (Keystone 0.1.3 parks them: see
[Parking](#parking)). The deployment file itself validates with
0.1.1, which is what this repository's check runs.

The checkpoint, the drafter and the measuring method are the same as in the
[TensorFold recipe](../../tensorfold/qwen3.8-27b-nvfp4-gb10/) and the
[vLLM recipe](../../vllm/qwen3.8-27b-nvfp4-gb10/) for this model. The
deployment names SGLang's `modelopt` quantization and an FP8 KV cache; the
drafter runs unquantized (`--speculative-draft-model-quantization unquant`).

### Which Qwen3.8-27B SGLang recipe

Three SGLang recipes serve this checkpoint; the comparison
[comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/)
(run 3, the sweet spot) measured them side by side:

| Workload | Recipe | Request |
|---|---|---|
| 1 to 4 users, short prompts, least memory | this recipe: DFlash2, 8 running, 32,768-token context | 65 GiB |
| up to about 12 users, long prompts beside running ones | [sglang/qwen3.8-27b-nvfp4-dflash2-mix-gb10](../qwen3.8-27b-nvfp4-dflash2-mix-gb10/): DFlash2, mixed chunks, 12 running, 262,144-token context | 75 GiB |
| 16 to 22 users | [sglang/qwen3.8-27b-nvfp4-mtp-eagle-gb10](../qwen3.8-27b-nvfp4-mtp-eagle-gb10/): MTP drafts (EAGLE), 22 running | 84 GiB |

Without mixed chunked prefill, a long prompt stalls this recipe's running
streams for about 56 s.

### Memory

The deployment runs up to 8 requests together (`max_concurrent_requests: 8`)
with a 16 GiB FP8 KV pool (`memory.kv_cache: 16GiB`, which Keystone passes as
SGLang's `--max-total-tokens`). Beside the weights, the drafter and the KV
pool, SGLang keeps recurrent state (float32, the model's own) for every
running request of this hybrid model. With an explicit `memory.request`,
Keystone refuses a request that cannot hold that state before anything starts,
and names the request it needs; 48 GiB is not enough for 8 requests, so the
file asks for 65 GiB.

Keystone charges the start 68.8 GiB, more than a standalone's default managed
limit (50 % of memory, 60.8 GiB on a GB10). With the default, the start is
refused:

```text
error [insufficient_resources]: capacity_blocked: Capacity is unavailable: host host-a needs 68.8 GiB of unified memory, 60.8 GiB free of its 60.8 GiB limit; wait, stop another deployment, or start with --evict
```

Raise the limit when you start Keystone, with the flag:

```bash
keystone start standalone --set host.resource_policy.memory.system.managed_limit=80%
```

or the same setting as `KEYSTONE_SET__HOST__RESOURCE_POLICY__MEMORY__SYSTEM__MANAGED_LIMIT=80%`,
or in the standalone document:

```yaml
host:
  resource_policy:
    memory:
      system:
        managed_limit: 80%
```

80 % is 97.4 GiB on a GB10. Fewer running requests need less memory.

### Parking

With Keystone 0.1.3 a speculative SGLang deployment resolves Keystone's default
residency, `deep`: SGLang's memory saver is on, the weights stay resident while
the deployment is parked, and it parks and wakes. (The build measured above,
`1f2cfc7`, resolved `restart_only` and restarted it instead.) In the comparison's
run 3 (Keystone `52e264c`, 0.1.3 development) this recipe, at a 262,144-token
context, parked in 1.2 s to a measured 34.4 GiB, and a request woke it with its
first token after 2.6 s and a correct answer.

34.4 GiB is above a standalone's default parked limit (a quarter of memory,
about 30 GiB on a GB10), so raise that limit too; the runs used 45 GiB:

```bash
keystone start standalone --set host.resource_policy.memory.system.managed_limit=80% \
  --set host.resource_policy.memory.system.parked_limit=45GiB
```

## Run it

Keystone does not download drafters. Download it into a directory of drafters:

```bash
hf download z-lab/Qwen3.8-27B-DFlash2 \
  --revision 50307d4c4cde6860d4eee73e2547cd786fe8e8a4 \
  --local-dir ~/drafters/Qwen3.8-27B-DFlash2
```

The API key comes from the credentials file the start banner names:

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
```

Register the engine, allow `--speculative-draft-model-path` for drafters inside
that directory, and pin persistent FlashInfer/Triton JIT caches with `MAX_JOBS=4`
to avoid GB10 (SM121) JIT out-of-memory spikes and repeated cold compiles:

```bash
keystone engine add ~/sglang-venv \
  --approve-option=--speculative-draft-model-path --approve-path /home/me/drafters \
  --env FLASHINFER_WORKSPACE_BASE=/home/me/.cache/sglang-sm121/flashinfer \
  --env TRITON_CACHE_DIR=/home/me/.cache/sglang-sm121/triton \
  --env SGLANG_FLASHINFER_LOAD_EXISTING_JIT=1 \
  --env MAX_JOBS=4
```

### GB10 (SM121) startup & NVFP4 kernel tuning (2026-12-18)

A controlled A/B comparison on one GB10 (Keystone 0.5.0, same `nvidia/Qwen3.8-27B-NVFP4`
and `z-lab/Qwen3.8-27B-DFlash2` revisions; full evidence in
[comparisons/qwen3.8-27b-solospec-vs-dflash2-gb10](../../comparisons/qwen3.8-27b-solospec-vs-dflash2-gb10/))
added `--weight-loader-disable-mmap`, `--fp4-gemm-backend flashinfer_cutlass`,
`--prefill-attention-backend flashinfer`, and `--decode-attention-backend triton`
alongside the persistent cache environment above:

| Metric | Baseline SGLang | SM121-tuned SGLang | Delta |
|---|---:|---:|---:|
| Cold startup | 1,285 s | **919 s** | **-28.5% (-366 s)** |
| Warm startup | 270 s | **155 s** | **-42.6% (-115 s)** |
| Think ON `0.5k / 16k / 32k` (`code`) | 36.5 / 33.6 / 32.1 tok/s | 36.4 / 33.5 / 32.0 tok/s | parity |
| Think ON `C4` aggregate | 79.4 tok/s | **82.5 tok/s** | +3.9% |
| Think OFF `0.5k / 16k / 32k` (`code`, `T=1`) | 39.8 / 36.9 / 36.6 tok/s | **48.8 / 40.5 / 36.7 tok/s** | **+22.6% @ 0.5k, +9.8% @ 16k** |
| Chat contract (6 checks) | 6/6 pass (99.5% cache) | 6/6 pass (99.5% cache) | parity |

Original 2026-10-04 engine registration output:

```text
Registered sglang (sglang 0.5.21)

  Executable     /home/me/sglang-0.5.21-venv/bin/python3
  Deep park      enabled
  CUDA           /usr/local/cuda
  Engines file   /home/me/.config/keystone/engines.yaml (revision 9)
  Published      yes
```

The revision is 9 because this ran after the vLLM and TensorFold recipes'
profiles were added and removed.

```bash
keystone deploy model --file deployment.yaml
```

```text
Request identity: 01M4429EV05624SCY504YDQ2ZX (reuse --request-id 01M4429EV05624SCY504YDQ2ZX to recover this command)
Deployment qwen38-27b-sglang created (revision 1)

  Deployment ID       01M4429EVM7E6H2C7PG5WE42VX
  Operation           01M4429EVM26B69YDR46MZ7306
  Checkpoint digest   being measured
the checkpoint digest of qwen38-27b-sglang is being measured; `keystone start deployment qwen38-27b-sglang --wait` waits for it and starts the deployment
```

The first start, under the default limit, was refused as shown above. After
Keystone was restarted with the 80 % limit:

```bash
keystone start deployment qwen38-27b-sglang --wait
```

```text
Request identity: 01M4429XQ3S489YNBZ6G53AW23 (reuse --request-id 01M4429XQ3S489YNBZ6G53AW23 to recover this command)
Started qwen38-27b-sglang: ready

  Ready       1/1
  Hosts       host-a
  Operation   initialize succeeded
```

Qwen3.8 thinks before it answers. Keystone picks the `qwen3` reasoning parser
for this model family (and `qwen3_coder` for tool calls), so SGLang returns
the thinking in `reasoning_content` and the answer in `content`:

```bash
curl -s http://127.0.0.1:8443/v1/chat/completions \
  -H @- -H 'Content-Type: application/json' \
  -d '{"model": "qwen38-27b-sglang", "messages": [{"role": "user", "content": "Name the largest planet in one sentence."}]}' \
 <<< "Authorization: Bearer $KEY" | jq -r '.choices[0].message.content'
```

```text


Jupiter is the largest planet in our solar system.
```

## Measured through Keystone

| | |
|---|---|
| Ready, cold | 252 s (the first start that ran; weights already in the model store and the checkpoint digest measured by the refused start) |
| Ready, warm | 253 s (`start` after `stop` finished; SGLang repeats its full startup, CUDA graph capture included) |
| Time to first token | 0.210 s median (0.134 to 0.231) |
| Decode, one stream | 28.2 tokens/s median (25.2 to 44.4), DFlash2 drafts on |
| Peak memory | 68.9 GiB measured by Keystone, against a 68.8 GiB startup reservation (Keystone's default for the 65 GiB request); `MemAvailable` fell by 68.9 GiB at most |
| Concurrency | up to 8 requests decoded together (`max_concurrent_requests: 8`) |
| Context | 32,768 tokens, declared |

Three streaming chat completions through the Keystone endpoint, one at a time,
`max_tokens: 512`, `temperature: 0.6`, thinking on (the model's default; the
first token counted is the first `reasoning_content` token). The three prompts
are the first three of shardiolabs-bench's prompt set (`explain-tcp`,
`python-lru`, `history-printing`); every request generated all 512 tokens. The
same three requests after the warm start gave 0.211 s and 27.2 tokens/s (24.1
to 40.0): with sampling on, the outputs differ from run to run, and so does
how many drafted tokens are accepted. The 2026-10-02 measurement on SGLang
0.5.20 (33.1 tokens/s) used other prompts, a 48 GiB request and CUDA graphs
off, and is not comparable.

### What the drafter does

The same deployment without `extra_args` (and so without the drafter), on the
same machine, the same three requests:

| | DFlash2 drafts | No drafts |
|---|---|---|
| Decode, one stream | 28.2 tokens/s (25.2 to 44.4) | 12.3 tokens/s (12.3 to 12.3) |
| Time to first token | 0.210 s | 0.177 s |
| Ready, first start of the deployment | 252 s | 242 s |
| Peak memory (Keystone) | 68.9 GiB | 54.1 GiB |

## Benchmark

[`bench/`](bench/) has the shardiolabs-bench results and report
([`report.html`](bench/report.html), [`summary.md`](bench/summary.md),
[`data.csv`](bench/data.csv)). Context sweep 0.5k to 32k tokens, three runs per
point, `max_tokens: 128`; concurrency 1 to 8 streams, five rounds each,
`max_tokens: 512`; `temperature: 0`, thinking on; machine memory in use
(`MemTotal - MemAvailable`) sampled every 0.5 s.

| Context | Time to first token | Decode, one stream | Memory in use, peak |
|---|---|---|---|
| 0.5k | 0.29 s | 61.9 tokens/s | 71.8 GiB |
| 1k | 0.47 s | 31.9 tokens/s | 71.8 GiB |
| 2k | 0.87 s | 30.9 tokens/s | 71.8 GiB |
| 4k | 1.80 s | 34.7 tokens/s | 72.2 GiB |
| 8k | 4.48 s | 29.6 tokens/s | 73.5 GiB |
| 16k | 9.31 s | 33.1 tokens/s | 73.5 GiB |
| 32k | 20.39 s | 24.9 tokens/s | 73.4 GiB |

| Streams | Together | Each | Time to first token |
|---|---|---|---|
| 1 | 32.0 tokens/s | 32.4 tokens/s | 0.21 s |
| 2 | 47.4 tokens/s | 26.3 tokens/s | 0.21 s |
| 3 | 65.5 tokens/s | 23.4 tokens/s | 0.22 s |
| 4 | 81.6 tokens/s | 22.5 tokens/s | 0.23 s |
| 5 | 80.7 tokens/s | 17.1 tokens/s | 0.24 s |
| 6 | 91.8 tokens/s | 16.2 tokens/s | 0.25 s |
| 7 | 109.4 tokens/s | 17.4 tokens/s | 0.27 s |
| 8 | 120.1 tokens/s | 17.2 tokens/s | 0.27 s |

Eight streams decode 3.8 times as many tokens as one.

![Summary](bench/summary/summary-wide.png)

A downloaded copy needs about 21.9 GB in the model store and 3.8 GB for the
drafter; with the download, the first start takes as long as the download plus
the time above.
