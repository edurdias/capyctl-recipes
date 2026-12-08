# GPT-OSS-20B MXFP4 on llama.cpp, 12 GiB (8×16k C8)

Measured through published CapyCTL 0.2.3 on a 16 GB RTX 4090 Laptop GPU with **4,334 MiB** pinned in a separate CUDA process (`cudaMalloc(4096 MiB)` + CUDA context), leaving **11,547 MiB (11.28 GiB)** of free physical VRAM before launch. Offloading **5 of 24 MoE layers** to host RAM (`--n-cpu-moe 5`) makes room for **8 concurrent 16,384-token `q8_0` KV slots** inside **11.00 GiB** (`11,260 MiB`, 284 MiB free under the 11.28 GiB ceiling).

For faster single-stream speed (**86.9 tok/s** vs. 63.6 tok/s at 0.5k) and 32k context under the same 12 GiB cap, see the companion [12 GiB 1×32k recipe](../gpt-oss-20b-mxfp4-12gib/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (4,334 MiB pinned externally → 11.28 GiB free VRAM), 61 GiB RAM, x86_64 |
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
capyctl start deployment gpt-oss-20b-12gib-8x16k --wait
```

## Measured through CapyCTL 0.2.3 (under 11.28 GiB free-VRAM cap)

All benchmarks use `temperature: 0` and `reasoning_effort: low`.

| | |
|---|---|
| Ready time, cold / warm | 5.23 s / 4.15 s |
| Decode, 0.5k / 2k / 8k / 15k prompt | 63.6 / 64.8 / 55.9 / 53.1 tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 15k | 1,310 / 1,464 / 1,747 / 1,829 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 15k | 0.385 / 1.40 / 4.57 / 8.22 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **53.4 / 66.6 / 74.0 / 89.1** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 55.3 / 34.6 / 19.2 / **11.3** tokens/s |
| TTFT p50 (1 / 2 / 4 / 8 streams) | 0.348 / 0.637 / 1.06 / 0.696 s |
| Peak GPU memory (`llama-server`) | **11.00 GiB** (`11,260 MiB`, 284 MiB free under the 11.28 GiB cap), against 11 GiB GPU and 16 GiB RAM reserved |

Full `capyctl-bench 0.3.1` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Accuracy

Serves the identical pinned `gpt-oss-20b-MXFP4.gguf` checkpoint (`41e8a94d`) and `q8_0` KV setting qualified in the [16 GiB recipe](../gpt-oss-20b-mxfp4-16gib/#accuracy) (differing only in CPU vs. GPU placement of 5 MoE layers): **GSM8K 239/250 (95.6%, 0 truncated)**, **Tools 30/30**, **HumanEval 153/164 (93.3%, 0 truncated)**.
