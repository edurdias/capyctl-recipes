# Inkling 2 Mini ISTA IQ3_S on llama.cpp, 16 GiB (8×16k C8)

Measured through published Keystone 0.2.3 on a 16 GB RTX 4090 Laptop GPU. Keeps all 24 layers (including the 3× recurrent loop blocks 6–18) and `8×16,384`-token `q8_0` KV slots **100% GPU-resident** (**13.96 GiB** peak VRAM, **1.56 GiB** free), hitting **91.3–85.7 tok/s** across 0.5k–15k context and **231.4 tok/s** aggregate at 8 concurrent streams — 1.6× faster at C8 than the 104 GiB SGLang FP8 recipe while beating its GSM8K and HumanEval scores.

Other small-card Inkling 2 Mini tiers: [16 GiB 8×16k IQ3_S](../inkling-2-mini-iq3s-16gib/) · [12 GiB 1×32k Ora](../inkling-2-mini-ora-12gib/) · [12 GiB 8×16k Ora](../inkling-2-mini-ora-12gib-8x16k/) · [8 GiB 1×32k Ora](../inkling-2-mini-ora-8gib/) · [8 GiB 4×16k Ora](../inkling-2-mini-ora-8gib-4x16k/) · [side-by-side comparison](../../comparisons/inkling-2-mini-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (Keystone card limit 14.7 GiB), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF`](https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF) at `f0da1097633dd7c2f5733e4077cff861be122245`, `Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf` (10.64 GiB: `inkling2_loop`, 24 MoE blocks × 378.4 MiB + 1.76 GiB non-MoE, recurrent loop blocks 6–18 × 3) |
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
keystone start deployment inkling-2-mini-16gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"inkling-2-mini-16gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

Returned `content: "391"` (`finish_reason: stop`, 47 completion tokens). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned `finish_reason: tool_calls` through the Keystone endpoint.

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` with `--reasoning-effort none`.

| | |
|---|---|
| Ready time, cold | 5.14 s |
| Ready time, warm | 4.54 s |
| Decode, 0.5k / 2k / 8k / 15k prompt | **91.3 / 91.2 / 88.7 / 85.7** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 15k | 1,425 / 1,933 / 2,117 / 2,009 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 15k | 0.35 / 1.05 / 3.77 / 7.56 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **89.4 / 136 / 178 / 231** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 91.6 / 70.4 / 46.2 / 29.5 tokens/s |
| TTFT p50 (1 / 2 / 4 / **8** streams) | 0.151 / 0.272 / 0.415 / 0.338 s |
| Peak GPU memory (`llama-server`) | **13.96 GiB** (14.5 GiB GPU and 8 GiB RAM reserved; 1,593 MiB free on 16 GB card) |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)


## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU.

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 99.0% / 99.0% | 1.41 → 0.35 s | pass at 14,036 tokens (TTFT 7.5 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto` with `--reasoning-effort none`. A short reasoning trace (about 120 characters on the test prompt) arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking cannot be turned off** on this build: `enable_thinking: false`, `thinking: false` and every `reasoning_effort` value left the trace in place and about the same length. The "Thinking off" column repeats the default request.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, `--reasoning-effort none`, `max_tokens: 4096`) using the repo's pinned GSM8K-250, Tools-30, and HumanEval-164 suites:

- **GSM8K:** **242/250 (96.8%)**, **1 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)) — beats both the 104 GiB standard baseline (241/250) and SGLang FP8 DSpark (240/250).
- **Tool-call format checks:** **28/30 (93.3%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)) — matches the 104 GiB baseline's 28/30.
- **HumanEval pass@1:** **155/164 (94.5%)**, **7 truncated**, **0 errors** ([bench/humaneval.json](bench/humaneval.json)) — beats both the 104 GiB standard baseline (154/164, 7 trunc) and SGLang FP8 DSpark (149/164, 12 trunc).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
