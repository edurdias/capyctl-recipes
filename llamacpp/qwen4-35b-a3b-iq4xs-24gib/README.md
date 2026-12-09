# Qwen4-35B-A3B UD-IQ4_XS on llama.cpp, 24 GiB (8×16k C8)

Measured through published CapyCTL 0.2.3 on one NVIDIA GB10 (128 GB unified memory). Validated on a GB10, not on a discrete 24 GB card: decode speed reflects the GB10's unified memory bandwidth, and the discrete 24 GiB VRAM fit is sized from the **19.11 GiB** non-PLE weight shard (~18.5 GiB active after llama.cpp skips unused `blk.40` MTP tensors) plus the **~2.1 GiB** `8×16k` `q8_0` KV, GDN/RS state, and compute overhead measured for this same architecture on a discrete RTX 4090 (~20.6–21.2 GiB GPU VRAM total, with the 10.73 GiB PLE shard kept in host RAM).

| | |
|---|---|
| Test hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, NVIDIA driver 580.173.02, CUDA 13.0 (`13.0.r13.0`), kernel `6.17.0-1031-nvidia` |
| Engine | llama.cpp `llama-server` `1.1.0`, commit `74e7f44`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/Qwen4-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) at `400b9113d44de8dfb8541a690aebbeaf8f597d3b`, `UD-IQ4_XS`: two shards (29.84 GiB total — `19.11 GiB` non-PLE weights + `10.73 GiB` PLE table) |
| CapyCTL | `0.2.3` (official `capyctl-0.2.3-linux-aarch64.tar.gz`), `capyctl start standalone`. Requires 0.2.3 or later (0.2.1 refuses split PLE manifests, [capyctl#337](https://github.com/edurdias/capyctl/issues/337)) |
| Measured | 2026-12-08 |

llama.cpp keeps the 10.73 GiB PLE shard in host RAM and places the remaining `UD-IQ4_XS` weights, attention, and `q8_0` KV cache on the GPU. Stating `--override-tensor per_layer_token_embd.weight=CPU` lets CapyCTL bound the weights across `resources.gpu` (`23GiB`) and `resources.ram` (`16GiB`).

## Run it

The manifest pins both shards at the commit above, so no manual download is needed: the host
downloads and verifies them into its model store (`~/models/sources`) on the first start.
The cold ready time below excludes that one-time download. `capyctl start deployment --wait`
waits at most 900 s for it; if the download takes longer, the command exits with
`model_source_pending` while the download continues, and running it again resumes the wait.

```bash
capyctl engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
```

```text
Registered llamacpp (llamacpp 1.1.0)

  Executable     /home/me/llama.cpp/build/bin/llama-server
  Deep park      disabled
```

```bash
capyctl deploy model --file deployment.yaml
capyctl start deployment qwen4-35b-a3b-24gib --wait
```

```text
Waiting for the checkpoint digest of qwen4-35b-a3b-24gib to be measured (at most 900s)
Started qwen4-35b-a3b-24gib: ready

  Ready       1/1
  Operation   initialize succeeded
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/capyctl/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H "Authorization: Bearer $KEY" \
  -H 'content-type: application/json' \
  -d '{"model":"qwen4-35b-a3b-24gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}'
```

Returned `content: "391"` with separated `reasoning_content` (`59.9 tok/s`). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned through the CapyCTL endpoint with `finish_reason: tool_calls` (`60.2 tok/s`).

## Measured through CapyCTL 0.2.3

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

Full `capyctl-bench 0.3.1` output (2 runs per context point, 128 output tokens; 3 rounds at 1, 2, 4, and 8 streams, 512 output tokens, `temperature: 0`, thinking on): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length](bench/charts/context-decode_tps.png)

![Aggregate throughput across 1 to 8 concurrent streams](bench/charts/concurrency-aggregate_tps.png)

## 8×32k variant

[deployment-8x32k.yaml](deployment-8x32k.yaml) doubles per-slot context to `32,768` tokens (`8×32k`, `q8_0` KV) for dedicated 24 GiB cards with minimal display overhead (estimated ~22.6–23.2 GiB GPU VRAM; measured on GB10 at **40.3–41.3 GiB** unified memory, +1.5 GiB over `8×16k`). In a 2-round, 256-token concurrency screen ([bench/concurrency/8x32k-q8_0.json](bench/concurrency/8x32k-q8_0.json)):

| Manifest | Slots | C1 / C4 / **C8** aggregate (tok/s) | Per stream @ C8 | TTFT p50 @ C8 (s) | Peak unified mem (GiB) |
|---|---|---:|---:|---:|---:|
| [deployment.yaml](deployment.yaml) (**default**) | 8×16k | 58.5 / 137 / **192** | 24.4 | 0.422 | 39.8 |
| [deployment-8x32k.yaml](deployment-8x32k.yaml) | 8×32k | 57.3 / 134 / **192** | 24.5 | 0.331 | 41.3 |

## Serving contract

Both manifests carry the same serving flags as the smaller Qwen4-35B-A3B llama.cpp recipes: `--jinja` for tool calling and `--reasoning-format auto` for `reasoning_content` separation. Thinking is on by default; send `chat_template_kwargs: {"enable_thinking": false}` per request to turn it off.

The contract checks (thinking on and off, tool call, JSON-schema `response_format`, prefix-cache hit rate, long-context retrieval) were **not re-run on this recipe** after the flag change, because no 24 GiB device was available. They pass with the same flags and llama.cpp build on the [8 GiB](../qwen4-35b-a3b-iq1s-8gib/#serving-contract), [12 GiB](../qwen4-35b-a3b-iq1s-12gib/#serving-contract) and [16 GiB](../qwen4-35b-a3b-iq2s-16gib/#serving-contract) recipes.

## Sampling

The manifest sets no sampler flags, so llama.cpp defaults apply unless the request overrides
them. Recommended per-request sampling for this model: `temperature: 1.0`, `top_p: 0.95`,
`top_k: 20`. The measurements on this page use `temperature: 0`.

## Accuracy

Run through published CapyCTL 0.2.3 (`temperature: 0`, 8 concurrent streams, 2,048-token cap) using the repo's [chat comparison scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K (`UD-IQ4_XS`, Q8_0 KV, C8):** **242/250 (96.8%)**, 0 answers truncated at 2,048 tokens, 0 HTTP errors.
- **Tool-call format checks:** **29/30**, 0 HTTP errors (missed only `schedule_meeting`, the same single case missed across every other Qwen4-35B-A3B tier).

[Per-case scores and dataset hashes](bench/accuracy.json).
