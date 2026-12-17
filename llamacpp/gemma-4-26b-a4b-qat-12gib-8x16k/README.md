# Gemma 4 26B-A4B QAT Q4_0 on llama.cpp, 12 GiB (8×16k C8)

Measured through published Keystone 0.2.3 under a hard `11.28 GiB` free-VRAM ceiling. Offloads 16 of 30 MoE layers (`--n-cpu-moe 16`) to fit `8×16,384` `q8_0` KV inside **10.64 GiB** peak VRAM, reaching **68.1 tok/s** aggregate at 8 concurrent streams.

Other small-card tiers using the same pinned QAT checkpoint: [16 GiB 1×32k](../gemma-4-26b-a4b-qat-16gib/) · [16 GiB 8×16k](../gemma-4-26b-a4b-qat-16gib-8x16k/) · [12 GiB 1×32k](../gemma-4-26b-a4b-qat-12gib/) · [12 GiB 8×16k](../gemma-4-26b-a4b-qat-12gib-8x16k/) · [8 GiB 1×32k](../gemma-4-26b-a4b-qat-8gib/) · [8 GiB 8×16k](../gemma-4-26b-a4b-qat-8gib-8x16k/) · [side-by-side comparison](../../comparisons/gemma-4-26b-a4b-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (Keystone card limit 14.7 GiB), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`google/gemma-4-26B-A4B-it-qat-q4_0-gguf`](https://huggingface.co/google/gemma-4-26B-A4B-it-qat-q4_0-gguf) at `d1c082be9cf3c8a514acf63b8761f4b41935842e`, `gemma-4-26B_q4_0-it.gguf` (13.45 GiB: official Google QAT Q4_0, 30 MoE blocks × 408.4 MiB + 1.47 GiB non-MoE) |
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
keystone start deployment gemma4-26b-12gib-8x16k --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"gemma4-26b-12gib-8x16k","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

Returned `content: "391"` (`finish_reason: stop`, 4 completion tokens). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned `finish_reason: tool_calls` through the Keystone endpoint.

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with `--reasoning off` (matching Gemma 4's source template default in vLLM/SGLang).

| | |
|---|---|
| Ready time, cold | 4.98 s |
| Ready time, warm | 4.45 s |
| Decode, 0.5k / 2k / 8k / 15k prompt | **39.1 / 33.5 / 36.8 / 37.5** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 15k | 689 / 835 / 971 / 1,017 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 15k | 0.72 / 2.42 / 8.23 / 14.85 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **37.2 / 44.1 / 51.3 / 68.1** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 38.7 / 22.2 / 12.9 / 8.6 tokens/s |
| TTFT p50 (1 / 2 / 4 / **8** streams) | 0.532 / 0.204 / 0.363 / 0.535 s |
| Peak GPU memory (`llama-server`) | **10.64 GiB** (10.5 GiB GPU and 14 GiB RAM reserved; 654 MiB free under 11.28 GiB VRAM cap) |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)


## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU without the free-VRAM cap (the checks cover behavior, not memory fit).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 98.8% / 98.7% | 3.29 → 0.51 s | pass at 12,330 tokens (TTFT 14.7 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto` with `--reasoning off`, so thinking is off by default and `reasoning_content` is empty.
- **Thinking on:** send `chat_template_kwargs: {"enable_thinking": true}` per request; reasoning then arrives in `reasoning_content` and `content` holds only the answer. `reasoning_effort` has no effect.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.

## Accuracy

Uses the identical pinned `gemma-4-26B_q4_0-it.gguf` checkpoint, `q8_0` KV cache, and `--reasoning off` policy quality-gated in [gemma-4-26b-a4b-qat-16gib](../gemma-4-26b-a4b-qat-16gib/#accuracy): **GSM8K 242/250 (96.8%, 0 truncated)**, **Tools 30/30**, **HumanEval 160/164 (97.6%, 1 truncated)**, 0 errors. MoE layer offload (`--n-cpu-moe`) moves expert GEMMs to host CPU without altering weights or KV precision.
