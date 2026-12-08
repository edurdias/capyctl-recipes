# GPT-OSS-20B MXFP4 on llama.cpp, 8 GiB (8×16k C8)

Measured through published CapyCTL 0.2.3 on a 16 GB RTX 4090 Laptop GPU with **8,430 MiB** pinned in a separate CUDA process (`cudaMalloc(8192 MiB)` + CUDA context), leaving **7,451 MiB (7.28 GiB)** of free physical VRAM before launch. Offloading **15 of 24 MoE layers** to host RAM (`--n-cpu-moe 15`) fits **8 concurrent 16,384-token `q8_0` KV slots** inside **7.05 GiB** (`7,222 MiB`, 226 MiB free under the 7.28 GiB ceiling).

For faster single-stream speed and 32k context under the same 8 GiB cap, see the companion [8 GiB 1×32k recipe](../gpt-oss-20b-mxfp4-8gib/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (8,430 MiB pinned externally → 7.28 GiB free VRAM), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`ggml-org/gpt-oss-20b-GGUF`](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF) at `41e8a94d15d62070b36cf4553a0250717ecf46b8`, `gpt-oss-20b-MXFP4.gguf` (11.28 GiB) |
| CapyCTL | `0.2.3` (`capyctl-0.2.3-linux-x86_64.tar.gz`), `capyctl start standalone` |
| Measured | 2026-12-08 |

## Run it

```bash
hf download ggml-org/gpt-oss-20b-GGUF gpt-oss-20b-MXFP4.gguf \
  --revision 41e8a94d15d62070b36cf4553a0250717ecf46b8 \
  --local-dir ~/models/gpt-oss-20b-MXFP4-GGUF
capyctl engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
capyctl deploy model --file deployment.yaml
capyctl start deployment gpt-oss-20b-8gib-8x16k --wait
```

## Measured through CapyCTL 0.2.3 (under 7.28 GiB free-VRAM cap)

All benchmarks use `temperature: 0` and `reasoning_effort: low`.

| | |
|---|---|
| Ready time, cold / warm | 8.68 s / 4.78 s |
| Decode, 0.5k / 2k / 8k / 15k prompt | 31.0 / 31.9 / 28.2 / 26.3 tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 15k | 574 / 668 / 840 / 856 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 15k | 0.873 / 3.04 / 9.61 / 17.7 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **27.1 / 26.8 / 35.4 / 38.2** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 28.3 / 14.0 / 9.35 / **4.83** tokens/s |
| TTFT p50 (1 / 2 / 4 / 8 streams) | 0.786 / 1.75 / 3.12 / 1.42 s |
| Peak GPU memory (`llama-server`) | **7.05 GiB** (`7,222 MiB`, 226 MiB free under the 7.28 GiB cap), against 7 GiB GPU and 20 GiB RAM reserved |

Full `capyctl-bench 0.3.1` output (2 runs/context point, 2 rounds/concurrency point): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Accuracy

Serves the identical pinned `gpt-oss-20b-MXFP4.gguf` checkpoint (`41e8a94d`) and `q8_0` KV setting qualified in the [16 GiB recipe](../gpt-oss-20b-mxfp4-16gib/#accuracy) (differing only in CPU vs. GPU placement of 15 MoE layers): **GSM8K 239/250 (95.6%, 0 truncated)**, **Tools 30/30**, **HumanEval 153/164 (93.3%, 0 truncated)**.
