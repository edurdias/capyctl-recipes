# Qwen4-35B-A3B UD-IQ4_XS on llama.cpp, 24 GiB (8×16k C8)

Measured through published Keystone 0.2.3 on one NVIDIA GB10 (128 GB unified memory). Validated on a GB10, not on a discrete 24 GB card: decode speed reflects the GB10's unified memory bandwidth, and the discrete 24 GiB VRAM fit is sized from the **19.11 GiB** non-PLE weight shard (~18.5 GiB active after llama.cpp skips unused `blk.40` MTP tensors) plus the **~2.1 GiB** `8×16k` `q8_0` KV, GDN/RS state, and compute overhead measured for this same architecture on a discrete RTX 4090 (~20.6–21.2 GiB GPU VRAM total, with the 10.73 GiB PLE shard kept in host RAM).

| | |
|---|---|
| Test hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, NVIDIA driver 580.173.02, CUDA 13.0 (`13.0.r13.0`), kernel `6.17.0-1031-nvidia` |
| Engine | llama.cpp `llama-server` `1.1.0`, commit `74e7f44`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) at `400b9113d44de8dfb8541a690aebbeaf8f597d3b`, `UD-IQ4_XS`: two shards (29.84 GiB total — `19.11 GiB` non-PLE weights + `10.73 GiB` PLE table) |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-aarch64.tar.gz`), `keystone start standalone`. Requires 0.2.3 or later (0.2.1 refuses split PLE manifests, [keystone#337](https://github.com/shardiolabs/keystone/issues/337)) |
| Measured | 2026-12-08 |

llama.cpp keeps the 10.73 GiB PLE shard in host RAM and places the remaining `UD-IQ4_XS` weights, attention, and `q8_0` KV cache on the GPU. Stating `--override-tensor per_layer_token_embd.weight=CPU` lets Keystone bound the weights across `resources.gpu` (`23GiB`) and `resources.ram` (`16GiB`).

## Run it

The manifest pins both shards at the commit above, so no manual download is needed: the host
downloads and verifies them into its model store (`~/models/sources`) on the first start.
The cold ready time below excludes that one-time download. `keystone start deployment --wait`
waits at most 900 s for it; if the download takes longer, the command exits with
`model_source_pending` while the download continues, and running it again resumes the wait.

```bash
keystone engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
```

```text
Registered llamacpp (llamacpp 1.1.0)

  Executable     /home/me/llama.cpp/build/bin/llama-server
  Deep park      disabled
```

```bash
keystone deploy model --file deployment.yaml
keystone start deployment qwen4-35b-a3b-24gib --wait
```

```text
Waiting for the checkpoint digest of qwen4-35b-a3b-24gib to be measured (at most 900s)
Started qwen4-35b-a3b-24gib: ready

  Ready       1/1
  Operation   initialize succeeded
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-24gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

Returned `content: "391"` with separated `reasoning_content` (`59.9 tok/s`). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned through the Keystone endpoint with `finish_reason: tool_calls` (`60.2 tok/s`).

## Measured through Keystone 0.2.3

| | |
|---|---|
| Ready time, cold | 71.9–92.1 s (includes measuring the checkpoint digest across both shards) |
| Ready time, warm | 31.5 s |
| Decode, 0.5k / 2k / 8k / 16k prompt | 60.3 / 59.8 / 57.3 / 53.8 tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k | 1,580 / 2,156 / 2,381 / 2,360 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k | 0.318 / 0.942 / 3.39 / 6.83 s |
| Concurrency 1 / 2 / 4 / **8** (512 tokens, 3 rounds) | 58.5 / 96.7 / 137 / **192** tokens/s aggregate (59.6 / 49.5 / 35.6 / **24.4** per stream; TTFT p50 0.162 / 0.281 / 0.561 / **0.422** s) |
| Machine memory in use on unified GB10 (`MemTotal - MemAvailable`) | 39.1–39.8 GiB (includes OS, `19.11 GiB` GPU shard, `10.73 GiB` CPU PLE shard, KV/state, and page cache), against `23GiB` GPU + `16GiB` RAM reserved |
| Concurrency | 8 concurrent 16k slots (`max_concurrent_requests: 8`, `kv_cache_dtype: q8_0`) |

Full `shardiolabs-bench 0.3.1` output (2 runs per context point, 128 output tokens; 3 rounds at 1, 2, 4, and 8 streams, 512 output tokens, `temperature: 0`, thinking on): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length](bench/charts/context-decode_tps.png)

![Aggregate throughput across 1 to 8 concurrent streams](bench/charts/concurrency-aggregate_tps.png)

## 8×32k variant

