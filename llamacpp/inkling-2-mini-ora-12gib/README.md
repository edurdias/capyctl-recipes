# Inkling 2 Mini Ora 2.6bpw on llama.cpp, 12 GiB (1×32k C1)

Measured through published CapyCTL 0.2.3 under a hard `11.28 GiB` free-VRAM ceiling. Keeps all 24 layers and `1×32,768` `q8_0` KV **100% GPU-resident** (**8.87 GiB** peak VRAM, **2.41 GiB** free under the 11.28 GiB cap), sustaining **94.1–82.4 tok/s** across 0.5k–30k context.

Other small-card Inkling 2 Mini tiers: [16 GiB 8×16k IQ3_S](../inkling-2-mini-iq3s-16gib/) · [12 GiB 1×32k Ora](../inkling-2-mini-ora-12gib/) · [12 GiB 8×16k Ora](../inkling-2-mini-ora-12gib-8x16k/) · [8 GiB 1×32k Ora](../inkling-2-mini-ora-8gib/) · [8 GiB 4×16k Ora](../inkling-2-mini-ora-8gib-4x16k/) · [side-by-side comparison](../../comparisons/inkling-2-mini-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (CapyCTL card limit 14.7 GiB), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`oracomputing/Inkling-2-Mini-Ora-GGUF`](https://huggingface.co/oracomputing/Inkling-2-Mini-Ora-GGUF) at `bb3f8842fbaa865e000796de404d737b604b2728`, `Inkling-2-Mini-Ora-2.6bpw.gguf` (7.87 GiB: `inkling2_loop`, 24 MoE blocks + recurrent loop blocks 6–18 × 3) |
| CapyCTL | `0.2.3` (official `capyctl-0.2.3-linux-x86_64.tar.gz`), `capyctl start standalone` |
| Measured | 2026-12-08 |

## Run it

```bash
hf download oracomputing/Inkling-2-Mini-Ora-GGUF Inkling-2-Mini-Ora-2.6bpw.gguf \
  --revision bb3f8842fbaa865e000796de404d737b604b2728 \
  --local-dir ~/models/Inkling-2-Mini-Ora-2.6bpw
capyctl engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
capyctl deploy model --file deployment.yaml
capyctl start deployment inkling-2-mini-12gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/capyctl/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H "Authorization: Bearer $KEY" \
  -H 'content-type: application/json' \
  -d '{"model":"inkling-2-mini-12gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0}'
```

Returned `content: "391"` (`finish_reason: stop`, 47 completion tokens). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned `finish_reason: tool_calls` through the CapyCTL endpoint.

## Measured through CapyCTL 0.2.3

All benchmarks use `temperature: 0` with `--reasoning-effort none`.

| | |
|---|---|
| Ready time, cold | 11.88 s |
| Ready time, warm | 4.14 s |
| Decode, 0.5k / 2k / 8k / 16k / 30k prompt | **94.1 / 92.6 / 90.4 / 88.2 / 82.4** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 16k / 30k | 1,350 / 1,648 / 1,756 / 1,670 / 1,486 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 16k / 30k | 0.38 / 1.22 / 4.58 / 9.56 / 20.31 s |
| Concurrency aggregate (1 stream, 512 tok) | **89.3** tokens/s |
| Per-stream decode (1 stream) | 92.9 tokens/s |
| TTFT p50 (1 stream) | 0.226 s |
| Peak GPU memory (`llama-server`) | **8.87 GiB** (10.5 GiB GPU and 8 GiB RAM reserved; 2,466 MiB free under 11.28 GiB cap) |

Full `capyctl-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Context decode speed](bench/charts/context-decode_tps.png)


## Accuracy

Run through published CapyCTL 0.2.3 at **8 concurrent streams** (`temperature: 0`, `--reasoning-effort none`, `max_tokens: 4096`) using the repo's pinned GSM8K-250, Tools-30, and HumanEval-164 suites:

- **GSM8K:** **243/250 (97.2%)**, **2 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)) — beats both the 104 GiB standard baseline (241/250) and SGLang FP8 DSpark (240/250).
- **Tool-call format checks:** **28/30 (93.3%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)) — matches the 104 GiB baseline's 28/30.
- **HumanEval pass@1:** **155/164 (94.5%)**, **7 truncated**, **0 errors** ([bench/humaneval.json](bench/humaneval.json)) — matches `ISTA IQ3_S` and beats both the 104 GiB standard baseline (154/164) and SGLang FP8 DSpark (149/164).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
