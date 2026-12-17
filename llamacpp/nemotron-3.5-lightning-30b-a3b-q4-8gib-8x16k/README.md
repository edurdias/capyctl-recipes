# Nemotron 3.5 Lightning 30B-A3B Q4_0 on llama.cpp, 8 GiB (8×16k C8)

Measured through published Keystone 0.2.3 under a hard `7.28 GiB` free-VRAM ceiling. Offloads 18 of 23 MoE layers (`--n-cpu-moe 41`) to fit `8×16,384` inside **6.72 GiB** peak VRAM, sustaining **41.4–39.6 tok/s** across 0.5k–15k and **59.4 tok/s** aggregate at 8 concurrent streams.

Other small-card Nemotron 3.5 Lightning tiers using the same pinned Q4_0 checkpoint: [16 GiB 1×32k](../nemotron-3.5-lightning-30b-a3b-q4-16gib/) · [16 GiB 8×16k](../nemotron-3.5-lightning-30b-a3b-q4-16gib-8x16k/) · [12 GiB 1×32k](../nemotron-3.5-lightning-30b-a3b-q4-12gib/) · [12 GiB 8×16k](../nemotron-3.5-lightning-30b-a3b-q4-12gib-8x16k/) · [8 GiB 1×32k](../nemotron-3.5-lightning-30b-a3b-q4-8gib/) · [8 GiB 8×16k](../nemotron-3.5-lightning-30b-a3b-q4-8gib-8x16k/) · [side-by-side comparison](../../comparisons/nemotron-3.5-lightning-30b-a3b-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (Keystone card limit 14.7 GiB), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`ggml-org/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF`](https://huggingface.co/ggml-org/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-GGUF) at `75d8aba6a80eb9481ae3802f39ed8abb06d6e2e0`, `NVIDIA-Nemotron-3.5-Lightning-30B-A3B-Q4_0.gguf` (17.60 GiB: hybrid Mamba-2 + 23 MoE blocks × 685.1 MiB + 2.20 GiB non-MoE) |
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
keystone start deployment nemotron-30b-8gib-8x16k --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"nemotron-30b-8gib-8x16k","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":1024,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

Tool call smoke (`get_weather`, `{"city":"Lisbon"}`) returned `finish_reason: tool_calls` through the Keystone endpoint; default thinking outputs >256 tokens before the final answer, so pass `max_tokens >= 1024` for reasoning prompts.

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with default thinking.

| | |
|---|---|
| Ready time, cold | 13.62 s |
| Ready time, warm | 4.40 s |
| Decode, 0.5k / 2k / 8k / 15k prompt | **41.4 / 39.8 / 38.1 / 39.6** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 15k | 369 / 434 / 475 / 480 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 15k | 1.37 / 4.68 / 16.95 / 31.44 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **36.9 / 45.1 / 47.7 / 59.4** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 39.5 / 24.5 / 12.7 / 7.5 tokens/s |
| TTFT p50 (1 / 2 / 4 / **8** streams) | 0.968 / 1.852 / 2.688 / 0.753 s |
| Peak GPU memory (`llama-server`) | **6.72 GiB** (6.5 GiB GPU and 18 GiB RAM reserved; 564 MiB free under 7.28 GiB VRAM cap) |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)


## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU without the free-VRAM cap (the checks cover behavior, not memory fit).

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 98.9% / 99.2% | 6.08 → 0.65 s | pass at 13,757 tokens (TTFT 28.9 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format deepseek`. Thinking is on by default and arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking off:** send `chat_template_kwargs: {"enable_thinking": false}` per request; `reasoning_content` is then empty. `reasoning_effort: "none"` has the same effect; `"low"` changes nothing.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.

## Accuracy

Uses the identical pinned `NVIDIA-Nemotron-3.5-Lightning-30B-A3B-Q4_0.gguf` checkpoint and `q8_0` KV cache quality-gated in [nemotron-3.5-lightning-30b-a3b-q4-16gib-8x16k](../nemotron-3.5-lightning-30b-a3b-q4-16gib-8x16k/#accuracy): **Tools 30/30**, **HumanEval 158/164 (96.3%, 2 truncated — exact match to NVIDIA NVFP4 baseline)**, **GSM8K 233/250 (93.2%, 6 truncated at 12,288 cap)**, 0 errors.