[deployment-8x32k.yaml](deployment-8x32k.yaml) doubles per-slot context to `32,768` tokens (`8×32k`, `q8_0` KV) for dedicated 24 GiB cards with minimal display overhead (estimated ~22.6–23.2 GiB GPU VRAM; measured on GB10 at **40.3–41.3 GiB** unified memory, +1.5 GiB over `8×16k`). In a 2-round, 256-token concurrency screen ([bench/concurrency/8x32k-q8_0.json](bench/concurrency/8x32k-q8_0.json)):

| Manifest | Slots | C1 / C4 / **C8** aggregate (tok/s) | Per stream @ C8 | TTFT p50 @ C8 (s) | Peak unified mem (GiB) |
|---|---|---:|---:|---:|---:|
| [deployment.yaml](deployment.yaml) (**default**) | 8×16k | 58.5 / 137 / **192** | 24.4 | 0.422 | 39.8 |
| [deployment-8x32k.yaml](deployment-8x32k.yaml) | 8×32k | 57.3 / 134 / **192** | 24.5 | 0.331 | 41.3 |

## Serving contract

Checked 2026-12-09 through published Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on one NVIDIA GB10, same llama.cpp build as above (`74e7f44`). Most of the unified memory was pinned in a separate CUDA process (`cudaMalloc` in 256 MiB chunks, 51,497 MiB held) so that the launch saw roughly a 24 GiB card plus the 16 GiB host-RAM reservation instead of the full 121 GiB.

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | `llama-server` GPU memory | Memory available before launch | Raw |
|---|---|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 1.16 → 0.15 s | pass at 12,909 tokens (TTFT 5.9 s) | 21.02 GiB (`21,521 MiB`) | 43.6 GiB | [JSON](bench/contract/deployment.json) |
| [deployment-8x32k.yaml](deployment-8x32k.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 1.27 → 0.15 s | pass at 27,849 tokens (TTFT 13.6 s) | 22.98 GiB (`23,528 MiB`) | 65.7 GiB | [JSON](bench/contract/deployment-8x32k.json) |
| [deployment-mtp2.yaml](deployment-mtp2.yaml) | pass | pass | pass | pass | 99.0% / 99.2% | 1.48 → 0.19 s | pass at 12,909 tokens (TTFT 7.5 s) | 22.21 GiB (`22,741 MiB`) | 68.1 GiB | [JSON](bench/contract/deployment-mtp2.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto`. Thinking is on by default and arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking off:** send `chat_template_kwargs: {"enable_thinking": false}` per request. `reasoning_content` is then empty and no thinking tags reach `content`. No `reasoning_effort` levels were tested.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.
- **Memory:** `llama-server` GPU memory is the per-process figure from `nvidia-smi` after the checks, including the 28k-token retrieval prompt. All three stay under 24 GiB; the 8×32k variant leaves about 1 GiB.
- **Cap limits:** on unified memory the pin bounds GPU and host RAM together, so it cannot enforce a GPU-only 24 GiB ceiling. The 8×32k run had 65.7 GiB available rather than about 42 GiB: under the tighter pin Keystone refused the launch (`insufficient_memory`: 39.5 GiB needed plus the host's 24.3 GiB unified free reserve). During the `deployment.yaml` run another workload's process (about 20 GiB) was resident on the same GPU.
- **Checkpoint:** this run used a local copy of the two shards whose SHA-256 digests match the pinned commit (`9ac1d6d2…bd1832`, `419b9385…8dc4b4`), declared as `model: Qwen4-35B-A3B-UD-IQ4_XS`; every other manifest field was unchanged. The Hugging Face source form is exercised on the [8, 12 and 16 GiB recipes](../qwen4-35b-a3b-iq2s-16gib/#serving-contract).
- **MTP variant:** `deployment-mtp2.yaml` adds the embedded MTP drafter (`--spec-type draft-mtp --spec-draft-n-max 2`) to the 8×16k layout and costs about 1.2 GiB more GPU memory than `deployment.yaml` here. It ran with 21,602 MiB pinned (68.1 GiB available), for the same `insufficient_memory` reason as the 8×32k run, and from the same local shards. Speed for it is in the [Atomic Engine vs. llama.cpp comparison](../../comparisons/qwen4-35b-a3b-atomic-vs-llamacpp/).

## Sampling

The manifest sets no sampler flags, so llama.cpp defaults apply unless the request overrides
them. Recommended per-request sampling for this model: `temperature: 1.0`, `top_p: 0.95`,
`top_k: 20`. The measurements on this page use `temperature: 0`.

## Accuracy

Run through published Keystone 0.2.3 (`temperature: 0`, 8 concurrent streams, 2,048-token cap) using the repo's [chat comparison scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K (`UD-IQ4_XS`, Q8_0 KV, C8):** **242/250 (96.8%)**, 0 answers truncated at 2,048 tokens, 0 HTTP errors.
- **Tool-call format checks:** **29/30**, 0 HTTP errors (missed only `schedule_meeting`, the same single case missed across every other Qwen4-35B-A3B tier).

[Per-case scores and dataset hashes](bench/accuracy.json).
