# Gemma 4 26B-A4B QAT Q4_0 on llama.cpp, 8 GiB (1×32k C1)

Measured through published CapyCTL 0.2.3 under a hard `7.28 GiB` free-VRAM ceiling (8,192 MiB external CUDA pin). Offloads 20 of 30 MoE layers (`--n-cpu-moe 20`) to fit `1×32,768` `q8_0` KV inside **6.72 GiB** peak VRAM, sustaining **31.1–28.0 tok/s** across 0.5k–30k context.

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
capyctl start deployment gemma4-26b-8gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/capyctl/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H "Authorization: Bearer $KEY" \
  -H 'content-type: application/json' \
  -d '{"model":"gemma4-26b-8gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}'
```

Returned `content: "391"` (`finish_reason: stop`, 4 completion tokens). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned `finish_reason: tool_calls` through the CapyCTL endpoint.

## Measured through CapyCTL 0.2.3

All benchmarks use `temperature: 0` with `--reasoning off` (matching Gemma 4's source template default in vLLM/SGLang).

| | |
|---|---|
| Ready time, cold | 4.46 s |
| Ready time, warm | 3.94 s |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | **31.1 / 30.2 / 29.6 / 29.2 / 28.0** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 588 / 719 / 835 / 872 / 884 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.85 / 2.82 / 9.54 / 18.42 / 34.21 s |
| Concurrency aggregate (1 stream, 512 tok) | **30.3** tokens/s |
| Per-stream decode (1 stream) | 31.5 tokens/s |
| TTFT p50 (1 stream) | 0.673 s |
| Peak GPU memory (`llama-server`) | **6.72 GiB** (6.5 GiB GPU and 16 GiB RAM reserved; 566 MiB free under 7.28 GiB VRAM cap) |

Full `capyctl-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)


## Accuracy

Uses the identical pinned `gemma-4-26B_q4_0-it.gguf` checkpoint, `q8_0` KV cache, and `--reasoning off` policy quality-gated in [gemma-4-26b-a4b-qat-16gib](../gemma-4-26b-a4b-qat-16gib/#accuracy): **GSM8K 242/250 (96.8%, 0 truncated)**, **Tools 30/30**, **HumanEval 160/164 (97.6%, 1 truncated)**, 0 errors. MoE layer offload (`--n-cpu-moe`) moves expert GEMMs to host CPU without altering weights or KV precision.
