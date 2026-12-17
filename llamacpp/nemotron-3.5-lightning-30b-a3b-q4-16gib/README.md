# Nemotron 3.5 Lightning 30B-A3B Q4_0 on llama.cpp, 16 GiB (1×32k C1)

Measured through published Keystone 0.2.3 on a 16 GB RTX 4090 Laptop GPU. Offloads only 5 of 23 MoE layers (`--n-cpu-moe 11`) to fit `1×32,768` inside **14.82 GiB** peak VRAM, sustaining **76.1–69.7 tok/s** across 0.5k–30k context (nearly flat decode thanks to Mamba-2).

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
keystone start deployment nemotron-30b-16gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"nemotron-30b-16gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":1024,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

Tool call smoke (`get_weather`, `{"city":"Lisbon"}`) returned `finish_reason: tool_calls` through the Keystone endpoint; default thinking outputs >256 tokens before the final answer, so pass `max_tokens >= 1024` for reasoning prompts.

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with default thinking.

| | |
|---|---|
| Ready time, cold | 14.26 s |
| Ready time, warm | 5.30 s |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | **76.1 / 74.2 / 77.9 / 71.4 / 69.7** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 1,002 / 1,188 / 1,261 / 1,278 / 1,288 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.51 / 1.71 / 6.33 / 12.50 / 23.41 s |
| Concurrency aggregate (1 stream, 512 tok) | **72.4** tokens/s |
| Per-stream decode (1 stream) | 76.6 tokens/s |
| TTFT p50 (1 stream) | 0.399 s |
| Peak GPU memory (`llama-server`) | **14.82 GiB** (14.5 GiB GPU and 8 GiB RAM reserved; 711 MiB free on 16 GB card) |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)


## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU.

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 98.9% / 99.2% | 2.11 → 0.25 s | pass at 29,693 tokens (TTFT 22.1 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format deepseek`. Thinking is on by default and arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking off:** send `chat_template_kwargs: {"enable_thinking": false}` per request; `reasoning_content` is then empty. `reasoning_effort: "none"` has the same effect; `"low"` changes nothing.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.

## Accuracy

Uses the identical pinned `NVIDIA-Nemotron-3.5-Lightning-30B-A3B-Q4_0.gguf` checkpoint and `q8_0` KV cache quality-gated in [nemotron-3.5-lightning-30b-a3b-q4-16gib-8x16k](../nemotron-3.5-lightning-30b-a3b-q4-16gib-8x16k/#accuracy): **Tools 30/30**, **HumanEval 158/164 (96.3%, 2 truncated — exact match to NVIDIA NVFP4 baseline)**, **GSM8K 233/250 (93.2%, 6 truncated at 12,288 cap)**, 0 errors.
