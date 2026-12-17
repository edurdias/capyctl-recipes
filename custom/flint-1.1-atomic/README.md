# Flint 1.1 on Atomic Engine 0.1.66 (custom engine), 8, 12 and 16 GB cards, one stream

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (Keystone card limit 14.7 GiB), 61 GiB RAM, Intel Core i9-14900HX, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | [Atomic Engine](https://github.com/AtomicBot-ai/Atomic-Engine) `0.1.66`, tag `atomic-v0.1.66-r5`: `strata-poly` built by the project's setup from that tag, behind its OpenAI-compatible server, run as a Keystone custom engine |
| Model | [`unsloth/flint-v1.1-GGUF`](https://huggingface.co/unsloth/flint-v1.1-GGUF) at `3a53d35c54c9cc25c24d535df4d262e10ab04b33`: `flint-v1.1-UD-IQ3_XXS.gguf` (13.58 GiB), and `flint-v1.1-UD-Q3_K_XL.gguf` (17.27 GiB) for the `q3` variants |
| Keystone | `0.2.3`, `keystone start standalone` |
| Measured | 2026-12-09 |

[Flint 1.1](https://huggingface.co/RecursiveSI/flint-v1.1) is a 39.8B mixture-of-experts
model for coding agents with about 2.5B parameters active per token. Atomic Engine keeps the
experts that do not fit the card in host RAM and caches the most used ones in VRAM, so one
checkpoint serves an 8, 12 or 16 GB card. In the
[engine comparison](../../comparisons/flint-1.1-engines-small-cards/) it is the fastest
single-stream option at 8 and 12 GB (about 2.3× llama.cpp at 8 GB, with a larger
checkpoint) and 6% ahead of llama.cpp on the same checkpoint at 16 GB, where llama.cpp with
the smaller `UD-IQ1_M` is as fast or faster. It serves one request at a time; for concurrent users on a 16 GB card use the
[llama.cpp 8×16k recipe](../../llamacpp/flint-1.1-iq1m-16gib-8x16k/).

Keystone has no built-in Atomic Engine integration. It runs here as a
[custom engine](../basal-2.0-4.5b-gb10/): a manifest states the command, and Keystone keeps
the process, its memory accounting, the readiness check and the API key.

| Manifest | Card | Checkpoint | Reserved GPU / RAM |
|---|---|---|---|
| [deployment-8gib.yaml](deployment-8gib.yaml) | 8 GB | `UD-IQ3_XXS` | 7 GiB / 14 GiB |
| [deployment-12gib.yaml](deployment-12gib.yaml) | 12 GB | `UD-IQ3_XXS` | 11 GiB / 10 GiB |
| [deployment-16gib.yaml](deployment-16gib.yaml) | 16 GB | `UD-IQ3_XXS` | 14,746 MiB / 6 GiB |
| [deployment-q3-8gib.yaml](deployment-q3-8gib.yaml) | 8 GB | `UD-Q3_K_XL` | 7 GiB / 18 GiB |
| [deployment-q3-12gib.yaml](deployment-q3-12gib.yaml) | 12 GB | `UD-Q3_K_XL` | 11 GiB / 14 GiB |
| [deployment-q3-16gib.yaml](deployment-q3-16gib.yaml) | 16 GB | `UD-Q3_K_XL` | 14,746 MiB / 10 GiB |

Use the `UD-IQ3_XXS` manifests unless you have a reason to prefer the larger checkpoint: the
`q3` variants were 20 to 25% slower on varied prompts (5 to 29% across the context sweep,
measured under CPU load) and did not score higher here ([Accuracy](#accuracy)).

## Run it

Install Atomic Engine at the release tag, with the Python packages its server needs. The
paths below are examples; any location works.

```bash
git clone --depth 1 --branch atomic-v0.1.66-r5 https://github.com/AtomicBot-ai/Atomic-Engine.git /opt/atomic-engine/src
python3 -m venv /opt/atomic-engine/venv
/opt/atomic-engine/venv/bin/pip install -r /opt/atomic-engine/src/terminal/requirements.txt
# strata-poly: the release's linux-x86_64-cuda13 archive, unpacked into /opt/atomic-engine,
# or the binary the project's setup builds (terminal/engine-poly/strata-poly).
```

Edit the four paths in [manifest.yaml](manifest.yaml) (`ATOMIC_ENGINE_DIR`,
`ATOMIC_ENGINE_EXE`, `ATOMIC_PYTHON`, `ATOMIC_CUDA_LIBS`), then register the engine and
deploy:

```bash
keystone engine add --custom keystone-atomic-serve --name atomic --manifest manifest.yaml \
  --approve-env ATOMIC_VRAM_CAP_MIB --yes
keystone deploy model --file deployment-8gib.yaml
keystone start deployment flint-1.1-atomic-8gib --wait
```

The manifest pins the GGUF, so no manual download is needed: the host downloads and verifies
it into its model store on the first start. `keystone start deployment --wait` waits at most
900 s for that download; if it takes longer, the command exits with `model_source_pending`
while the download continues, and running it again resumes the wait.

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
# The key goes to curl on stdin (-H @-), so it never appears in the process arguments.
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"flint-1.1-atomic-8gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":1024,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

### What the launcher does

[keystone-atomic-serve](keystone-atomic-serve) is the program Keystone starts. It finds the
GGUF in the deployment's model directory, extracts the tokenizer from it once (cached under
`~/.cache/keystone-atomic/v2`, published with one rename so a partial extraction is never used), writes the server's run config and replaces itself with Atomic
Engine's server on the port Keystone gave it, with the per-launch key Keystone made. The key travels in the `STRATA_API_KEY` environment
variable, not in the process arguments, and the launcher exits if it is missing, an
unfilled placeholder or `none` (which the server would read as "no key").

The engine counts which experts a workload uses, keeps the most used ones in VRAM, and
saves the counts when it stops. The launcher keeps one such file per deployment name in the
same cache directory. The measurements below were taken when the launcher still kept one file
per checkpoint, so runs after the first started with counts saved by earlier runs; a
deployment's first session may be slower than these figures. That effect was not measured.

Atomic Engine fills the card's free VRAM but for a reserve. To keep it inside the
deployment's reservation, each manifest sets `engine_config.env.ATOMIC_VRAM_CAP_MIB` to
`resources.gpu` in MiB, and the launcher passes the engine
`--vram-reserve-mib <free VRAM at launch − cap + 512>`. The 512 MiB margin covers buffers
the engine takes after load; without it the engine went 200 to 350 MiB over the cap in an
earlier pass that is not kept in `bench/`. The
manifest also passes `--kv-whole` (attention caches allocated for the whole context at load)
and `--prompt-batch 2048`.

## Measured through Keystone 0.2.3

`shardiolabs-bench` 0.3.1, `temperature: 0`: 3 runs a context point with 128 output tokens, then
3 rounds of one stream on the benchmark's varied prompts with 512 output tokens. The 8 and
12 GB tiers ran under an external `cudaMalloc` pin that left 7.05 GiB and 11.28 GiB of the
card free.

| | 8 GB, `UD-IQ3_XXS` | 12 GB, `UD-IQ3_XXS` | 16 GB, `UD-IQ3_XXS` |
|---|---|---|---|
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt (tokens/s) | **114 / 117 / 109 / 107 / 95.9** | **160 / 164 / 152 / 141 / 127** | **176 / 177 / 168 / 154 / 137** |
| Decode, varied prompts, one stream (tokens/s) | 89.9 | 111 | 145 |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k (tokens/s) | 845 / 1,924 / 3,446 / 3,954 / 3,859 | 1,294 / 2,553 / 3,834 / 4,082 / 3,839 | 2,068 / 4,436 / 4,919 / 4,832 / 4,312 |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k (s) | 0.61 / 1.05 / 2.32 / 4.04 / 7.81 | 0.39 / 0.79 / 2.09 / 3.92 / 7.86 | 0.25 / 0.45 / 1.62 / 3.31 / 6.99 |
| Ready time, first start / later starts (s) | 21.2 / 4.9 | 19.1 / 5.4 | 18.5 / 5.4 |
| Peak GPU memory (`strata-poly`) | 7,014 MiB (6.85 GiB) | 11,116 MiB (10.86 GiB) | 14,608 MiB (14.27 GiB) |
| Engine host RAM (resident) | 10.6 GiB | 6.1 GiB | 3.3 GiB |

| | 8 GB, `UD-Q3_K_XL` | 12 GB, `UD-Q3_K_XL` | 16 GB, `UD-Q3_K_XL` |
|---|---|---|---|
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt (tokens/s) | 89.4 / 89.6 / 87.4 / 81.9 / 71.1 | 114 / 120 / 116 / 114 / 100 | 168 / 144 / 140 / 136 / 119 |
| Decode, varied prompts, one stream (tokens/s) | 71.6 | 84.5 | 111 |
| Prompt processing at 30k (tokens/s) | 3,745 | 3,901 | 4,012 |
| Time to first token at 30k (s) | 8.06 | 7.75 | 7.53 |
| Peak GPU memory (`strata-poly`) | 7,026 MiB | 11,258 MiB | 14,732 MiB |

Full output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) ·
[bench/data.csv](bench/data.csv) · [bench/results/](bench/results/). The ready times, the
engine's resident host RAM, the free memory left by the pin and the load average quoted
below were read from `keystone`, `ps`, `nvidia-smi` and `uptime` during the runs and are not
in those files.

![Context decode speed](bench/charts/context-decode_tps.png)

Read these numbers with the following in mind:

- **The context-sweep prompts are repeated filler sentences**, and Atomic Engine guesses
  repeated token runs ahead, so the sweep rows are higher than the varied-prompt row. The
  varied-prompt row is the fairer figure for chat and coding traffic.
- **CPU load.** The experts outside VRAM run on the CPU, so the 8 and 12 GB tiers depend on
  it. The `UD-IQ3_XXS` runs had the machine to themselves. During the `UD-Q3_K_XL` runs another
  job on the machine held the one-minute load average between 10 and 19; expect those rows to be
  somewhat low.
- **One request at a time.** The server queues concurrent requests. With 4 batch slots,
  launched directly rather than through Keystone, the engine reached 210 tokens/s aggregate at
  4 streams on a 16 GB card (a first pass with no raw record); the llama.cpp recipe, with a
  smaller checkpoint, reaches 347 at 4 and 495 at 8.
- The 8 and 12 GB figures come from a 16 GB card with part of its memory pinned, not from
  8 and 12 GB cards.

## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/).

| Manifest | Thinking | Tool call | JSON schema | Cached prompt tokens, turn 2 | Retrieval | Raw |
|---|---|---|---|---|---|---|
| [deployment-8gib.yaml](deployment-8gib.yaml) | always on, pass | pass | pass | 99.2% | pass at 24,734 tokens (TTFT 6.1 s) | [JSON](bench/contract/deployment-8gib.json) |
| [deployment-12gib.yaml](deployment-12gib.yaml) | always on, pass | pass | pass | 99.2% | pass at 24,734 tokens (TTFT 6.7 s) | [JSON](bench/contract/deployment-12gib.json) |
| [deployment-16gib.yaml](deployment-16gib.yaml) | always on, pass | pass | pass | 99.2% | pass at 24,734 tokens (TTFT 6.6 s) | [JSON](bench/contract/deployment-16gib.json) |
| [deployment-q3-8gib.yaml](deployment-q3-8gib.yaml) | always on, pass | pass | pass | 99.2% | pass at 24,734 tokens (TTFT 6.1 s) | [JSON](bench/contract/deployment-q3-8gib.json) |
| [deployment-q3-12gib.yaml](deployment-q3-12gib.yaml) | always on, pass | pass | pass | 99.2% | pass at 24,734 tokens (TTFT 6.2 s) | [JSON](bench/contract/deployment-q3-12gib.json) |
| [deployment-q3-16gib.yaml](deployment-q3-16gib.yaml) | always on, pass | pass | pass | 99.2% | pass at 24,734 tokens (TTFT 6.4 s) | [JSON](bench/contract/deployment-q3-16gib.json) |

- **Tool calling:** the server applies the checkpoint's chat template. A `get_weather` call
  returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** thinking arrives in `reasoning_content`; `content` holds only the
  answer.
- **Thinking cannot be turned off.** The runs in the table use the verifier's `always_on`
  mode, which sends no switch. In separate runs, neither
  `chat_template_kwargs: {"enable_thinking": false}` (direct launch) nor
  `reasoning_effort: "none"` (16 GB manifest, through Keystone) emptied `reasoning_content`
  ([raw](../../comparisons/flint-1.1-engines-small-cards/bench/contract/thinking-off/)).
  Leave room for thinking in `max_tokens`.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on. The table shows the share of prompt tokens served from cache on
  turn 2 of a conversation with a 2k-token shared prefix.
- A custom engine has no deep parking and no LMCache in Keystone, and a deployment cannot add
  engine options: they are fixed in the manifest.

## Sampling

The manifests set no sampler options. Flint 1.1's model card recommends `temperature: 1.0`,
`top_p: 0.95`, `top_k: 20` and an output budget of at least 32,768 tokens for hard problems,
including reasoning. The measurements on this page use `temperature: 0`.

## Accuracy

Through Keystone 0.2.3 with the repo's
[chat comparison scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py)
and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/),
`temperature: 0`:

| Checkpoint | Tier run | GSM8K (4,096-token cap) | Tool calls (2,048-token cap) | Raw |
|---|---|---|---|---|
| `UD-IQ3_XXS` | 8 GB | **242/250 (96.8%)**, 0 truncated, 0 errors | **29/30** | [GSM8K](bench/accuracy/gsm8k-ud-iq3_xxs.json) · [tools](bench/accuracy/tools-ud-iq3_xxs.json) |
| `UD-Q3_K_XL` | 16 GB (GSM8K), 8 GB (tools) | 239/250 (95.6%), 0 truncated, 0 errors | 29/30 | [GSM8K](bench/accuracy/gsm8k-ud-q3_k_xl.json) · [tools](bench/accuracy/tools-ud-q3_k_xl.json) |

- The tool case both miss is `schedule_meeting`, which ends without a call.
- Three questions out of 250 is within what one run can show: these runs do not rank the two
  checkpoints. An earlier `UD-Q3_K_XL` GSM8K run on the 8 GB tier scored 236 of 248 answered;
  two requests failed because the deployment's first start was refused for lack of free host
  RAM (`insufficient_memory`, 18 GiB needed) while another job held it. It is not used here
  and its file is not kept.
