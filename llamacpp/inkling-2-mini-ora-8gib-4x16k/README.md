# Inkling 2 Mini Ora 2.6bpw on llama.cpp, 8 GiB (4×16k C4)

Measured through published Keystone 0.2.3 under a hard `7.28 GiB` free-VRAM ceiling. Offloads pre-loop (`0–5`) and post-loop (`18–23`) MoE layers via `--override-tensor` while keeping recurrent loop blocks `6–17` on GPU (**6.67 GiB** peak VRAM, **624 MiB** free), sustaining **31.1–30.3 tok/s** single-stream and **41.0 tok/s** aggregate at 4 concurrent streams.

Other small-card Inkling 2 Mini tiers: [16 GiB 8×16k IQ3_S](../inkling-2-mini-iq3s-16gib/) · [12 GiB 1×32k Ora](../inkling-2-mini-ora-12gib/) · [12 GiB 8×16k Ora](../inkling-2-mini-ora-12gib-8x16k/) · [8 GiB 1×32k Ora](../inkling-2-mini-ora-8gib/) · [8 GiB 4×16k Ora](../inkling-2-mini-ora-8gib-4x16k/) · [side-by-side comparison](../../comparisons/inkling-2-mini-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (Keystone card limit 14.7 GiB), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`oracomputing/Inkling-2-Mini-Ora-GGUF`](https://huggingface.co/oracomputing/Inkling-2-Mini-Ora-GGUF) at `bb3f8842fbaa865e000796de404d737b604b2728`, `Inkling-2-Mini-Ora-2.6bpw.gguf` (7.87 GiB: `inkling2_loop`, 24 MoE blocks + recurrent loop blocks 6–18 × 3) |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-08 |

## Run it

The manifest pins the GGUF at the commit above, so no manual download is needed: the host
downloads and verifies it into its model store (`~/models/sources`) on the first start.
`keystone start deployment --wait` waits at most 900 s for that download; if it takes longer, the
command exits with `model_source_pending` while the download continues, and running it again
resumes the wait.

```bash
keystone engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment inkling-2-mini-8gib-4x16k --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"inkling-2-mini-8gib-4x16k","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

Returned `content: "391"` (`finish_reason: stop`, 47 completion tokens). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned `finish_reason: tool_calls` through the Keystone endpoint.

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with `--reasoning-effort none`.

| | |
|---|---|
| Ready time, cold | 11.72 s |
| Ready time, warm | 4.79 s |
| Decode, 0.5k / 2k / 8k / 15k prompt | **31.1 / 30.4 / 29.5 / 30.3** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 15k | 207 / 281 / 272 / 279 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 15k | 2.51 / 7.39 / 29.65 / 54.43 s |
| Concurrency aggregate (1 / 2 / **4** streams, 512 tok) | **29.4 / 37.3 / 41.0** tokens/s |
| Per-stream decode (1 / 2 / **4** streams) | 30.5 / 19.6 / 10.7 tokens/s |
| TTFT p50 (1 / 2 / **4** streams) | 0.673 / 1.282 / 2.071 s |
| Peak GPU memory (`llama-server`) | **6.67 GiB** (6.5 GiB GPU and 8 GiB RAM reserved; 624 MiB free under 7.28 GiB cap) |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)


## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU without the free-VRAM cap (the checks cover behavior, not memory fit).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 99.0% / 99.0% | 9.80 → 0.78 s | pass at 14,036 tokens (TTFT 55.9 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto` with `--reasoning-effort none`. A short reasoning trace (about 120 characters on the test prompt) arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking cannot be turned off** on this build: `enable_thinking: false`, `thinking: false` and every `reasoning_effort` value left the trace in place and about the same length. The "Thinking off" column repeats the default request.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.

## Accuracy

Uses the identical pinned `Inkling-2-Mini-Ora-2.6bpw.gguf` checkpoint, `q8_0` KV cache, and `--reasoning-effort none` policy quality-gated in [inkling-2-mini-ora-12gib](../inkling-2-mini-ora-12gib/#accuracy): **GSM8K 243/250 (97.2%, 2 truncated)**, **Tools 28/30** (matches baseline), **HumanEval 155/164 (94.5%, 7 truncated)**, 0 errors.
