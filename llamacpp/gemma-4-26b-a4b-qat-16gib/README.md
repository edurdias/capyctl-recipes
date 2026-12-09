# Gemma 4 26B-A4B QAT Q4_0 on llama.cpp, 16 GiB (1×32k C1)

Measured through published CapyCTL 0.2.3 on a 16 GB RTX 4090 Laptop GPU. Keeps all 30 MoE layers and a `1×32,768`-token `q8_0` KV slot **100% GPU-resident** (**14.45 GiB** peak VRAM, leaving **1.06 GiB** free), hitting **126–92 tok/s** across 0.5k–30k context while clearing full GSM8K, Tools, and HumanEval gates.

Other small-card tiers using the same pinned QAT checkpoint: [16 GiB 1×32k](../gemma-4-26b-a4b-qat-16gib/) · [16 GiB 8×16k](../gemma-4-26b-a4b-qat-16gib-8x16k/) · [12 GiB 1×32k](../gemma-4-26b-a4b-qat-12gib/) · [12 GiB 8×16k](../gemma-4-26b-a4b-qat-12gib-8x16k/) · [8 GiB 1×32k](../gemma-4-26b-a4b-qat-8gib/) · [8 GiB 8×16k](../gemma-4-26b-a4b-qat-8gib-8x16k/) · [side-by-side comparison](../../comparisons/gemma-4-26b-a4b-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (CapyCTL card limit 14.7 GiB), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`google/gemma-4-26B-A4B-it-qat-q4_0-gguf`](https://huggingface.co/google/gemma-4-26B-A4B-it-qat-q4_0-gguf) at `d1c082be9cf3c8a514acf63b8761f4b41935842e`, `gemma-4-26B_q4_0-it.gguf` (13.45 GiB: official Google QAT Q4_0, 30 MoE blocks × 408.4 MiB + 1.47 GiB non-MoE) |
| CapyCTL | `0.2.3` (official `capyctl-0.2.3-linux-x86_64.tar.gz`), `capyctl start standalone` |
| Measured | 2026-12-08 |

## Run it

```bash
hf download google/gemma-4-26B-A4B-it-qat-q4_0-gguf gemma-4-26B_q4_0-it.gguf \
  --revision d1c082be9cf3c8a514acf63b8761f4b41935842e \
  --local-dir ~/models/gemma-4-26B-A4B-it-qat-q4_0
capyctl engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
capyctl deploy model --file deployment.yaml
capyctl start deployment gemma4-26b-16gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/capyctl/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H "Authorization: Bearer $KEY" \
  -H 'content-type: application/json' \
  -d '{"model":"gemma4-26b-16gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}'
```

Returned `content: "391"` (`finish_reason: stop`, 4 completion tokens). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned `finish_reason: tool_calls` through the CapyCTL endpoint.

## Measured through CapyCTL 0.2.3

All benchmarks use `temperature: 0` with `--reasoning off` (matching Gemma 4's source template default in vLLM/SGLang).

| | |
|---|---|
| Ready time, cold | 12.39 s |
| Ready time, warm | 4.78 s (typical warm; 96.7 s outlier during concurrent host build) |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | **126 / 123 / 116 / 106 / 92.1** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 3,979 / 4,606 / 5,600 / 5,327 / 4,856 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.13 / 0.44 / 1.44 / 3.01 / 6.20 s |
| Concurrency aggregate (1 stream, 512 tok) | **128** tokens/s |
| Per-stream decode (1 stream) | 129 tokens/s |
| TTFT p50 (1 stream) | 0.050 s |
| Peak GPU memory (`llama-server`) | **14.45 GiB** (14.5 GiB GPU and 8 GiB RAM reserved; 1,085 MiB free on 16 GB card) |

Full `capyctl-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)


## Accuracy

Run through published CapyCTL 0.2.3 on `gemma-4-26B_q4_0-it.gguf` (`kv_cache_dtype: q8_0`, `temperature: 0`, `enable_thinking: false` matching vLLM/SGLang's source-template default, `max_tokens: 2048`) using the repo's pinned GSM8K-250, Tools-30, and HumanEval-164 suites:

- **GSM8K:** **242/250 (96.8%)**, **0 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)) — inside the 244/250 NVFP4 r3 no-draft 95% Wilson interval (`94.86%–98.90%`).
- **Tool-call format checks:** **30/30 (100%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- **HumanEval pass@1:** **160/164 (97.6%)**, **1 truncated**, **0 errors** ([bench/humaneval.json](bench/humaneval.json)).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).

> [!IMPORTANT]
> `--reasoning off` is essential in `llama-server --jinja` for Gemma 4 26B: `llama.cpp` turns thinking **on** by default (unlike Gemma 4's source template in vLLM/SGLang, which defaults to `enable_thinking: false`), causing greedy thinking traces to run into output caps on ambiguous math problems. Callers can still opt into thinking per request via `chat_template_kwargs: {"enable_thinking": true}`.
