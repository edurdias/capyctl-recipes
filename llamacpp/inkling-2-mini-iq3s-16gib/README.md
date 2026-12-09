# Inkling 2 Mini ISTA IQ3_S on llama.cpp, 16 GiB (8×16k C8)

Measured through published CapyCTL 0.2.3 on a 16 GB RTX 4090 Laptop GPU. Keeps all 24 layers (including the 3× recurrent loop blocks 6–18) and `8×16,384`-token `q8_0` KV slots **100% GPU-resident** (**13.96 GiB** peak VRAM, **1.56 GiB** free), hitting **91.3–85.7 tok/s** across 0.5k–15k context and **231.4 tok/s** aggregate at 8 concurrent streams — 1.6× faster at C8 than the 104 GiB SGLang FP8 recipe while beating its GSM8K and HumanEval scores.

Other small-card Inkling 2 Mini tiers: [16 GiB 8×16k IQ3_S](../inkling-2-mini-iq3s-16gib/) · [12 GiB 1×32k Ora](../inkling-2-mini-ora-12gib/) · [12 GiB 8×16k Ora](../inkling-2-mini-ora-12gib-8x16k/) · [8 GiB 1×32k Ora](../inkling-2-mini-ora-8gib/) · [8 GiB 4×16k Ora](../inkling-2-mini-ora-8gib-4x16k/) · [side-by-side comparison](../../comparisons/inkling-2-mini-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (CapyCTL card limit 14.7 GiB), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF`](https://huggingface.co/ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF) at `f0da1097633dd7c2f5733e4077cff861be122245`, `Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf` (10.64 GiB: `inkling2_loop`, 24 MoE blocks × 378.4 MiB + 1.76 GiB non-MoE, recurrent loop blocks 6–18 × 3) |
| CapyCTL | `0.2.3` (official `capyctl-0.2.3-linux-x86_64.tar.gz`), `capyctl start standalone` |
| Measured | 2026-12-08 |

## Run it

```bash
hf download ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf \
  --revision f0da1097633dd7c2f5733e4077cff861be122245 \
  --local-dir ~/models/Inkling-2-Mini-GSQ-RCO-IQ3_S
capyctl engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
capyctl deploy model --file deployment.yaml
capyctl start deployment inkling-2-mini-16gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/capyctl/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H "Authorization: Bearer $KEY" \
  -H 'content-type: application/json' \
  -d '{"model":"inkling-2-mini-16gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}'
```

Returned `content: "391"` (`finish_reason: stop`, 47 completion tokens). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned `finish_reason: tool_calls` through the CapyCTL endpoint.

## Measured through CapyCTL 0.2.3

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

Full `capyctl-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)


## Accuracy

Run through published CapyCTL 0.2.3 at **8 concurrent streams** (`temperature: 0`, `--reasoning-effort none`, `max_tokens: 4096`) using the repo's pinned GSM8K-250, Tools-30, and HumanEval-164 suites:

- **GSM8K:** **242/250 (96.8%)**, **1 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)) — beats both the 104 GiB standard baseline (241/250) and SGLang FP8 DSpark (240/250).
- **Tool-call format checks:** **28/30 (93.3%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)) — matches the 104 GiB baseline's 28/30.
- **HumanEval pass@1:** **155/164 (94.5%)**, **7 truncated**, **0 errors** ([bench/humaneval.json](bench/humaneval.json)) — beats both the 104 GiB standard baseline (154/164, 7 trunc) and SGLang FP8 DSpark (149/164, 12 trunc).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
