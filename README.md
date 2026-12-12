# CapyCTL recipes

Deployment files for [CapyCTL](https://github.com/edurdias/capyctl), one per
engine, model and GPU, each measured through CapyCTL on the hardware it names.

A recipe is a directory with two files:

- `deployment.yaml`, which `capyctl deploy model --file` accepts as it is;
- `README.md`, which states the hardware, the engine and its exact version, the
  model and its pinned revision, the drafter if there is one, the commands from
  `capyctl engine add` to a first answer, and the numbers measured through
  CapyCTL, with the date and the CapyCTL version they were measured on.

Recipes hold configuration only: no container images or engine patches, and
no scripts except one that rebuilds a converted checkpoint a recipe serves (in
the recipe's `convert/`). CapyCTL runs the engine installation you already
have; see its [engine guide](https://github.com/edurdias/capyctl/blob/main/docs/guide/engines.md).

## Use one

1. Install CapyCTL and start it on the machine
   ([Run on one machine](https://github.com/edurdias/capyctl/blob/main/docs/guide/one-machine.md)).
2. Install the engine version the recipe names in a virtual environment, then
   register it with `capyctl engine add <venv>`.
3. `capyctl deploy model --file <recipe>/deployment.yaml`, then
   `capyctl start deployment <name> --wait`.

The recipe's README lists the exact commands and what they printed.

## Recipes by GPU VRAM tier

Measured recipes grouped by target GPU VRAM, showing single-stream (`C1`) and concurrent (`C4`–`C8`) choices where they differ:

| Model | 8 GiB | 12 GiB | 16 GiB | 24 GiB | 32–36 GiB | 48 GiB | 80+ GiB |
|---|---|---|---|---|---|---|---|
| **Flint 1.1** | [C1 Atomic](custom/flint-1.1-atomic/) | [C1 Atomic](custom/flint-1.1-atomic/) | [C1 Atomic](custom/flint-1.1-atomic/) · [C8 8×16k](llamacpp/flint-1.1-iq1m-16gib-8x16k/) | [C4 4×32k llama.cpp](llamacpp/flint-1.1-q3kxl-24gib-gb10/) | [C8, 32k ctx, shared KV](vllm/flint-1.1-nvfp4-32gib-gb10/) | [C8 8×64k vLLM](vllm/flint-1.1-nvfp4-48gib-gb10/) | [C8 8×128k vLLM](vllm/flint-1.1-nvfp4-gb10/) |
| **Qwen4-35B-A3B** | [C1 1×32k](llamacpp/qwen4-35b-a3b-iq1s-8gib/) · [C8 8×16k](llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k/) | [C1 / C8 8×16k](llamacpp/qwen4-35b-a3b-iq1s-12gib/) | [C1 / C4 / C8 8×32k](llamacpp/qwen4-35b-a3b-iq2s-16gib/) | [C8 8×16k / 8×32k](llamacpp/qwen4-35b-a3b-iq4xs-24gib/) | — | [C8 FP8 vLLM (Ada)](vllm/qwen4-35b-a3b-fp8-48gib/) · [C8 NVFP4+DFlash2](sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib/) | [C8 NVFP4+DFlash2](sglang/qwen4-35b-a3b-nvfp4-dflash2/) |
| **GPT-OSS-20B** | [C1 1×32k](llamacpp/gpt-oss-20b-mxfp4-8gib/) · [C8 8×16k](llamacpp/gpt-oss-20b-mxfp4-8gib-8x16k/) | [C1 1×32k](llamacpp/gpt-oss-20b-mxfp4-12gib/) · [C8 8×16k](llamacpp/gpt-oss-20b-mxfp4-12gib-8x16k/) | [C8 8×16k](llamacpp/gpt-oss-20b-mxfp4-16gib/) | [C8 vLLM 32k (BF16 KV)](vllm/gpt-oss-20b-mxfp4-24gib/) *(projected fit, 19.3 GiB on A100)* · [GB10](vllm/gpt-oss-20b-32gib-gb10/) | [C8 vLLM](vllm/gpt-oss-20b-32gib-gb10/) · [SGLang](sglang/gpt-oss-20b-32gib-gb10/) | — | [C16 vLLM CapyCTL](vllm/gpt-oss-20b-capyctl-gb10/) |
| **Qwen3.5-9B** | [C4 4×16k](llamacpp/qwen3.5-9b-q4kxl-8gib/) | [C8 vLLM AWQ FP8 KV](vllm/qwen3.5-9b-awq-12gib/) · [C8 8×16k / 8×32k llama.cpp](llamacpp/qwen3.5-9b-q4kxl-12gib/) | [C8 vLLM AWQ FP8 KV](vllm/qwen3.5-9b-awq-12gib/) · [C8 8×32k llama.cpp](llamacpp/qwen3.5-9b-q4kxl-12gib/deployment-8x32k.yaml) | — | — | — | — |
| **FrogNano-4B / Qwen3-4B** | [C8 MLX-4b](tensorfold/frognano-4b-mlx-4bit-rtx4090/) (7.3–9.9 GiB) | — | [C7 SGLang](sglang/frognano-4b-rtx4090/) · [vLLM](vllm/frognano-4b-rtx4090/) | [C8 vLLM Qwen3-4B](vllm/qwen3-4b-gb10/) | — | — | — |
| **Gemma 4 26B-A4B** | [C1 1×32k](llamacpp/gemma-4-26b-a4b-qat-8gib/) · [C8 8×16k](llamacpp/gemma-4-26b-a4b-qat-8gib-8x16k/) | [C1 1×32k](llamacpp/gemma-4-26b-a4b-qat-12gib/) · [C8 8×16k](llamacpp/gemma-4-26b-a4b-qat-12gib-8x16k/) | [C1 1×32k](llamacpp/gemma-4-26b-a4b-qat-16gib/) · [C8 8×16k](llamacpp/gemma-4-26b-a4b-qat-16gib-8x16k/) | [C8 QAT INT4 vLLM](vllm/gemma-4-26b-a4b-qat-int4-24gib/) *(projected fit, 20.6 GiB on RTX 6000 Ada)* · [C8 8×32k QAT llama.cpp](llamacpp/gemma-4-26b-a4b-qat-24gib/) *(projected fit, 18.7 GiB on GB10)* · [C4 NVFP4](vllm/gemma-4-26b-a4b-nvfp4-32gib-gb10/) | [C4 vLLM](vllm/gemma-4-26b-a4b-nvfp4-32gib-gb10/) · [SGLang](sglang/gemma-4-26b-a4b-nvfp4-32gib-gb10/) | [C8 FP8 vLLM (Ada)](vllm/gemma-4-26b-a4b-fp8-48gib/) | [C8 vLLM MTP3](vllm/gemma-4-26b-a4b-capyctl-nvfp4-gb10/) · [SGLang](sglang/gemma-4-26b-a4b-capyctl-nvfp4-gb10/) |
| **Inkling 2 Mini** | [C1 1×32k](llamacpp/inkling-2-mini-ora-8gib/) · [C4 4×16k](llamacpp/inkling-2-mini-ora-8gib-4x16k/) | [C1 1×32k](llamacpp/inkling-2-mini-ora-12gib/) · [C8 8×16k](llamacpp/inkling-2-mini-ora-12gib-8x16k/) | [C8 8×16k IQ3_S](llamacpp/inkling-2-mini-iq3s-16gib/) | [C8 8×16k Q4_K_XL llama.cpp](llamacpp/inkling-2-mini-q4kxl-24gib/) *(projected fit, 21.1 GiB on GB10)* | — | — | [C8 SGLang FP8](sglang/inkling-2-mini-capyctl-fp8-gb10/) |
| **Nemotron 3.5 Lightning 30B-A3B** | [C1 1×32k](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-8gib/) · [C8 8×16k](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-8gib-8x16k/) | [C1 1×32k](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-12gib/) · [C8 8×16k](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-12gib-8x16k/) | [C1 1×32k](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-16gib/) · [C8 8×16k](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-16gib-8x16k/) | [C1 TF MLX-4b](tensorfold/nemotron-3.5-lightning-30b-a3b-mlx-4bit-32gib-gb10/) (22.2 GiB) · [C4 vLLM](vllm/nemotron-3.5-lightning-30b-a3b-nvfp4-32gib-gb10/) (21.5 GiB GPU) | [C4 vLLM](vllm/nemotron-3.5-lightning-30b-a3b-nvfp4-32gib-gb10/) · [SGLang](sglang/nemotron-3.5-lightning-30b-a3b-nvfp4-32gib-gb10/) | — | — |
| **Qwen3.6-35B-A3B** | — *(GGUF failed gate; use Qwen4-35B)* | — *(GGUF failed gate; use Qwen4-35B)* | — *(GGUF failed gate; use Qwen4-35B)* | [C8 TF MLX-4b](tensorfold/qwen3.6-35b-a3b-mlx-4bit-32gib-gb10/) (23.8 GiB) | [C4 AWQ-4bit vLLM (Ada)](vllm/qwen3.6-35b-a3b-awq-32gib/) (25.4 GiB) · [C4 NVFP4 vLLM](vllm/qwen3.6-35b-a3b-nvfp4-32gib-gb10/) · [SGLang](sglang/qwen3.6-35b-a3b-nvfp4-32gib-gb10/) | [C8 FP8 vLLM (Ada)](vllm/qwen3.6-35b-a3b-fp8-48gib/) | [C8 vLLM DFlash2](vllm/qwen3.6-35b-a3b-capyctl-nvfp4-gb10/) |
| **Qwen3.8-27B** | — | — | — | [C8 8×16k Q4_K_M llama.cpp](llamacpp/qwen3.8-27b-q4km-24gib/) *(projected fit, 20.7 GiB on GB10)* | [C8 AWQ-INT4 vLLM (Ada)](vllm/qwen3.8-27b-awq-int4-32gib/) *(21.8 GiB peak on RTX 6000 Ada)* · [C2 TF DFlash2](tensorfold/qwen3.8-27b-nvfp4-32gib-gb10/) · [C4 vLLM](vllm/qwen3.8-27b-nvfp4-32gib-gb10/) · [C8 TF](tensorfold/qwen3.8-27b-nvfp4-gb10/) | [C8 FP8 vLLM (Ada)](vllm/qwen3.8-27b-fp8-48gib/) · [C8 vLLM DFlash2](vllm/qwen3.8-27b-capyctl-nvfp4-gb10/) (41.4 GiB GPU in [fanout](comparisons/qwen3.8-27b-fanout-vllm-rtx-pro-6000/)) | [C8–C22 SGLang](sglang/qwen3.8-27b-capyctl-nvfp4-gb10/) |
| **Gemma 4 31B** | — | — | — | [C2 2×32k QAT](llamacpp/gemma-4-31b-qat-24gib/) *(projected fit, 21.2 GiB on GB10)* | [C8 64k vLLM NVFP4](vllm/gemma-4-31b-nvfp4-32gib/) *(projected fit, 29.9 GiB on GB10)* · [C2 vLLM W4A16](vllm/gemma-4-31b-w4a16-32gib-gb10/) | [C8 131k vLLM FP8](vllm/gemma-4-31b-fp8-48gib/) *(projected fit, 43.6 GiB on GB10)* | [C16 131k vLLM FP8 BF16-KV](vllm/gemma-4-31b-fp8-96gib/) *(79.7 GiB on GB10; projected 96 GiB fit)* |
| **Nemotron 3.5 Bolt 74B-A9B** | — | — | — | — | [C1 262k+draft](llamacpp/nemotron-3.5-bolt-74b-a9b-24gb-gb10/) · [C8 8×32k](llamacpp/nemotron-3.5-bolt-74b-a9b-24gb-8x32k-gb10/) | — | — |
| **120B+ MoE** | — | — | — | — | — | — | [GPT-OSS-120B (80 GiB BF16 KV)](vllm/gpt-oss-120b-mxfp4-80gib/) · [GPT-OSS-120B GB10](vllm/gpt-oss-120b-capyctl-gb10/) · [Nemotron Super](sglang/nemotron-3.5-super-vl-120b-a12b-mtp-gb10/) · [Qwen3.8-Flash-Next](sglang/qwen3.8-flash-next-nvfp4-gb10/) · [GLM-5.3-Flash 1×GB10](llamacpp/glm-5.3-flash-q2kxl-gb10/) · [GLM-5.3-Flash 2×GB10](vllm/glm-5.3-flash-nvfp4-2xgb10/) · [Hy4-Flash 1×GB10](llamacpp/hy4-flash-iq3me4-gb10/) |
| **Decision models** | [Julia-1](llamacpp/julia-1-gb10/) (1.4 GiB) · [Clef-Flash Q4_K_M](llamacpp/clef-flash-q4km-8gib/) (6.79 GiB) | [Clef-Flash Q8_0](llamacpp/clef-flash-q8-12gib/) (9.83 GiB / 10.78 GiB 8k) | [Clef-Flash GB10](llamacpp/clef-flash-gb10/) (15.8 GiB) | [Clef Q4_K_M](llamacpp/clef-q4km-24gib/) *(projected fit, 19.4 GiB @ 4k on GB10)* | [Clef Q6_K](llamacpp/clef-q6k-32gib/) *(projected fit, 29.3 GiB on GB10)* · [Kev-4B](llamacpp/kev-4b-gb10/) · [Basal](custom/basal-2.0-4.5b-gb10/) · [Clef Q8_0](llamacpp/clef-gb10/) | [Clef-Flash SGLang](sglang/clef-flash-capyctl-mixed-gb10/) | [Clef SGLang](sglang/clef-gb10/) |

## Recipes

| Recipe | Engine | Model | Hardware | Decode, one stream | Measured |
|---|---|---|---|---|---|
| [llamacpp/hy4-flash-iq3me4-gb10](llamacpp/hy4-flash-iq3me4-gb10/) | llama.cpp `v1.1.0` (`1715275`) | Hy4-Flash `IQ3_M-E4` GGUF (`Xylolabs`, 3-bit MoE + 4-bit Engram, `Q8_0` KV, `1×64k`) | 1× GB10 128 GB (`110.074 GiB` max sampled unified memory) | 17.9–10.9 tok/s across 0.5k–30k context (`475–659 tok/s` prefill; `17.9` C1 512-tok agg); GSM8K 242/250 (96.8%), tools 28/30 (93.3%), HumanEval 159/164 (97.0%; 159/160 non-truncated), 6/6 contract | 2026-12-12 |
| [llamacpp/clef-q4km-24gib](llamacpp/clef-q4km-24gib/) | llama.cpp `1.1.0` (`1715275`) | Clef (27B decision model) `Q4_K_M` GGUF (`ggml-org/Clef-GGUF`, `context_length: 16384`, `--ubatch-size 4096`, `20GiB`, full GPU) | Projected 24 GiB discrete fit (measured on 1x GB10; 19.38 GiB at shipped 4k / 23.45 GiB in separate 8k eval run) | Decisions (GB10, 8k eval run): 399 ms p50 (1q 200t); 0.43 req/s; beats BF16 gold on 4/6 suites (API-Bank 91.7%, BoolQ 92.8%, Typed Decisions 72.2%); 97.68% 5-suite BF16 top-1 agreement (below 99% target) | 2026-12-11 |
| [llamacpp/clef-q6k-32gib](llamacpp/clef-q6k-32gib/) | llama.cpp `1.1.0` (`1715275`) | Clef (27B decision model) `Q6_K` GGUF (`bartowski/Cloudflare_clef-GGUF`, `context_length: 16384`, `--ubatch-size 10240`, `30100MiB`, full GPU) | Projected 32 GiB discrete fit (measured on 1x GB10; 29.30 GiB observed GPU alloc) | Decisions (GB10): 491 ms p50 (1q 200t); 0.36 req/s; API-Bank 91.5%, BoolQ 92.6%, Typed Decisions 72.5%; 98.79% 5-suite BF16 top-1 agreement (below 99% target; 8 fewer BF16 matches than Q8_0, differing from Q8_0 on 48/3,704 rows) | 2026-12-11 |
| [llamacpp/inkling-2-mini-q4kxl-24gib](llamacpp/inkling-2-mini-q4kxl-24gib/) | llama.cpp `1.1.0` (`1715275`) | Inkling 2 Mini `UD-Q4_K_XL` GGUF (`--reasoning-effort none`, `q8_0` KV, 8×16k, all-GPU, `22GiB`) | Projected 24 GiB discrete fit (measured on 1x GB10; 21.14 GiB observed GPU alloc) | 39.3–36.2 tokens/s on GB10 across 0.5k–15k context (86.6 tokens/s at 8 streams; GSM8K 242/250, tools 28/30, 6/6 contract) | 2026-12-11 |
| [llamacpp/gemma-4-26b-a4b-qat-24gib](llamacpp/gemma-4-26b-a4b-qat-24gib/) | llama.cpp `1.1.0` (`1715275`) | Gemma 4 26B-A4B official QAT `Q4_0` GGUF (`--reasoning off`, `q8_0` KV, 8×32k, all-GPU, `22GiB`) | Projected 24 GiB discrete fit (measured on 1x GB10; 18.69 GiB observed GPU alloc) | 74.0–48.1 tokens/s on GB10 across 0.5k–30k context (186 tokens/s at 8 streams; GSM8K 242/250, tools 30/30, 6/6 contract) | 2026-12-11 |
| [llamacpp/qwen3.8-27b-q4km-24gib](llamacpp/qwen3.8-27b-q4km-24gib/) | llama.cpp `1.1.0` (`1715275`) | Qwen3.8-27B `UD-Q4_K_M` GGUF (`q8_0` KV, 8×16k, all-GPU, `22GiB`) | Projected 24 GiB discrete fit (measured on 1x GB10; 20.67 GiB observed GPU alloc) | 12.5–12.1 tokens/s on GB10 across 0.5k–15k context (78.5 tokens/s at 8 streams; GSM8K 242/250, tools 29/30, 6/6 contract) | 2026-12-11 |
| [llamacpp/gemma-4-31b-qat-24gib](llamacpp/gemma-4-31b-qat-24gib/) | llama.cpp `1.1.0` (`1715275`) | Gemma 4 31B official QAT `Q4_0` GGUF (`--reasoning off`, `q8_0` KV, 2×32k, full GPU, `22400MiB`) | Projected 24 GiB discrete fit (measured on 1x GB10; 21.19 GiB observed GPU alloc) | 11.8–8.77 tokens/s on GB10 across 0.5k–30k context (22.8 tokens/s at 2 streams; GSM8K 244/250, tools 30/30, 6/6 contract) | 2026-12-11 |
| [vllm/gemma-4-31b-nvfp4-32gib](vllm/gemma-4-31b-nvfp4-32gib/) | vLLM `0.34.0` | Gemma 4 31B NVFP4 (`RedHatAI/gemma-4-31B-it-NVFP4`, FP8 KV 8 GiB, 64k ctx, C8) | Projected 32 GiB discrete fit (measured on 1x GB10; 29.85 GiB observed GPU alloc; see README for discrete reserve override) | 10.7–9.35 tokens/s on GB10 across 0.5k–60k context (84.0 tokens/s at 8 streams; 19.3 s TTFT at 32k; GSM8K 246/250, tools 30/30, 6/6 contract) | 2026-12-11 |
| [vllm/gemma-4-31b-fp8-48gib](vllm/gemma-4-31b-fp8-48gib/) | vLLM `0.34.0` | Gemma 4 31B FP8-dynamic (`RedHatAI/gemma-4-31B-it-FP8-dynamic`, FP8 KV 12 GiB, 131k ctx, C8) | Projected 48 GiB discrete fit (measured on 1x GB10; 43.62 GiB observed GPU alloc; see README for discrete reserve override) | 6.63–6.07 tokens/s on GB10 across 0.5k–64k context (52.4 tokens/s at 8 streams; GSM8K 246/250, tools 30/30, 6/6 contract including 91k retrieval) | 2026-12-11 |
| [vllm/gemma-4-31b-fp8-96gib](vllm/gemma-4-31b-fp8-96gib/) | vLLM `0.34.0` | Gemma 4 31B FP8-dynamic (`RedHatAI/gemma-4-31B-it-FP8-dynamic`, unquantized BF16 KV 48 GiB, 131k ctx, C16) | 1x GB10 128 GB (managed limit 108 GiB; 79.66 GiB observed GPU alloc; projected 96 GiB discrete fit) | 6.52–5.53 tokens/s on GB10 across 0.5k–64k context (93.3 tokens/s at 16 streams; GSM8K 246/250, tools 30/30, 6/6 contract including 91k retrieval) | 2026-12-11 |
| [vllm/qwen3.5-9b-awq-12gib](vllm/qwen3.5-9b-awq-12gib/) | vLLM 0.35.0 | Qwen3.5-9B AWQ-4bit (`cyankiwi`, text-only, 2 GiB FP8 KV = `98,304` tok, 32k context, C8, prefix caching, `11200MiB`) | Projected 12 GiB discrete Ada+ fit (measured on RTX 4090 Laptop 16 GB, `10.81 GiB` peak) | 84.0–78.3 tokens/s across 0.5k–30k context (570 tokens/s agg / 73.9 per stream at 8 streams; GSM8K 175/250, tools 30/30, HumanEval 154/164) | 2026-12-11 |
| [vllm/qwen4-35b-a3b-fp8-48gib](vllm/qwen4-35b-a3b-fp8-48gib/) | vLLM nightly `0.35.0rc1.dev836+gc9f30c6eb` (CapyCTL 0.3.2+) | Qwen4-35B-A3B FP8 (`Qwen/Qwen4-35B-A3B-FP8`, text-only, FP8 KV, 65k, C8, PLE offloaded to host RAM) | 1x NVIDIA RTX 6000 Ada 48 GB (SM89, 41.4 GiB peak VRAM) | 122–119 tokens/s flat across 0.5k–60k (482 tokens/s aggregate at 8 streams; GSM8K 241/250, tools 29/30) | 2026-12-11 |
| [vllm/qwen3.8-27b-awq-int4-32gib](vllm/qwen3.8-27b-awq-int4-32gib/) | vLLM 0.34.0 | Qwen3.8-27B AWQ-INT4 (`cyankiwi/Qwen3.8-27B-AWQ-INT4`, text-only, FP8 KV, 32k, C8) | 32 GiB+ SM89+ target (measured on NVIDIA RTX 6000 Ada 48 GB, 21.8 GiB peak) | 47.7–45.3 tokens/s on RTX 6000 Ada across 0.5k–30k (341 tokens/s aggregate at 8 streams; GSM8K 244/250, tools 30/30) | 2026-12-11 |
| [vllm/qwen3.8-27b-fp8-48gib](vllm/qwen3.8-27b-fp8-48gib/) | vLLM 0.34.0 | Qwen3.8-27B FP8 (`Qwen/Qwen3.8-27B-FP8`, text-only, FP8 KV, 65k, C8) | 1x NVIDIA RTX 6000 Ada 48 GB (SM89, 37.5 GiB peak) | 30.4–28.5 tokens/s across 0.5k–60k (226 tokens/s aggregate at 8 streams; GSM8K 243/250, tools 30/30) | 2026-12-11 |
| [vllm/qwen3.6-35b-a3b-fp8-48gib](vllm/qwen3.6-35b-a3b-fp8-48gib/) | vLLM 0.34.0 | Qwen3.6-35B-A3B FP8 (`Qwen/Qwen3.6-35B-A3B-FP8`, text-only, FP8 KV, 65k, C8, `qwen3_coder` parser) | 1x NVIDIA RTX 6000 Ada 48 GB (SM89, 38.8 GiB peak) | 176–158 tokens/s across 0.5k–60k (589 tokens/s aggregate at 8 streams; GSM8K 229/250 at 8k cap, tools 30/30) | 2026-12-11 |
| [vllm/qwen3.6-35b-a3b-awq-32gib](vllm/qwen3.6-35b-a3b-awq-32gib/) | vLLM 0.34.0 | Qwen3.6-35B-A3B AWQ-4bit (`cyankiwi/Qwen3.6-35B-A3B-AWQ-4bit`, text-only, FP8 KV, 32k, C4) | 32–48 GiB SM89 Ada target (measured on NVIDIA RTX 6000 Ada 48 GB, 25.4 GiB peak) | 150–143 tokens/s on RTX 6000 Ada across 0.5k–30k (427 tokens/s aggregate at 4 streams; GSM8K 227/250 at 8k cap, tools 30/30) | 2026-12-11 |
| [vllm/gemma-4-26b-a4b-qat-int4-24gib](vllm/gemma-4-26b-a4b-qat-int4-24gib/) | vLLM 0.34.0 | Gemma 4 26B-A4B QAT AWQ-INT4 (`cyankiwi/gemma-4-26B-A4B-it-qat-AWQ-INT4`, text-only, FP8 KV, 32k, C8) | Projected 24 GiB SM89 Ada fit (`request: 21200MiB`, measured on NVIDIA RTX 6000 Ada 48 GB, 20.6 GiB peak) | 162–135 tokens/s on RTX 6000 Ada across 0.5k–30k (694 tokens/s aggregate at 8 streams; GSM8K 241/250, tools 30/30) | 2026-12-11 |
| [vllm/gemma-4-26b-a4b-fp8-48gib](vllm/gemma-4-26b-a4b-fp8-48gib/) | vLLM 0.34.0 | Gemma 4 26B-A4B FP8 (`RedHatAI/gemma-4-26B-A4B-it-FP8-dynamic`, text-only, FP8 KV, 65k, C8) | 1x NVIDIA RTX 6000 Ada 48 GB (SM89, 34.0 GiB peak) | 141–116 tokens/s across 0.5k–60k (504 tokens/s aggregate at 8 streams; GSM8K 243/250, tools 30/30) | 2026-12-11 |
| [llamacpp/clef-flash-q8-12gib](llamacpp/clef-flash-q8-12gib/) | llama.cpp `8b8662c` | Clef-Flash (decision model), `Q8_0` GGUF (`--ubatch-size 4096` full GPU, `10GiB`; companion `deployment-8k.yaml` with 12 blocks on CPU, `11200MiB`) | 12 GiB discrete target (tested on RTX 4090 Laptop 16 GB, 9.83 GiB / 10.78 GiB peak, under driver-reported standalone limit) | Decisions: 84.7 / 87.6 ms p50 / p95 (1q 200t); 2.14–2.16 req/s (6.41–6.47 q/s) C1–C8; 99.263% held-out BF16 agreement (5,255/5,294; API-Bank 472/508 = 92.91%, measured in separate 8k 8-block run at 11.54 GiB) | 2026-12-11 |
| [llamacpp/clef-flash-q4km-8gib](llamacpp/clef-flash-q4km-8gib/) | llama.cpp `8b8662c` | Clef-Flash (decision model), `Q4_K_M` GGUF (`--ubatch-size 4096`, 5 blocks on CPU, `7100MiB`) | 8 GiB discrete target (tested on RTX 4090 Laptop 16 GB, 6.79 GiB peak, under driver-reported standalone limit) | Decisions: 171 / 176 ms p50 / p95 (1q 200t); 1.76–1.78 req/s (5.28–5.33 q/s) C1–C8; 97.677% held-out BF16 agreement (5,171/5,294; API-Bank 470/508, measured in separate 8k full-GPU run at 11.28 GiB; below 99% target) | 2026-12-11 |
| [vllm/gpt-oss-120b-mxfp4-80gib](vllm/gpt-oss-120b-mxfp4-80gib/) | vLLM 0.34.0 | GPT-OSS-120B native MXFP4 (`openai/gpt-oss-120b`, BF16 KV, 131k context, C8, prefix caching) | 1x NVIDIA A100-SXM4-80GB (SM80 Ampere, 73.8 GiB peak) | 170 tokens/s at 0.5k (576 tokens/s aggregate at 8 streams; GSM8K 240/250, tools 30/30) | 2026-12-11 |
| [vllm/gpt-oss-20b-mxfp4-24gib](vllm/gpt-oss-20b-mxfp4-24gib/) | vLLM 0.34.0 | GPT-OSS-20B native MXFP4 (`openai/gpt-oss-20b`, BF16 KV, 32k context, C8, prefix caching) | Projected 24 GiB discrete Ampere fit (measured on NVIDIA A100-SXM4-80GB, 19.3 GiB peak) | 242 tokens/s at 0.5k on A100 (991 tokens/s aggregate at 8 streams; GSM8K 240/250, tools 29/30) | 2026-12-11 |
| [vllm/glm-5.3-flash-nvfp4-2xgb10](vllm/glm-5.3-flash-nvfp4-2xgb10/) | vLLM `0.34.0` | GLM-5.3-Flash NVFP4 (`RedHatAI`) + native `glm5_next_mtp` (`k=3`), `TP=2, PP=1`, C8, 64k per request, shared KV (`398,998` tokens = `6.09×` 64k) | 2× GB10 128 GB (200GbE dual-rail RoCE, `104.1 GiB`/host max observed) | 27.7–33.6 tok/s across 1k–48k context (`31.8` short C1; `75.7` short C8 agg; `66.2` 10.6k C8 agg); GSM8K 244/250 (97.6%), tools 30/30 | 2026-12-11 |
| [llamacpp/glm-5.3-flash-q2kxl-gb10](llamacpp/glm-5.3-flash-q2kxl-gb10/) | llama.cpp `v1.1.0` (`1715275`) | GLM-5.3-Flash `UD-Q2_K_XL` GGUF (`unsloth`), all layers on GPU, `Q8_0` KV, `4×32k` | 1× GB10 128 GB (`101.5 GiB` max observed) | 18.7–17.7 tok/s across 1k–24k context (`18.8` short C1; `33.3` short C4 agg); GSM8K 243/250 (97.2%), tools 30/30, HumanEval 145/164 (`145/147` non-truncated) | 2026-12-11 |
| [vllm/flint-1.1-nvfp4-gb10](vllm/flint-1.1-nvfp4-gb10/) | vLLM 0.34.0 | Flint 1.1 NVFP4 (`RecursiveSI/flint-v1.1-nvfp4`), 8 streams × 128k, 40 GiB BF16 KV | 1x GB10 (managed limit 90 GiB, 62.95 GiB peak) | 110 tokens/s at one stream on varied prompts (337 aggregate / 42.8 per stream at 8 streams); GSM8K 237/250, tools 28/30 | 2026-12-10 |
| [vllm/flint-1.1-nvfp4-48gib-gb10](vllm/flint-1.1-nvfp4-48gib-gb10/) | vLLM 0.34.0 | Flint 1.1 NVFP4 (`RecursiveSI/flint-v1.1-nvfp4`), 8 streams × 64k, 20 GiB BF16 KV | 1x GB10, sized for 48 GiB (42.95 GiB peak) | 111 tokens/s at one stream on varied prompts (340 aggregate / 43.2 per stream at 8 streams; 40.2 on 30k prompts); GSM8K 237/250, tools 28/30 | 2026-12-10 |
| [vllm/flint-1.1-nvfp4-32gib-gb10](vllm/flint-1.1-nvfp4-32gib-gb10/) | vLLM 0.34.0 | Flint 1.1 NVFP4 (`RecursiveSI/flint-v1.1-nvfp4`), 8 streams, 32k context per request, 8 GiB BF16 KV (shared pool) | 1x GB10, sized for 32 GiB (30.94 GiB peak) | 111 tokens/s at one stream on varied prompts (334 aggregate / 42.4 per stream at 8 streams; 40.6 on 30k prompts); GSM8K 237/250, tools 27/30 | 2026-12-10 |
| [llamacpp/flint-1.1-q3kxl-24gib-gb10](llamacpp/flint-1.1-q3kxl-24gib-gb10/) | llama.cpp `v1.1.0` (`1715275`) | Flint 1.1 `UD-Q3_K_XL` GGUF, all layers on the GPU, Q8 KV, 4×32k | 1x GB10, sized for 24 GiB (20.00 GiB peak) | 77.3 tokens/s at one stream on varied prompts (189 aggregate / 48.8 per stream at 4 streams); GSM8K 237/250, tools 27/30 | 2026-12-10 |
| [custom/flint-1.1-atomic](custom/flint-1.1-atomic/) | Atomic Engine `0.1.66` (custom engine) | Flint 1.1 `UD-IQ3_XXS` GGUF (variants with `UD-Q3_K_XL`), one stream, 32k context, experts outside VRAM in host RAM | 8, 12 and 16 GiB targets (tested on RTX 4090 Laptop 16 GB, VRAM-pinned for 8 & 12 GiB) | 89.9 / 111 / 145 tokens/s on varied prompts at 8 / 12 / 16 GiB (96–177 across 0.5k–30k prompts); GSM8K 242/250, tools 29/30 | 2026-12-09 |
| [llamacpp/flint-1.1-iq1m-16gib-8x16k](llamacpp/flint-1.1-iq1m-16gib-8x16k/) | llama.cpp `8b8662c` | Flint 1.1 `UD-IQ1_M` GGUF, all layers on the GPU, Q8 KV, 8×16k | 16 GiB target (tested on RTX 4090 Laptop 16 GB, 13.32 GiB peak) | 151 tokens/s at one stream on varied prompts (aggregate 495 tokens/s at 8 streams); GSM8K 234/250, tools 29/30 | 2026-12-09 |
| [llamacpp/gemma-4-26b-a4b-qat-16gib](llamacpp/gemma-4-26b-a4b-qat-16gib/) | llama.cpp `8b8662c` | Gemma 4 26B-A4B official QAT `Q4_0` GGUF (`--reasoning off`, Q8 KV, 1×32k, full GPU) | 16 GiB target (tested on RTX 4090 Laptop 16 GB) | 126–92.1 tokens/s across 0.5k–30k context (128 tok/s 512-tok, 14.45 GiB peak; GSM8K 242/250, tools 30/30, HumanEval 160/164) | 2026-12-08 |
| [llamacpp/gemma-4-26b-a4b-qat-16gib-8x16k](llamacpp/gemma-4-26b-a4b-qat-16gib-8x16k/) | llama.cpp `8b8662c` | Gemma 4 26B-A4B official QAT `Q4_0` GGUF (`--n-cpu-moe 5`, `--reasoning off`, Q8 KV, 8×16k) | 16 GiB target (tested on RTX 4090 Laptop 16 GB) | 70.0–25.7 tokens/s (37.2 → 115 tokens/s at 8×16k, 15.02 GiB peak) | 2026-12-08 |
| [llamacpp/gemma-4-26b-a4b-qat-12gib](llamacpp/gemma-4-26b-a4b-qat-12gib/) | llama.cpp `8b8662c` | Gemma 4 26B-A4B official QAT `Q4_0` GGUF (`--n-cpu-moe 10`, `--reasoning off`, Q8 KV, 1×32k) | 12 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 11.28 GiB) | 41.5–40.5 tokens/s across 0.5k–30k context (10.71 GiB peak under 11.28 GiB cap) | 2026-12-08 |
| [llamacpp/gemma-4-26b-a4b-qat-12gib-8x16k](llamacpp/gemma-4-26b-a4b-qat-12gib-8x16k/) | llama.cpp `8b8662c` | Gemma 4 26B-A4B official QAT `Q4_0` GGUF (`--n-cpu-moe 16`, `--reasoning off`, Q8 KV, 8×16k) | 12 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 11.28 GiB) | 39.1–37.5 tokens/s (37.2 → 68.1 tokens/s at 8×16k, 10.64 GiB peak under 11.28 GiB cap) | 2026-12-08 |
| [llamacpp/gemma-4-26b-a4b-qat-8gib](llamacpp/gemma-4-26b-a4b-qat-8gib/) | llama.cpp `8b8662c` | Gemma 4 26B-A4B official QAT `Q4_0` GGUF (`--n-cpu-moe 20`, `--reasoning off`, Q8 KV, 1×32k) | 8 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 7.28 GiB) | 31.1–28.0 tokens/s across 0.5k–30k context (6.72 GiB peak under 7.28 GiB cap) | 2026-12-08 |
| [llamacpp/gemma-4-26b-a4b-qat-8gib-8x16k](llamacpp/gemma-4-26b-a4b-qat-8gib-8x16k/) | llama.cpp `8b8662c` | Gemma 4 26B-A4B official QAT `Q4_0` GGUF (`--n-cpu-moe 26`, `--reasoning off`, Q8 KV, 8×16k) | 8 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 7.28 GiB) | 27.6–25.6 tokens/s (29.6 → 42.2 tokens/s at 8×16k, 6.65 GiB peak under 7.28 GiB cap) | 2026-12-08 |
| [llamacpp/inkling-2-mini-iq3s-16gib](llamacpp/inkling-2-mini-iq3s-16gib/) | llama.cpp `8b8662c` | Inkling 2 Mini ISTA `IQ3_S` GGUF (`--reasoning-effort none`, Q8 KV, 8×16k, full GPU) | 16 GiB target (tested on RTX 4090 Laptop 16 GB) | 91.3–85.7 tokens/s (89.4 → 231 tokens/s at 8×16k, 13.96 GiB peak; GSM8K 242/250, tools 28/30, HumanEval 155/164) | 2026-12-08 |
| [llamacpp/inkling-2-mini-ora-12gib](llamacpp/inkling-2-mini-ora-12gib/) | llama.cpp `8b8662c` | Inkling 2 Mini Ora `2.6bpw` GGUF (`--reasoning-effort none`, Q8 KV, 1×32k, full GPU) | 12 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 11.28 GiB) | 94.1–82.4 tokens/s across 0.5k–30k context (8.87 GiB peak; GSM8K 243/250, tools 28/30, HumanEval 155/164) | 2026-12-08 |
| [llamacpp/inkling-2-mini-ora-12gib-8x16k](llamacpp/inkling-2-mini-ora-12gib-8x16k/) | llama.cpp `8b8662c` | Inkling 2 Mini Ora `2.6bpw` GGUF (`--n-cpu-moe 3`, `--reasoning-effort none`, Q8 KV, 8×16k) | 12 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 11.28 GiB) | 60.0–59.4 tokens/s (60.8 → 112 tokens/s at 8×16k, 10.94 GiB peak under 11.28 GiB cap) | 2026-12-08 |
| [llamacpp/inkling-2-mini-ora-8gib](llamacpp/inkling-2-mini-ora-8gib/) | llama.cpp `8b8662c` | Inkling 2 Mini Ora `2.6bpw` GGUF (loop-preserving `--override-tensor`, Q8 KV, 1×32k) | 8 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 7.28 GiB) | 32.8–30.2 tokens/s across 0.5k–30k context (6.44 GiB peak under 7.28 GiB cap) | 2026-12-08 |
| [llamacpp/inkling-2-mini-ora-8gib-4x16k](llamacpp/inkling-2-mini-ora-8gib-4x16k/) | llama.cpp `8b8662c` | Inkling 2 Mini Ora `2.6bpw` GGUF (loop-preserving `--override-tensor`, Q8 KV, 4×16k) | 8 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 7.28 GiB) | 31.1–30.3 tokens/s (29.4 → 41.0 tokens/s at 4×16k, 6.67 GiB peak under 7.28 GiB cap) | 2026-12-08 |
| [llamacpp/nemotron-3.5-lightning-30b-a3b-q4-16gib](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-16gib/) | llama.cpp `8b8662c` | Nemotron 3.5 Lightning 30B-A3B `Q4_0` GGUF (`--n-cpu-moe 11`, Q8 KV, 1×32k) | 16 GiB target (tested on RTX 4090 Laptop 16 GB) | 76.1–69.7 tokens/s across 0.5k–30k context (14.82 GiB peak) | 2026-12-08 |
| [llamacpp/nemotron-3.5-lightning-30b-a3b-q4-16gib-8x16k](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-16gib-8x16k/) | llama.cpp `8b8662c` | Nemotron 3.5 Lightning 30B-A3B `Q4_0` GGUF (`--n-cpu-moe 14`, Q8 KV, 8×16k) | 16 GiB target (tested on RTX 4090 Laptop 16 GB) | 72.0–67.3 tokens/s (68.7 → 130 tokens/s at 8×16k, 14.75 GiB peak; tools 30/30, HumanEval 158/164, GSM8K 233/250) | 2026-12-08 |
| [llamacpp/nemotron-3.5-lightning-30b-a3b-q4-12gib](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-12gib/) | llama.cpp `8b8662c` | Nemotron 3.5 Lightning 30B-A3B `Q4_0` GGUF (`--n-cpu-moe 25`, Q8 KV, 1×32k) | 12 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 11.28 GiB) | 52.4–49.8 tokens/s across 0.5k–30k context (10.80 GiB peak under 11.28 GiB cap) | 2026-12-08 |
| [llamacpp/nemotron-3.5-lightning-30b-a3b-q4-12gib-8x16k](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-12gib-8x16k/) | llama.cpp `8b8662c` | Nemotron 3.5 Lightning 30B-A3B `Q4_0` GGUF (`--n-cpu-moe 28`, Q8 KV, 8×16k) | 12 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 11.28 GiB) | 50.0–48.7 tokens/s (46.8 → 81.7 tokens/s at 8×16k, 10.74 GiB peak under 11.28 GiB cap) | 2026-12-08 |
| [llamacpp/nemotron-3.5-lightning-30b-a3b-q4-8gib](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-8gib/) | llama.cpp `8b8662c` | Nemotron 3.5 Lightning 30B-A3B `Q4_0` GGUF (`--n-cpu-moe 39`, Q8 KV, 1×32k) | 8 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 7.28 GiB) | 39.8–39.8 tokens/s flat across 0.5k–30k context (6.79 GiB peak under 7.28 GiB cap) | 2026-12-08 |
| [llamacpp/nemotron-3.5-lightning-30b-a3b-q4-8gib-8x16k](llamacpp/nemotron-3.5-lightning-30b-a3b-q4-8gib-8x16k/) | llama.cpp `8b8662c` | Nemotron 3.5 Lightning 30B-A3B `Q4_0` GGUF (`--n-cpu-moe 41`, Q8 KV, 8×16k) | 8 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 7.28 GiB) | 41.4–39.6 tokens/s (36.9 → 59.4 tokens/s at 8×16k, 6.72 GiB peak under 7.28 GiB cap) | 2026-12-08 |
| [llamacpp/gpt-oss-20b-mxfp4-16gib](llamacpp/gpt-oss-20b-mxfp4-16gib/) | llama.cpp `8b8662c` | GPT-OSS-20B `MXFP4` GGUF (`ggml-org/gpt-oss-20b-GGUF`, Q8 KV, 8×16k, full GPU) | 16 GiB target (tested on RTX 4090 Laptop 16 GB) | 151 tokens/s at 0.5k (146 → 324 tokens/s at 8 streams, 12.95 GiB peak; GSM8K 239/250, tools 30/30, HumanEval 153/164) | 2026-12-08 |
| [llamacpp/gpt-oss-20b-mxfp4-12gib](llamacpp/gpt-oss-20b-mxfp4-12gib/) | llama.cpp `8b8662c` | GPT-OSS-20B `MXFP4` GGUF (`--n-cpu-moe 2`, Q8 KV, 1×32k) | 12 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 11.28 GiB) | 86.9–72.6 tokens/s across 0.5k–30k context (83.2 tokens/s 512-tok; 10.85 GiB peak under 11.28 GiB cap) | 2026-12-08 |
| [llamacpp/gpt-oss-20b-mxfp4-12gib-8x16k](llamacpp/gpt-oss-20b-mxfp4-12gib-8x16k/) | llama.cpp `8b8662c` | GPT-OSS-20B `MXFP4` GGUF (`--n-cpu-moe 5`, Q8 KV, 8×16k) | 12 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 11.28 GiB) | 63.6–53.1 tokens/s (53.4 → 89.1 tokens/s at 8×16k; 11.00 GiB peak under 11.28 GiB cap) | 2026-12-08 |
| [llamacpp/gpt-oss-20b-mxfp4-8gib](llamacpp/gpt-oss-20b-mxfp4-8gib/) | llama.cpp `8b8662c` | GPT-OSS-20B `MXFP4` GGUF (`--n-cpu-moe 12`, Q8 KV, 1×32k) | 8 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 7.28 GiB) | 31.5–29.6 tokens/s across 0.5k–30k context (30.1 tokens/s 512-tok; 6.90 GiB peak under 7.28 GiB cap) | 2026-12-08 |
| [llamacpp/gpt-oss-20b-mxfp4-8gib-8x16k](llamacpp/gpt-oss-20b-mxfp4-8gib-8x16k/) | llama.cpp `8b8662c` | GPT-OSS-20B `MXFP4` GGUF (`--n-cpu-moe 15`, Q8 KV, 8×16k) | 8 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 7.28 GiB) | 31.0–26.3 tokens/s (27.1 → 38.2 tokens/s at 8×16k; 7.05 GiB peak under 7.28 GiB cap) | 2026-12-08 |
| [llamacpp/qwen3.5-9b-q4kxl-12gib](llamacpp/qwen3.5-9b-q4kxl-12gib/) | llama.cpp `8b8662c` | Qwen3.5-9B `UD-Q4_K_XL` GGUF (Q8 KV, 8×16k / 8×32k, full GPU) | 12–16 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 11.28 GiB) | 81.1–77.3 tokens/s (379 tokens/s at 8×16k @ 8.41 GiB; 378 tokens/s at 8×32k @ 11.05 GiB; tools 30/30, HumanEval 152/164) | 2026-12-08 |
| [llamacpp/qwen3.5-9b-q4kxl-8gib](llamacpp/qwen3.5-9b-q4kxl-8gib/) | llama.cpp `8b8662c` | Qwen3.5-9B `UD-Q4_K_XL` GGUF (Q8 KV, 4×16k, full GPU) | 8 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 7.28 GiB) | 81.7–76.6 tokens/s (80.9 → 236 tokens/s at 4×16k; 6.90 GiB peak under 7.28 GiB cap) | 2026-12-08 |
| [sglang/qwen4-35b-a3b-nvfp4-dflash2](sglang/qwen4-35b-a3b-nvfp4-dflash2/) | SGLang `b69214f35` (PR #55182) | Qwen4-35B-A3B NVFP4 (`RadixArk/Qwen4-35B-A3B-NVFP4`), DFlash2 drafts, 8 running requests | Tested on 1x GB10 (managed limit 100 GiB) | 74.9 tokens/s (205 tokens/s at 8 streams; 62.0 tokens/s at 64k context; GSM8K 244/250) | 2026-12-08 |
| [sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib](sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib/) | SGLang `b69214f35` (PR #55182) | Qwen4-35B-A3B NVFP4 (`RadixArk/Qwen4-35B-A3B-NVFP4`), DFlash2 drafts, PLE offload, 8 running requests | 48 GiB target (tested on 1x GB10; 41.5 GiB GPU alloc) | 60.2 tokens/s (162 tokens/s at 8 streams; GSM8K 245/250) | 2026-12-08 |
| [llamacpp/qwen4-35b-a3b-iq4xs-24gib](llamacpp/qwen4-35b-a3b-iq4xs-24gib/) | llama.cpp `74e7f44` | Qwen4-35B-A3B `UD-IQ4_XS` GGUF (PLE shard in host RAM, Q8 KV, 8×16k / 8×32k) | 24 GiB target (tested on 1x GB10 unified memory) | 58.5–60.3 tokens/s (192 tokens/s at 8×16k Q8 KV; GSM8K 242/250, tools 29/30) | 2026-12-08 |
| [llamacpp/qwen4-35b-a3b-iq2s-16gib](llamacpp/qwen4-35b-a3b-iq2s-16gib/) | llama.cpp `8b8662c` | Qwen4-35B-A3B `UD-IQ2_S` / `UD-IQ1_S` GGUF (PLE shard in host RAM) | 16 GiB target (tested on RTX 4090 Laptop 16 GB) | 104 tokens/s (`IQ2_S` 1 stream; 297 tokens/s at 8×16k Q8 KV; `IQ1_S` 345 tokens/s at 8×32k Q8 KV) | 2026-12-08 |
| [llamacpp/qwen4-35b-a3b-iq1s-12gib](llamacpp/qwen4-35b-a3b-iq1s-12gib/) | llama.cpp `8b8662c` | Qwen4-35B-A3B `UD-IQ1_S` GGUF (PLE shard in host RAM) | 12 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 11.28 GiB) | 111 tokens/s (350 tokens/s at 8×16k Q8 KV, 11.20 GiB peak under 11.28 GiB cap) | 2026-12-08 |
| [llamacpp/qwen4-35b-a3b-iq1s-8gib](llamacpp/qwen4-35b-a3b-iq1s-8gib/) | llama.cpp `8b8662c` | Qwen4-35B-A3B `UD-IQ1_S` GGUF (PLE shard + 16 MoE layers in host RAM, Q8 KV, 1×32k) | 8 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 7.28 GiB) | 40.5–42.9 tokens/s across 0.5k–30k context (37.0 tokens/s 512-tok sustained / 41.9 256-tok burst; 6.81 GiB peak under 7.28 GiB cap) | 2026-12-08 |
| [llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k](llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k/) | llama.cpp `8b8662c` | Qwen4-35B-A3B `UD-IQ1_S` GGUF (PLE shard + 26 MoE layers in host RAM, Q8 KV, 8×16k) | 8 GiB target (tested on RTX 4090 Laptop, VRAM-capped to 7.28 GiB) | 29.2–31.2 tokens/s (47.5 tokens/s at 8×16k, 7.02 GiB peak under 7.28 GiB cap) | 2026-12-08 |
| [sglang/nemotron-3.5-super-vl-120b-a12b-mtp-gb10](sglang/nemotron-3.5-super-vl-120b-a12b-mtp-gb10/) | SGLang 0.5.22; managed, requires CapyCTL 0.2.0-rc.2+ | NVIDIA NVFP4 `9838c915`, native MTP, bounded pools | 1x GB10, 101 GiB managed / 20 GiB reserve | Managed: 36.346 one-stream decode; 50.185 c8 aggregate; 0.330 s c1 first token; retrieval smoke only through 64k | 2026-12-01 |
| [sglang/clef-flash-capyctl-mixed-gb10](sglang/clef-flash-capyctl-mixed-gb10/) | SGLang 0.5.22 | Clef-Flash CapyCTL mixed r1, NVFP4/FP8 body and BF16 heads | 1x GB10 | Decisions: 49.35 / 50.75 ms p50 / p95, one question at nominal 200 input tokens; held-out BF16 top agreement 5200/5294 (98.224%), below 99% | 2026-11-22 |
| [sglang/inkling-2-mini-capyctl-fp8-gb10](sglang/inkling-2-mini-capyctl-fp8-gb10/) | SGLang PR #51926 `92e894ef` + loader patch; managed, requires CapyCTL 0.2.0-rc.2+ | CapyCTL Inkling 2 Mini FP8 attention; DSpark gamma 7 / block 8 | GB10, 104 GiB managed / 12 GiB reserve; pre-warm required | Managed: 50.676 one-stream decode; 49.698 / 141.206 aggregate at 1 / 8 streams; retrieval 56/60 (strict fail) | 2026-12-01 |
| [vllm/qwen3.6-35b-a3b-capyctl-nvfp4-gb10](vllm/qwen3.6-35b-a3b-capyctl-nvfp4-gb10/) | vLLM 0.34.0 | CapyCTL DeltaNet NVFP4, NVIDIA NVFP4 experts/head and FP8 full attention; DFlash2 block 8, `qwen3_coder` parser, prefix caching | 1x GB10, 24 GiB KV grant (62.0 GiB unified peak) | 145–125 tok/s across 0.5k–32k (`3.95` accepted len); GSM8K 230/250 at 8k cap (`97.9%` finished), tools 30/30, 99.56% prefix cache, 31.8k retrieval | 2026-12-11 |
| [vllm/gpt-oss-20b-capyctl-gb10](vllm/gpt-oss-20b-capyctl-gb10/) | vLLM 0.34.0 | CapyCTL GPT-OSS-20B: original MXFP4 experts, FP8 attention, BF16 head; no drafter, 131k context | 1x GB10, 40 GiB KV grant (66.2 GiB unified peak) | 58.9–53.5 tok/s across 0.5k–32k (`57.0` C1 / `197` C8 agg); GSM8K 238/250, tools 29/30 | 2026-12-11 |
| [vllm/gpt-oss-120b-capyctl-gb10](vllm/gpt-oss-120b-capyctl-gb10/) | vLLM 0.34.0 | GPT-OSS-120B: MXFP4 experts, FP8 attention; no drafter, expandable allocator and lazy loading | 1x GB10, 8 GiB FP8 KV (86.6 GiB unified peak) | 45.0–40.3 tok/s across 0.5k–32k (`43.5` C1 / `110` C8 agg); GSM8K 241/250, tools 29/30 | 2026-12-11 |
| [vllm/gemma-4-26b-a4b-capyctl-nvfp4-gb10](vllm/gemma-4-26b-a4b-capyctl-nvfp4-gb10/) | vLLM 0.34.0 | Gemma 4 26B-A4B CapyCTL r3: NVFP4 experts, FP8 body/untied head; Google MTP3; `gemma4` parsers, prefix caching | 1x GB10, 40 GiB KV grant (75.9 GiB unified peak) | 70.3–62.9 tok/s across 0.5k–32k (`72.7` C1 / `298` C8 agg); GSM8K 244/250, tools 30/30, 98.24% `/metrics` prefix cache, 30.4k retrieval | 2026-12-11 |
| [sglang/gemma-4-26b-a4b-capyctl-nvfp4-gb10](sglang/gemma-4-26b-a4b-capyctl-nvfp4-gb10/) | SGLang 0.5.22 | Gemma 4 26B-A4B CapyCTL r3, DFlash8 for short/medium prompts; use vLLM or no drafter for long prompts | 1x GB10, 80 GiB request | Final shipped sweep: 71.69 tokens/s (255.15 at 8 streams); no-draft 38.74 / 37.24 at 96k / 111k; GSM8K 244/250, tools 30/30 | 2026-11-16–17 |
| [vllm/qwen3.8-27b-capyctl-nvfp4-gb10](vllm/qwen3.8-27b-capyctl-nvfp4-gb10/) | vLLM 0.34.0 | Qwen3.8-27B CapyCTL NVFP4 (every large Linear NVFP4, second revision: block scales searched), DFlash2 drafts + prefix caching | 1x GB10 (51.2 GiB unified peak) | 38.5 C1 / 178 C8 agg (62.4–34.2 tok/s across 0.5k–30k); GSM8K 243/250, tools 29/30, 93.9% `/metrics` prefix cache, 27.8k retrieval | 2026-12-11 |
| [sglang/qwen3.8-27b-capyctl-nvfp4-gb10](sglang/qwen3.8-27b-capyctl-nvfp4-gb10/) | SGLang 0.5.22 | Qwen3.8-27B CapyCTL NVFP4 (every large Linear NVFP4), DFlash2 drafts | 1x GB10, managed limit above 65 GiB | 36.3 tokens/s (166 tokens/s at 8 streams) | 2026-11-04 |
| [custom/basal-2.0-4.5b-gb10](custom/basal-2.0-4.5b-gb10/) | basal-serve 2.2.0 (custom engine) | basal-2.0-4.5B (decision model), bf16 | 1x GB10, 38 GiB | Decisions: 90 ms for one question about a 200-token text; 1.2 decisions/s; ready in about 12 minutes | 2026-10-21 |
| [llamacpp/clef-flash-gb10](llamacpp/clef-flash-gb10/) | llama.cpp v0.7.0 | Clef-Flash (decision model), Q8_0 GGUF | 1x GB10, 18 GiB | Decisions: 203 ms for one question about a 200-token text; 1.3 decisions/s | 2026-10-18 |
| [llamacpp/clef-gb10](llamacpp/clef-gb10/) | llama.cpp v0.7.0 | Clef (decision model), Q8_0 GGUF | 1x GB10, 38 GiB | Decisions: 560 ms; 0.43 decisions/s | 2026-10-18 |
| [llamacpp/kev-4b-gb10](llamacpp/kev-4b-gb10/) | llama.cpp v0.7.0 | Kev-4B (decision model), Q8_0 GGUF | 1x GB10, 28 GiB | Decisions: 88 ms; 1.5 decisions/s | 2026-10-18 |
| [llamacpp/julia-1-gb10](llamacpp/julia-1-gb10/) | llama.cpp v0.7.0 | Julia-1 (decision model), Q8_0 GGUF | 1x GB10, 2 GiB | Decisions: 20 ms; 4.4 decisions/s | 2026-10-18 |
| [sglang/clef-flash-gb10](sglang/clef-flash-gb10/) | SGLang 0.5.22 | Clef-Flash (decision model), BF16 | 1x GB10, 52 GiB | Decisions: 155 ms; 1.6 decisions/s | 2026-10-18 |
| [sglang/clef-gb10](sglang/clef-gb10/) | SGLang 0.5.22 | Clef (decision model), BF16 | 1x GB10, managed limit 108 GiB | Decisions: 395 ms; 0.58 decisions/s | 2026-10-18 |
| [vllm/nemotron-3.5-super-vl-120b-a12b-nvfp4-gb10](vllm/nemotron-3.5-super-vl-120b-a12b-nvfp4-gb10/) | vLLM 0.31.0 | Nemotron 3.5 Super VL 120B-A12B NVFP4, LiLiCorr drafts, 4 running requests | 1x GB10, managed limit 108 GiB | Historical 42.7 tokens/s (70.7 at 4 streams); [needs memory-safety review](comparisons/nemotron-3.5-super-vl-drafters-gb10/#other-rows-and-safety) before reuse | 2026-10-16 |
| [llamacpp/nemotron-3.5-bolt-74b-a9b-24gb-gb10](llamacpp/nemotron-3.5-bolt-74b-a9b-24gb-gb10/) | llama.cpp v0.7.0 | Nemotron 3.5 Bolt 74B-A9B 24GB (2-bit GGUF), LiLiCorr drafts, 262,144-token context | 1x GB10, 35 GiB | 78.8 tokens/s (one request at a time) | 2026-10-16 |
| [llamacpp/nemotron-3.5-bolt-74b-a9b-24gb-8x32k-gb10](llamacpp/nemotron-3.5-bolt-74b-a9b-24gb-8x32k-gb10/) | llama.cpp v0.7.0 | Nemotron 3.5 Bolt 74B-A9B 24GB (2-bit GGUF), 8 slots of 32,768 tokens, no drafts | 1x GB10, 30 GiB | 37.8 tokens/s (97.2 tokens/s at 8 streams) | 2026-10-16 |
| [sglang/qwen3.8-27b-nvfp4-dflash2-mix-gb10](sglang/qwen3.8-27b-nvfp4-dflash2-mix-gb10/) | SGLang 0.5.21 | Qwen3.8-27B NVFP4, DFlash2 drafts, mixed chunked prefill, 12 running requests | 1x GB10, managed limit above 75 GiB | 28.6 tokens/s (155 tokens/s at 22 streams) | 2026-10-15 |
| [sglang/qwen3.8-27b-nvfp4-mtp-eagle-gb10](sglang/qwen3.8-27b-nvfp4-mtp-eagle-gb10/) | SGLang 0.5.21 | Qwen3.8-27B NVFP4, MTP drafts (EAGLE), 22 running requests | 1x GB10, managed limit 100 GiB | 24.9 tokens/s (337 tokens/s at 22 streams) | 2026-10-15 |
| [sglang/qwen3.8-flash-next-nvfp4-gb10](sglang/qwen3.8-flash-next-nvfp4-gb10/) | SGLang 0.5.21 | Qwen3.8-Flash-Next NVFP4, MTP drafts, n-gram table on disk | 1x GB10, managed limit 110 GiB | 21.3 tokens/s (77.8 tokens/s at 8 streams) | 2026-10-09 |
| [tensorfold/qwen3.8-flash-next-mlx-4bit-gb10](tensorfold/qwen3.8-flash-next-mlx-4bit-gb10/) | TensorFold 0.6.5 | Qwen3.8-Flash-Next MLX 4-bit, MTP drafts, n-gram table on disk | 1x GB10, managed limit 110 GiB | 54.7 tokens/s (122 tokens/s at 8 streams) | 2026-10-09 |
| [vllm/gpt-oss-120b-gb10](vllm/gpt-oss-120b-gb10/) | vLLM 0.30.0 | gpt-oss-120b, MXFP4 experts | 1x GB10, managed limit 96 GiB | 34.2 tokens/s (107 tokens/s at 8 streams) | 2026-10-09 |
| [tensorfold/nemotron-3.5-lightning-30b-a3b-mlx-4bit-32gib-gb10](tensorfold/nemotron-3.5-lightning-30b-a3b-mlx-4bit-32gib-gb10/) | TensorFold 0.6.5 | Nemotron 3.5 Lightning 30B-A3B MLX 4-bit, MTP drafts | 1x GB10, sized for 32 GiB | 137 tokens/s (one request at a time) | 2026-10-07 |
| [vllm/nemotron-3.5-lightning-30b-a3b-nvfp4-32gib-gb10](vllm/nemotron-3.5-lightning-30b-a3b-nvfp4-32gib-gb10/) | vLLM 0.30.0 | Nemotron 3.5 Lightning 30B-A3B NVFP4 | 1x GB10, sized for 32 GiB | 69.9 tokens/s (164 tokens/s at 4 streams) | 2026-10-07 |
| [sglang/nemotron-3.5-lightning-30b-a3b-nvfp4-32gib-gb10](sglang/nemotron-3.5-lightning-30b-a3b-nvfp4-32gib-gb10/) | SGLang 0.5.21 | Nemotron 3.5 Lightning 30B-A3B NVFP4 | 1x GB10, sized for 32 GiB | 69.9 tokens/s (163 tokens/s at 4 streams) | 2026-10-07 |
| [tensorfold/qwen3.6-35b-a3b-mlx-4bit-32gib-gb10](tensorfold/qwen3.6-35b-a3b-mlx-4bit-32gib-gb10/) | TensorFold 0.6.5 | Qwen3.6-35B-A3B MLX 4-bit, MTP drafts | 1x GB10, sized for 32 GiB | 164 tokens/s (368 tokens/s at 8 streams) | 2026-10-07 |
| [vllm/qwen3.6-35b-a3b-nvfp4-32gib-gb10](vllm/qwen3.6-35b-a3b-nvfp4-32gib-gb10/) | vLLM 0.30.0 | Qwen3.6-35B-A3B NVFP4 | 1x GB10, sized for 32 GiB | 76.7 tokens/s (180 tokens/s at 4 streams) | 2026-10-07 |
| [sglang/qwen3.6-35b-a3b-nvfp4-32gib-gb10](sglang/qwen3.6-35b-a3b-nvfp4-32gib-gb10/) | SGLang 0.5.21 | Qwen3.6-35B-A3B NVFP4 | 1x GB10, sized for 32 GiB | 83.5 tokens/s (186 tokens/s at 4 streams) | 2026-10-07 |
| [vllm/gpt-oss-20b-32gib-gb10](vllm/gpt-oss-20b-32gib-gb10/) | vLLM 0.30.0 | gpt-oss-20b, MXFP4 experts | 1x GB10, sized for 32 GiB | 46.7 tokens/s (195 tokens/s at 8 streams) | 2026-10-07 |
| [sglang/gpt-oss-20b-32gib-gb10](sglang/gpt-oss-20b-32gib-gb10/) | SGLang 0.5.21 | gpt-oss-20b, MXFP4 experts | 1x GB10, sized for 32 GiB | 45.8 tokens/s (191 tokens/s at 8 streams) | 2026-10-07 |
| [vllm/gemma-4-26b-a4b-nvfp4-32gib-gb10](vllm/gemma-4-26b-a4b-nvfp4-32gib-gb10/) | vLLM 0.30.0 | Gemma 4 26B-A4B NVFP4 | 1x GB10, sized for 32 GiB | 30.3 tokens/s (105 tokens/s at 4 streams) | 2026-10-07 |
| [sglang/gemma-4-26b-a4b-nvfp4-32gib-gb10](sglang/gemma-4-26b-a4b-nvfp4-32gib-gb10/) | SGLang 0.5.21 | Gemma 4 26B-A4B NVFP4 | 1x GB10, sized for 32 GiB | 30.0 tokens/s (103 tokens/s at 4 streams) | 2026-10-07 |
| [vllm/gemma-4-31b-w4a16-32gib-gb10](vllm/gemma-4-31b-w4a16-32gib-gb10/) | vLLM 0.30.0 | Gemma 4 31B QAT INT4 W4A16 | 1x GB10, sized for 32 GiB | 10.8 tokens/s (22.3 tokens/s at 2 streams) | 2026-10-07 |
| [tensorfold/qwen3.8-27b-nvfp4-32gib-gb10](tensorfold/qwen3.8-27b-nvfp4-32gib-gb10/) | TensorFold 0.6.5 | Qwen3.8-27B NVFP4, DFlash2 drafts | 1x GB10, sized for 32 GiB | 41.5 tokens/s (73.5 tokens/s at 2 streams) | 2026-10-06 |
| [vllm/qwen3.8-27b-nvfp4-32gib-gb10](vllm/qwen3.8-27b-nvfp4-32gib-gb10/) | vLLM 0.30.0 | Qwen3.8-27B NVFP4 | 1x GB10, sized for 32 GiB | 12.5 tokens/s (46.2 tokens/s at 4 streams) | 2026-10-06 |
| [sglang/qwen3.8-27b-nvfp4-32gib-gb10](sglang/qwen3.8-27b-nvfp4-32gib-gb10/) | SGLang 0.5.21 | Qwen3.8-27B NVFP4 | 1x GB10, sized for 32 GiB | 13.0 tokens/s (one request at a time) | 2026-10-06 |
| [sglang/frognano-4b-rtx4090](sglang/frognano-4b-rtx4090/) | SGLang 0.5.21 | FrogNano-4B-2609, bf16 | 1x RTX 4090 Laptop GPU 16 GB | 62.5 tokens/s (381 tokens/s at 7 streams) | 2026-10-04 |
| [tensorfold/nemotron-3.5-lightning-30b-a3b-4bit-gb10](tensorfold/nemotron-3.5-lightning-30b-a3b-4bit-gb10/) | TensorFold 0.6.5 | Nemotron 3.5 Lightning 30B-A3B 4-bit, MTP drafts | 1x GB10 | 135 tokens/s (one request at a time on CUDA) | 2026-10-04 |
| [tensorfold/qwen3.8-27b-nvfp4-gb10](tensorfold/qwen3.8-27b-nvfp4-gb10/) | TensorFold 0.6.5 | Qwen3.8-27B NVFP4, DFlash2 drafts | 1x GB10 | 38.9 tokens/s (195 tokens/s at 8 streams) | 2026-10-04 |
| [vllm/qwen3-4b-gb10](vllm/qwen3-4b-gb10/) | vLLM 0.30.0 | Qwen3-4B, bf16 | 1x GB10 | 22.1 tokens/s (205 tokens/s at 8 streams) | 2026-10-04 |
| [sglang/qwen3-4b-gb10](sglang/qwen3-4b-gb10/) | SGLang 0.5.20 | Qwen3-4B, bf16 | 1x GB10 | 22.4 tokens/s | 2026-10-02 |
| [vllm/qwen3.8-27b-nvfp4-gb10](vllm/qwen3.8-27b-nvfp4-gb10/) | vLLM 0.30.0 | Qwen3.8-27B NVFP4, DFlash2 drafts | 1x GB10 | 23.7 tokens/s (141 tokens/s at 8 streams) | 2026-10-04 |
| [sglang/qwen3.8-27b-nvfp4-gb10](sglang/qwen3.8-27b-nvfp4-gb10/) | SGLang 0.5.21 | Qwen3.8-27B NVFP4, DFlash2 drafts | 1x GB10 | 28.2 tokens/s (120 tokens/s at 8 streams) | 2026-10-04 |
| [tensorfold/frognano-4b-mlx-4bit-rtx4090](tensorfold/frognano-4b-mlx-4bit-rtx4090/) | TensorFold 0.6.3 | FrogNano-4B-2609, MLX 4-bit | 1x RTX 4090 Laptop GPU 16 GB | 52.4 tokens/s (319 tokens/s at 8 streams) | 2026-10-03 |
| [vllm/frognano-4b-rtx4090](vllm/frognano-4b-rtx4090/) | vLLM 0.30.0 | FrogNano-4B-2609, bf16 | 1x RTX 4090 Laptop GPU 16 GB | 59.9 tokens/s | 2026-10-03 |

### Qwen3.8-27B NVFP4 on three engines

The same checkpoint (`nvidia/Qwen3.8-27B-NVFP4` at `482ca0f3`), the same
DFlash2 drafter (`z-lab/Qwen3.8-27B-DFlash2` at `50307d4c`), the same GB10, the
same CapyCTL commit (`1f2cfc7`) and the same three requests:

| Engine | Decode, DFlash2 drafts | Decode, no drafts | Time to first token, drafts | Peak memory, drafts | Ready, warm |
|---|---|---|---|---|---|
| TensorFold 0.6.5 | 38.9 tokens/s | 11.7 tokens/s | 0.12 s | 30.3 GiB | 14 s |
| vLLM 0.30.0 | 23.7 tokens/s | 11.9 tokens/s | 0.24 s | 51.5 GiB | 102 s |
| SGLang 0.5.21 | 28.2 tokens/s | 12.3 tokens/s | 0.21 s | 68.9 GiB | 253 s |

Without drafts the three decode within 6% of each other. With drafts and
sampling on, decode varies from request to request with the drafts accepted;
each recipe's README has the ranges, the settings, what each engine needed and
a capyctl-bench report with context and concurrency sweeps.

## Comparisons

The same model and machine on two engine versions, on several engines, through
CapyCTL against the same engine launched directly, or across serving configurations.
Each directory states its method and includes measured evidence in `bench/`;
most include deployment files and a capyctl-bench report.

| Comparison | Engine versions | Model | Hardware | Result | Measured |
|---|---|---|---|---|---|
| [comparisons/clef-24-32gib-llamacpp](comparisons/clef-24-32gib-llamacpp/) | llama.cpp `1.1.0` / `0.7.0`, SGLang `0.5.22` | Clef 27B decision model quantization ladder: 24 GiB `Q4_K_M` and 32 GiB `Q6_K` vs. `Q8_0` (35.4 GiB) and BF16 (87.5 GiB) | 1x GB10 128 GB (projected discrete 24–32 GiB fits) | On GB10: `Q6_K` (29.30 GiB, `30100MiB` req) hits 98.79% 5-suite BF16 top-1 (3,659/3,704; 8 fewer BF16 matches than `Q8_0`'s 99.00%, differing from Q8_0 on 48/3,704 rows; mean TVD 0.0093 vs. 0.0071, max 0.1048); `Q4_K_M` (19.38 GiB at shipped 4k / 23.45 GiB in separate 8k eval) hits 399 ms p50 and beats BF16 gold on 4/6 suites with 97.68% 5-suite BF16 agreement (mean TVD 0.0181, max 0.2053); both sit below the 99% target (use `Q8_0` for ≥99%) | 2026-12-11 |
| [comparisons/gemma-4-31b-gb10-ladder](comparisons/gemma-4-31b-gb10-ladder/) | llama.cpp `1.1.0`, vLLM `0.34.0` | Gemma 4 31B full VRAM ladder across 24, 32, 48, and 96–128 GiB (`QAT Q4_0`, `NVFP4`, `FP8-dynamic` with FP8 KV and BF16 KV) | 1x GB10 128 GB (projected discrete 24–96 GiB fits) | On GB10: 24 GiB llama.cpp QAT leads single stream (11.8 tok/s, 21.19 GiB observed); 32 GiB vLLM NVFP4 is the speed/memory sweet spot (84.0 tok/s C8, 19.3 s 32k TTFT, 29.85 GiB observed); 48 GiB FP8 opens 131k context (43.62 GiB observed); 96–128 GiB FP8 with 48 GiB unquantized BF16 KV hits 93.3 tok/s at C16 (79.66 GiB observed); all four tiers pass 6/6 contract, 30/30 tools, and 97.6–98.4% GSM8K-250 | 2026-12-11 |
| [comparisons/clef-flash-llamacpp-small-cards](comparisons/clef-flash-llamacpp-small-cards/) | llama.cpp `8b8662c` | Clef-Flash decision model: 8 GiB `Q4_K_M` vs. 12 GiB `Q8_0` (4k full-GPU and 8k companion) + discrete `--ubatch-size` VRAM envelope | RTX 4090 Laptop 16 GB | `Q8_0` 12 GiB (`10GiB` request, 9.83 GiB peak) hits 84.7 ms p50 and 2.14–2.16 req/s C1–C8, clearing ≥99% BF16 agreement at 99.263% (5,255/5,294; API-Bank 472/508 = 92.91%, measured in separate 8k 8-block run at 11.54 GiB); `Q4_K_M` 8 GiB (`7100MiB` request, 6.79 GiB peak) hits 171 ms p50 and 1.76–1.78 req/s C1–C8 (97.677% BF16 agreement / 470/508 API-Bank, measured in separate 8k full-GPU run); `Q8_0` 8k companion (`11200MiB` request, 12 blocks on CPU) fits 10.78 GiB | 2026-12-11 |
| [comparisons/glm-5.3-flash-engines-gb10](comparisons/glm-5.3-flash-engines-gb10/) | vLLM `0.34.0`, SGLang `37bc771d`, llama.cpp `v1.1.0` (`1715275`) | GLM-5.3-Flash (320B/18B): 2× GB10 (`TP=2` NVFP4 plain vs native `glm5_next_mtp k=3` vs DFlash2 vs SGLang) and 1× GB10 (`UD-Q2_K_XL` plain vs DFlash2 GGUF) | 2× GB10 128 GB (200GbE RoCE) and 1× GB10 128 GB | Native `glm5_next_mtp` (`k=3`) wins 2× GB10 on the matched 10.6k ladder (+69% C1: 29.9 vs 17.7 tok/s; +22% C8 agg: 66.2 vs 54.4; 27.7 tok/s 1k sweep / 31.8 short C1; GSM8K 244/250, tools 30/30); `UD-Q2_K_XL` wins 1× GB10 (18.3 tok/s 10.6k C1, 18.7 1k sweep, 33.3 short C4 agg, GSM8K 243/250, tools 30/30, HumanEval 145/164); SGLang `37bc771d`, vLLM DFlash2, and llama.cpp DFlash2 GGUF pruned at startup/first decode | 2026-12-10–11 |
| [comparisons/flint-1.1-engines-gb10](comparisons/flint-1.1-engines-gb10/) | vLLM `0.34.0`, llama.cpp `v1.1.0`, SGLang `37bc771d`, TensorFold `1.3.7` | Flint 1.1: engine, checkpoint (`NVFP4`, `BF16`, `MLX int4`, `UD-Q3_K_XL`, `UD-Q4_K_XL`, `UD-Q6_K_XL`, `Q8_0`) and DFlash2 drafter matrix for 24, 32, 48 GiB and whole GB10 | 1x GB10 | vLLM NVFP4 leads concurrent serving from 32 GiB up (40+ tok/s/stream to 10 streams @ 6.3k direct and 8 streams @ 29.8k on 32/48 GiB at 40.6/40.2; whole-GB10 8×128k measured 35.4 @ 29.8k and 42.8 on varied prompts; 334–340 agg @ C8; GSM8K 237/250); llama.cpp `UD-Q3_K_XL` covers 24 GiB (4×32k in 20.00 GiB, 48.8 tok/s/stream @ C4); SGLang NVFP4 lacks SM 12.1 cubins, TensorFold 1.3.7 lacks Flint family, and DFlash2 fails on vLLM or slows concurrent serving on SGLang/llama.cpp | 2026-12-10 |
| [comparisons/flint-1.1-engines-small-cards](comparisons/flint-1.1-engines-small-cards/) | Atomic Engine `0.1.66`, llama.cpp `8b8662c` | Flint 1.1: engine and checkpoint matrix (`UD-IQ1_M`, `UD-Q2_K_XL`, `UD-IQ3_XXS`, `UD-Q3_K_XL`, `UD-Q4_K_XL`) for 8, 12 and 16 GiB | RTX 4090 Laptop 16 GB (VRAM-pinned for 8 & 12 GiB) | Atomic Engine leads one stream at 8 and 12 GiB with the larger checkpoint (89.9 against 38.6 and 111 against 104 tokens/s on varied prompts) and by 6% on the same checkpoint at 16 GiB (145 against 137; llama.cpp with the smaller `UD-IQ1_M` reaches 151); the concurrent recipe at 16 GiB is llama.cpp (495 tokens/s at 8 streams); SGLang, vLLM, TensorFold and Transformers ruled out at the three evaluated tiers | 2026-12-09 |
| [comparisons/qwen4-35b-a3b-atomic-vs-llamacpp](comparisons/qwen4-35b-a3b-atomic-vs-llamacpp/) | Atomic Engine `v0.1.66-r5`, llama.cpp `8b8662c` / `74e7f44` | Qwen4-35B-A3B: Atomic Engine r5 vs. llama.cpp (previous & +MTP `n=2`) on `UD-IQ1_S`, `UD-IQ2_S`, `AD-IQ3_S`, and `UD-IQ4_XS` (8–24 GiB) | RTX 4090 Laptop 16 GB (hard VRAM pins for 8 & 12 GiB) and 1x GB10 128 GB | Atomic wins 8 GiB single-stream (95–109 tok/s diverse C1 vs. 18–39); on 12–16 GiB, llama.cpp + MTP `n=2` reaches 142–183 tok/s C1 (`UD-IQ1_S`, GSM8K 246/250 = 98.4%, tools 29/30) and scales to 275–350 tok/s at C8 vs. Atomic's single-sequence FIFO ceiling (169 tok/s); on GB10 24 GiB `UD-IQ4_XS`, MTP `n=2` lifts C1 58.5 → 91.4 (+56%) and C8 190.8 → 210.9 (+11%) for +1.13 GiB | 2026-12-09 |
| [comparisons/gpt-oss-20b-llamacpp-small-cards](comparisons/gpt-oss-20b-llamacpp-small-cards/) | llama.cpp `8b8662c` | GPT-OSS-20B `MXFP4` GGUF (`q8_0` KV): C1 vs. C8 across 8, 12, and 16 GiB tiers | Tested on RTX 4090 Laptop 16 GB (VRAM-capped for 8 & 12 GiB) | 16 GiB fits 8×16k full-GPU (151 C1 / 324 C8 tok/s, 12.95 GiB; GSM8K 239/250, tools 30/30, HumanEval 153/164, 0 truncations); 12 GiB splits cleanly into 1×32k (`--n-cpu-moe 2`, 86.9 tok/s) vs. 8×16k (`--n-cpu-moe 5`, 89.1 tok/s C8); 8 GiB hits 31.5 tok/s C1 / 38.2 tok/s C8 | 2026-12-08 |
| [comparisons/qwen3.5-9b-llamacpp-small-cards](comparisons/qwen3.5-9b-llamacpp-small-cards/) | llama.cpp `8b8662c` | Qwen3.5-9B `UD-Q4_K_XL` GGUF (`q8_0` KV, full GPU): 8 GiB `4×16k` vs. 12–16 GiB `8×16k` & `8×32k` | Tested on RTX 4090 Laptop 16 GB (VRAM-capped for 8 & 12 GiB) | 8 GiB fits 4×16k full-GPU (81.7 C1 / 236 C4 tok/s, 6.90 GiB); 12 GiB fits 8×16k (379 C8, 8.41 GiB) and 8×32k (378 C8, 11.05 GiB); tools 30/30, HumanEval 152/164 (3.05% trunc, clears AWQ gate) | 2026-12-08 |
| [comparisons/gemma-4-26b-a4b-llamacpp-small-cards](comparisons/gemma-4-26b-a4b-llamacpp-small-cards/) | llama.cpp `8b8662c` | Gemma 4 26B-A4B official QAT `Q4_0` (`--reasoning off`, 8/12/16 GiB) vs. Wave 1 PTQ `UD-IQ2_M`/`UD-IQ4_XS` | Tested on RTX 4090 Laptop 16 GB (VRAM-capped for 8 & 12 GiB) | Official QAT `Q4_0` + `--reasoning off` clears every quality gate (GSM8K 242/250, tools 30/30, HumanEval 160/164, 0 GSM8K truncations): 16 GiB 1×32k full-GPU 126–92 tok/s (`14.45 GiB`), C8 aggregate 115 / 68.1 / 42.2 tok/s across 16 / 12 / 8 GiB; Wave 1 PTQ default-thinking loop finding retained | 2026-12-08 |
| [comparisons/inkling-2-mini-llamacpp-small-cards](comparisons/inkling-2-mini-llamacpp-small-cards/) | llama.cpp `8b8662c` | Inkling 2 Mini ISTA `IQ3_S` (16 GiB) & Ora `2.6bpw` (12 & 8 GiB) with loop-preserving `--override-tensor` | Tested on RTX 4090 Laptop 16 GB (VRAM-capped for 8 & 12 GiB) | Both quants beat the 104 GiB baseline on GSM8K (242–243/250) and HumanEval (155/164) while matching tools (28/30); 16 GiB full-GPU hits 231 tok/s C8 (1.6× faster than GB10 SGLang FP8); 12 GiB hits 94 tok/s C1 / 112 tok/s C8; loop-preserving pre+post offload hits 33 tok/s C1 / 41 tok/s C4 on 8 GiB (3× faster than `--cpu-moe`) | 2026-12-08 |
| [comparisons/nemotron-3.5-lightning-30b-a3b-llamacpp-small-cards](comparisons/nemotron-3.5-lightning-30b-a3b-llamacpp-small-cards/) | llama.cpp `8b8662c` | Nemotron 3.5 Lightning 30B-A3B `Q4_0` GGUF (`q8_0` KV): C1 vs. C8 across 8, 12, and 16 GiB | Tested on RTX 4090 Laptop 16 GB (VRAM-capped for 8 & 12 GiB) | Matches NVIDIA NVFP4 baseline on Tools (30/30) and HumanEval (158/164, 2 trunc; GSM8K 233/250); Mamba-2 keeps decode flat through 30k context: 16 GiB 76→70 tok/s C1 / 130 tok/s C8, 12 GiB 52→50 / 81.7 tok/s, 8 GiB 40 tok/s flat / 59.4 tok/s C8 | 2026-12-08 |
| [comparisons/qwen3.6-35b-a3b-llamacpp-small-cards](comparisons/qwen3.6-35b-a3b-llamacpp-small-cards/) | llama.cpp `8b8662c` | Qwen3.6-35B-A3B `UD-IQ2_M` GGUF (16 GiB, full GPU, Q8 KV) | Tested on RTX 4090 Laptop 16 GB | **No recipe published:** fits 16 GiB full-GPU at 12.83 GiB, but fails Tools (28/30, 2 caps at 12k) and HumanEval (150/164, 6 trunc vs. 159/164 baseline); use Qwen4-35B-A3B for 8–24 GiB | 2026-12-08 |
| [comparisons/qwen4-35b-a3b](comparisons/qwen4-35b-a3b/) | llama.cpp `8b8662c` / `74e7f44`, SGLang `b69214f35` (PR #55182) | Qwen4-35B-A3B across every VRAM tier from 8 GiB to 100 GiB (all 7 recipes) | RTX 4090 Laptop 16 GB (VRAM-capped for 8 & 12 GiB) and 1x GB10 128 GB | Every tier from 8 GiB to 100 GiB sustains C8 (GSM8K 239–245/250, tools 29/30); single hub linking all 7 recipes, summary charts, and engine comparisons | 2026-12-08–09 |
| [comparisons/qwen4-35b-a3b-sglang](comparisons/qwen4-35b-a3b-sglang/) | SGLang `b69214f35` (PR #55182) | Qwen4-35B-A3B NVFP4: drafts-off baseline vs. DFlash2 (resident PLE) vs. 48 GiB PLE file offload | Tested on 1x GB10 | DFlash2 gives +122% at C1 (74.9 vs. 33.8 tok/s) and +15% at C8 (205 vs. 178 tok/s); PLE offload trims GPU alloc to 41.5 GiB (60.2 C1 / 162 C8, GSM8K 98.0%) while NVMe file offload slows 16k–32k prefill TTFT (28–169 s) | 2026-12-08 |
| [comparisons/qwen4-35b-a3b-llamacpp](comparisons/qwen4-35b-a3b-llamacpp/) | llama.cpp `8b8662c` | Qwen4-35B-A3B `UD-IQ1_S` and `UD-IQ2_S` weight, KV precision, and C1–C8 concurrency (8–16 GiB) | Tested on RTX 4090 Laptop 16 GB (and VRAM-capped for 8 & 12 GiB) | With Q8 KV, 8 GiB (`IQ1_S` 1×32k: 40.5–42.9 tok/s @ 6.81 GiB; 8×16k: 47.5 tok/s @ 7.02 GiB), 12 GiB (`IQ1_S` 8×16k: 350 tok/s @ C8, 11.20 GiB), and 16 GiB (`IQ1_S` 8×32k: 345 tok/s @ C8, 13.18 GiB, GSM8K 243/250; `IQ2_S` 8×16k: 297 tok/s @ C8, 15.17 GiB, GSM8K 239/250) all sustain C8 | 2026-12-07–08 |
| [comparisons/nemotron-3.5-lightning-30b-builds-gb10](comparisons/nemotron-3.5-lightning-30b-builds-gb10/) | SGLang 0.5.22; native checks also vLLM 0.32.0 | Nemotron 3.5 Lightning 30B-A3B: selective NVFP4 Mamba input / input + attention versus NVIDIA's NVFP4 checkpoint | 1x GB10 | One-stream aggregate 69.5 / 88.7 / 99.5 tokens/s; eight-stream 225.3 / 244.7 / 251.9. Both candidates pass accuracy but fail HumanEval looping (36/164 and 37/164; bound 16.681%); no checkpoint or recipe published, I keep NVIDIA's checkpoint | 2026-11-30 |
| [comparisons/nemotron-3.5-super-vl-inproj-nvfp4-gb10](comparisons/nemotron-3.5-super-vl-inproj-nvfp4-gb10/) | SGLang 0.5.22 | NVIDIA Nemotron Super VL; selective Mamba in_proj W4A4 study | 1x GB10 + CPU check | Stopped after activation check: about 7.5–13.5 percentage points extra zeros; no conversion or speedup claim | 2026-11-25 |
| [comparisons/gemma-4-31b-builds-gb10](comparisons/gemma-4-31b-builds-gb10/) | SGLang 0.5.22, vLLM 0.32.0/0.30.0 | Gemma 4 31B: MSE, DFlash2, Google QAT, RedHatAI and NVIDIA NVFP4 | 1x GB10 | I add no replacement recipe: DFlash2 gains 65% one-stream decode but loses 33% at 64k; MSE retrieval/copy is weak; RedHatAI's 11/12, 11/12 retrieval and 97/100 copy need full gates | 2026-11-25 |
| [comparisons/qwen3.5-9b-builds-gb10](comparisons/qwen3.5-9b-builds-gb10/) | SGLang 0.5.22 | CapyCTL G32 INT4 / INT8-head C versus cyankiwi/Qwen3.5-9B-AWQ-4bit @ e4d2d39c | GB10; RTX 4090 Laptop GPU 16 GB | No checkpoint published: C is 16–18% faster on the laptop, but HumanEval is 147/164 versus 154/164 and code truncations 10 versus 3 fail the gate; AWQ stays | 2026-11-22–23 |
| [comparisons/nemotron-3.5-super-vl-drafters-gb10](comparisons/nemotron-3.5-super-vl-drafters-gb10/) | SGLang 0.5.22, vLLM 0.32.0/0.31.0 | NVIDIA NVFP4 `9838c915`, no drafter/native MTP/LiLiCorr; historical recipe `579ffa0b` | 1x GB10 | Elected native SGLang MTP: 36.24 vs 20.71 one-stream decode; full task gate passes; retrieval 32k 5/6 vs 6/6, 64k 6/6 vs 5/6; MTP 96k/111k stopped by hard freeze with no recovered log; vLLM not viable within tested memory envelope; separate automatic-KV OOM retained | 2026-11-23 |
| [comparisons/inkling-2-mini-builds-gb10](comparisons/inkling-2-mini-builds-gb10/) | SGLang PR #51926 + FP8 loader patch; pinned vLLM Inkling image | Inkling 2 Mini: CapyCTL FP8 attention versus original weights and @tech2wild's published community standard/max-FP8 recipes | GB10 | Elected FP8 DSpark: 47.31 / 134.13 aggregate tokens/s at 1 / 8 streams; wins 2/4/8 streams and 8k/64k/110k, loses 1 stream and 32k; HumanEval 154 community / 151 original SGLang / 149 FP8; both recipes fail strict retrieval (56/60); one cold-JIT start 882 s, minimum 4.36 GiB available | 2026-11-21 |
| [comparisons/qwen3.6-35b-a3b-builds-gb10](comparisons/qwen3.6-35b-a3b-builds-gb10/) | vLLM 0.32.0/0.33.0, SGLang 0.5.22, llama.cpp v0.7.0/b12242 | Qwen3.6-35B-A3B: CapyCTL DeltaNet/combined, NVIDIA, RedHatAI, Unsloth, Qwen FP8, Intel mixed, GGUF; published GB10 recipes | 1x GB10 | Elected DeltaNet DFlash2: 129.7 / 328.4 aggregate tokens/s at 1 / 8 streams; published NVIDIA MTP4 recipe reproduced at 103.7 / 304.3; faster than published recipes tested at all measured loads/contexts, but loses short c8 to NVIDIA with our DFlash2 settings; retrieval 60/60 | 2026-11-20–21 |
| [comparisons/gpt-oss-20b-builds-gb10](comparisons/gpt-oss-20b-builds-gb10/) | SGLang 0.5.22, vLLM 0.32.0/0.33.0, llama.cpp b12242 | GPT-OSS-20B: CapyCTL MXFP4-FP8, OpenAI, LMSYS, RedHatAI, public NVFP4 and GGUF; DFlash/EAGLE3 alternatives | 1x GB10 | CapyCTL no-drafter vLLM: 57.77 / 196.71 tokens/s at 1 / 8 streams; OpenAI's checkpoint on SGLang 0.5.22 with 131k-context serving settings, no drafter 44.85 / 178.67; llama.cpp leads one-stream decode at 76.16 but has one retained repetition/cap failure; no drafter passes both task and long-context requirements | 2026-11-18–19 |
| [comparisons/gpt-oss-120b-builds-gb10](comparisons/gpt-oss-120b-builds-gb10/) | vLLM 0.32.0 and 0.30.0 | CapyCTL MXFP4-FP8 versus matched OpenAI and published OpenAI recipe | 1x GB10 | Matched 0.32: 45.345 vs 34.796 one-stream decode; 112.054 vs 104.849 c8 aggregate; identical full task scores, retrieval 47/48 vs 48/48; allocator loading diagnosis retained | 2026-11-22 |
| [comparisons/gemma-4-26b-a4b-nvfp4-builds-gb10](comparisons/gemma-4-26b-a4b-nvfp4-builds-gb10/) | SGLang 0.5.22, vLLM 0.32.0 | Gemma 4 26B-A4B: CapyCTL r1/r2/r3/r3e, NVIDIA, RedHat, Unsloth and BF16; MTP, DFlash, DSpark, EAGLE3 | 1x GB10 | Final shipped r3 vLLM MTP3: 76.36 / 297.10 tokens/s at 1 / 8 streams; NVIDIA's NVFP4 build on SGLang 0.5.22 with its 131k-context serving settings, no drafter: 29.47 / 167.67; offline BF16 agreement 97.177% / 97.132%; neither build passes all-document 111k retrieval | 2026-11-16–17 |
| [comparisons/qwen3.8-27b-fanout-vllm-rtx-pro-6000](comparisons/qwen3.8-27b-fanout-vllm-rtx-pro-6000/) | vLLM 0.32.0 | Qwen3.8-27B CapyCTL NVFP4, DFlash2 drafts; one coding task fanned out to 8 lanes against one stream | 1x RTX PRO 6000 Blackwell (Confidential Computing) | 8-lane fan-out 849 tokens/s combined with the memory a 32 GB card fits, 1,566 with a 16 GiB KV cache, 310 for one stream; lanes left to finish wrote 2 to 3 times the tokens, so the finished page came sooner only with 16 GiB (18 to 20 s against 31 s); no page ran in either mode; vLLM needs UVA off on a CC guest | 2026-11-11 |
| [comparisons/qwen3.8-27b-nvfp4-builds-gb10](comparisons/qwen3.8-27b-nvfp4-builds-gb10/) | SGLang 0.5.22, vLLM 0.32.0, exllamav3 (MiaAI-Lab fork) | Qwen3.8-27B: CapyCTL NVFP4 against NVIDIA, gittensor, QUASAR, unsloth NVFP4, RedHatAI INT4, MiaAI-Lab EXL3 and the BF16 source; with and without DFlash2 | 1x GB10 | CapyCTL NVFP4 (every large Linear NVFP4) fastest without drafts (14.9 against NVIDIA's 12.5 tokens/s on one stream) and with DFlash2 on vLLM (36.1 and 181 tokens/s at 1 and 8 streams, +23% and +13% against NVIDIA's on the same settings); every build within noise on GSM8K and tool calls; vLLM's bf16 DeltaNet state cache and MiaAI-Lab's SGLang flags the settings that moved; past 8 streams vLLM peaks at 390 tokens/s (32 streams, 32 GiB KV cache) and SGLang at 329, where CapyCTL's 32-in-flight bound ends the curve; the checkpoint's second revision (searched block scales) agrees with BF16 more often (93.00% against 92.63% of greedy next tokens) at the same accuracy, 1% to 5% slower on vLLM and up to 13% on SGLang | 2026-11-03–06 |
| [comparisons/concurrency-batching-qwen3-gb10](comparisons/concurrency-batching-qwen3-gb10/) | SGLang 0.5.22, vLLM 0.32.0 | Qwen3-4B-Instruct-2507 and Qwen3-30B-A3B BF16 | 1x GB10 | 313 attempts; doubling short-prompt concurrency roughly doubled throughput in screening; 12 operating points confirmed three times; experimental admission builds, no default change | 2026-10-26–27 UTC |
| [comparisons/native-tp2-direct-vs-capyctl-qwen3-30b-a3b-a6000](comparisons/native-tp2-direct-vs-capyctl-qwen3-30b-a3b-a6000/) | vLLM 0.32.0, SGLang 0.5.22; direct vs CapyCTL | Qwen3-30B-A3B, native TP2 | 2x RTX A6000 48 GB | Matched concurrency 1/4/8: CapyCTL throughput changes -5.76% to +3.22% versus direct launch in this sampled run; separate deep/host-backed parking evidence | 2026-10-27 UTC |
| [comparisons/tensorfold-0.6.1-vs-0.6.2-nemotron-3.5-lightning-gb10](comparisons/tensorfold-0.6.1-vs-0.6.2-nemotron-3.5-lightning-gb10/) | TensorFold 0.6.1, 0.6.2 | Nemotron 3.5 Lightning 30B-A3B 4-bit, MTP drafts | 1x GB10 | Identical outputs; one-stream speed within 1% (one stream only: neither version batches this model on CUDA) | 2026-10-02 |
| [comparisons/tensorfold-0.6.1-vs-0.6.2-qwen3.8-27b-nvfp4-gb10](comparisons/tensorfold-0.6.1-vs-0.6.2-qwen3.8-27b-nvfp4-gb10/) | TensorFold 0.6.1, 0.6.2 | Qwen3.8-27B NVFP4, DFlash2 drafts | 1x GB10 | Identical outputs; 0.6.2 0.5% to 2.0% higher aggregate at 1 to 8 streams; context sweep to 128k within about 1% | 2026-10-02 |
| [comparisons/tensorfold-0.6.2-vs-0.6.3-qwen3.8-27b-nvfp4-gb10](comparisons/tensorfold-0.6.2-vs-0.6.3-qwen3.8-27b-nvfp4-gb10/) | TensorFold 0.6.2, 0.6.3 | Qwen3.8-27B NVFP4, DFlash2 drafts | 1x GB10 | Quick check (1, 4, 8 streams; 2k, 32k, 128k): identical outputs; throughput and decode within 1% at every point | 2026-10-02 |
| [comparisons/tensorfold-0.6.3-vs-0.6.5-qwen3.8-27b-nvfp4-gb10](comparisons/tensorfold-0.6.3-vs-0.6.5-qwen3.8-27b-nvfp4-gb10/) | TensorFold 0.6.3, 0.6.5 | Qwen3.8-27B NVFP4, DFlash2 drafts; Nemotron 3.5 Lightning one stream | 1x GB10 | Quick check (1, 4, 8 streams; 2k, 32k, 128k): throughput and prefill within 0.4% except one slower one-stream round; identical outputs except the 32k and 128k replies (0.6.4 attention sums); Nemotron one stream 3.4% faster | 2026-10-04 |
| [comparisons/qwen3.8-27b-nvfp4-three-engines-gb10](comparisons/qwen3.8-27b-nvfp4-three-engines-gb10/) | TensorFold 0.6.3, vLLM 0.30.0, SGLang 0.5.21 | Qwen3.8-27B NVFP4, DFlash2 drafts | 1x GB10 | 8 running requests on each: TensorFold highest aggregate at 1 to 8 streams (194 against 136 and 122 tokens/s at 8) and fastest prefill; SGLang lowest time to first token at 5, 6 and 8 streams; vLLM fastest one-stream decode at 2k and 256k and flat ~51 GiB memory | 2026-10-03 |
| [comparisons/frognano-4b-nvfp4-three-engines-gb10](comparisons/frognano-4b-nvfp4-three-engines-gb10/) | TensorFold 0.6.3, vLLM 0.30.0, SGLang 0.5.21 | FrogNano-4B-2609 NVFP4, no drafts | 1x GB10 | 8 running requests on each: vLLM and SGLang 10% to 18% higher decode at 1 to 8 streams (414 and 416 against 352 tokens/s at 8); TensorFold fastest prefill, lowest time to first token at 1 to 5 streams, least memory (10 GiB at 8 streams) and a 5 s warm start | 2026-10-04 |
| [comparisons/qwen3.6-35b-a3b-three-engines-gb10](comparisons/qwen3.6-35b-a3b-three-engines-gb10/) | TensorFold 0.6.5, vLLM 0.30.0, SGLang 0.5.21 | Qwen3.6-35B-A3B: TensorFold MLX 4-bit with MTP drafts, vLLM and SGLang NVFP4 without drafts | 1x GB10 | The three 32 GiB recipes as served (vLLM and SGLang run 4 requests, TensorFold 8): TensorFold about twice the one-stream decode (162 against 77 and 84 tokens/s) and 368 against 180 and 187 tokens/s at 8 streams; vLLM fastest prefill and time to first token up to 2k; TensorFold least memory | 2026-10-07 |
| [comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10](comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/) | SGLang 0.5.21 | Qwen3.8-27B NVFP4: DFlash2 drafts against MTP/EAGLE drafts; BF16 and NVFP4 LM heads; five variants between them | 1x GB10 | No single sweet spot: DFlash2 for 1 to 4 users (28 against 24 tokens/s at one stream), MTP/EAGLE at 12 running for about 8 to 12 (163 tokens/s at 8), at 22 running for 16 to 22 (344 tokens/s at 22); mixed chunks cut DFlash2's long-prompt stall from 56 s to 9 s; CapyCTL matches SGLang launched directly; the NVFP4 LM head 41% faster at one stream with GSM8K 93.2% against 93.6%; every variant parks and wakes | 2026-10-15 |
| [comparisons/nemotron-3.5-super-vl-engines-gb10](comparisons/nemotron-3.5-super-vl-engines-gb10/) | vLLM 0.31.0, llama.cpp v0.7.0, SGLang 0.5.21 | Nemotron 3.5 Super VL 120B-A12B: NVFP4 on vLLM, NVFP4 and Q4_0 GGUF on llama.cpp; LiLiCorr, MTP and no drafts | 1x GB10 | vLLM wins: 34 to 45 tokens/s for one user (1k to 32k prompts) and about 3,000 tokens/s of prompt processing, against 26 to 37 and about 800 on llama.cpp (a 32k prompt: 11 s against 40 s to the first token); LiLiCorr beats MTP on vLLM; 4 running requests cost one user nothing; SGLang 0.5.21 does not start it; deep parking fails CapyCTL's wake canary, so the recipe restarts instead | 2026-10-16 |
| [comparisons/decision-models-gb10](comparisons/decision-models-gb10/) | llama.cpp v0.7.0, SGLang 0.5.22 | Six decision models: Clef, Clef-Flash, Kev-4B, lev, Julia-1, Laya | 1x GB10 | Clef-Flash the pick: 15 GiB and 203 ms on llama.cpp, within 3 points of Clef 27B on every test; published scores reproduced (Clef 91.9% API-Bank, Julia-1 73.0% Typed Decisions); Julia-1 20 ms but narrow and overconfident; SGLang reads 8k inputs twice as fast for 3x the memory; more users add no throughput; CapyCTL adds 12 to 26 ms per request | 2026-10-18 |

## Explicit drafter catalogs

The per-model `drafters.yaml` files expose pinned, explicit alternatives, not a
recommendation or an automatic selector:

| Comparison family | Catalog |
|---|---|
| GPT-OSS-20B | [catalog](vllm/gpt-oss-20b-capyctl-gb10/drafters.yaml) |
| GPT-OSS-120B | [catalog](vllm/gpt-oss-120b-capyctl-gb10/drafters.yaml) |
| Gemma 4 26B-A4B | [catalog](vllm/gemma-4-26b-a4b-capyctl-nvfp4-gb10/drafters.yaml) |
| Gemma 4 31B | [catalog](vllm/gemma-4-31b-w4a16-32gib-gb10/drafters.yaml) |
| Qwen3.6-35B-A3B | [catalog](vllm/qwen3.6-35b-a3b-capyctl-nvfp4-gb10/drafters.yaml) |
| Qwen3.8-27B | [catalog](vllm/qwen3.8-27b-capyctl-nvfp4-gb10/drafters.yaml) |
| Nemotron Super native MTP | [catalog](sglang/nemotron-3.5-super-vl-120b-a12b-mtp-gb10/drafters.yaml) |

Each catalog contains only the explicit no-drafter entry and measured drafter
choices for its published target, engine and build. Other checkpoint, engine,
KV-cache and backend controls stay in the linked comparison. GPT-OSS-120B and
Gemma 31B have no measured drafter for their published recipe.

The seven catalogs retain 30 entries and 105 summary observations: one-stream
decode, eight-stream aggregate throughput, and single-stream context decode
at the lengths reported by the comparison. Every metric keeps its immutable
source link. Quality gates remain separate from speed, including failed
GSM8K/tool/output gates, HumanEval where measured, and retrieval limitations.
Missing metrics or gates mean **unknown**, not zero or an inferred control.
Baseline links identify only explicit same-target, same-build, exact-scope
no-draft controls; another engine, checkpoint or tuning run is not substituted.

CapyCTL's schema requires a full deployment for each available entry and all
eight scope fields for every measurement. Those requirements keep some catalogs
above 300 lines; the catalogs do not replace them with a second schema or
unsupported YAML aliases. `method: none` explicitly sets `speculation: off`.
External drafters use declared pinned `model.draft` sources.

`availability: measured_only` cannot generate a deployment. Nemotron native
launches and unsupported native Gemma DSpark settings retain their reasons.
Excluded llama.cpp external GGUF drafter contracts, custom-engine EXL3
observations and local-only builds remain explained beside the comparison link;
they are not fabricated choices for the published target. Quality-only Bonsai
probes and pure deployment controls remain in the source comparison.

Nemotron's native catalog measurements do **not** establish a CapyCTL
packaged-runtime reproduction. The [managed recipe](sglang/nemotron-3.5-super-vl-120b-a12b-mtp-gb10/)
has separate measurements on main `678a5159` and requires published
CapyCTL 0.2.0-rc.2 or later. The catalog's ordinary explicit entries remain
configuration-only, use the published lower context, and
have no attached measurements. Retrieval/safe operation at 96k/111k remains
unqualified after a hard freeze; a completed decode-speed probe is not a safety
or retrieval pass.

Using CapyCTL 0.2.0-rc.2 or later (the first published version containing
[#273](https://github.com/edurdias/capyctl/issues/273)):

```sh
capyctl validate drafters --file vllm/gpt-oss-20b-capyctl-gb10/drafters.yaml
capyctl show drafters --file vllm/gpt-oss-20b-capyctl-gb10/drafters.yaml --json
capyctl compare drafters --file vllm/gpt-oss-20b-capyctl-gb10/drafters.yaml --json
capyctl generate deployment --catalog vllm/gpt-oss-20b-capyctl-gb10/drafters.yaml \
  --entry gptoss20-capyctl-auto --host host-config.yaml
python3 tools/validate-drafters.py
```

Generation requires an explicit entry and ordinary host validation; it does not
deploy, activate, download, switch per request or choose an alternative. An
optional `compare drafters --scope scope.yaml` uses an exact scope, never
extrapolation to another workload or concurrency.

CapyCTL owns
[`schemas/drafters.schema.json`](https://github.com/edurdias/capyctl/blob/main/schemas/drafters.schema.json);
this repository does not carry a second schema. CI invokes
`capyctl validate drafters --file` for every catalog and checks that each non-null
metric's exact numeric value exists in its linked immutable comparison file.
That membership check catches transcription drift, not row misattribution or
engine qualification; changes still require source/row review. It reads the
named Git objects offline, so a full-history checkout is required. A source link
never falls back to the current file or a mutable branch.

CI pins CapyCTL `v0.2.0-rc.2` explicitly because the installer's latest-release
lookup does not select pre-releases. For local review, install that version and
set `CAPYCTL_BIN` to its binary before running the script. Offline validation
proves document/source consistency, not runtime compatibility, memory safety,
statistical equivalence or quality.

## Contribute one

Open a pull request that adds `<engine>/<model>-<gpu>/` with a
`deployment.yaml`, a `README.md` and a capyctl-bench report, and a row in the
Recipes table. A recipe is accepted only if:

- it was run through CapyCTL, not against the engine directly;
- it includes a [capyctl-bench](tools/capyctl-bench/) report in `bench/`: the
  results JSON from `capyctl_bench.py run` and the `report.html`, `summary.md`
  and `data.csv` that `capyctl_bench.py report` renders from it (the PNG charts
  are optional);
- its README has the numbers below, measured on the hardware it names;
- it names the exact CapyCTL version (or commit), engine version, model
  revision and drafter revision it was measured with, and the date.

The numbers each recipe reports:

| Number | How |
|---|---|
| Ready time, cold | `capyctl start deployment <name> --wait` after `deploy model`, weights already in the model store |
| Ready time, warm | the same command again after `capyctl stop deployment <name>` has finished |
| Time to first token | streaming chat completion through the CapyCTL inference endpoint, request sent to first content or reasoning token |
| Decode tokens/s, one stream | the same request, (completion tokens - 1) / (last token time - first token time) |
| Peak memory | the peak CapyCTL measured (`capyctl status deployment <name> --json`, `startup.measured`), next to the reservation the deployment holds |

Use three different prompts, `max_tokens: 512`, one request at a time, and
report the median. The capyctl-bench report adds the context sweep and the
concurrency curves; its README explains each metric and the rules that keep
two reports comparable. State the thinking setting and sampling parameters. Commands
and outputs in the README are copied from the run; shorten paths to
`/home/me/...` and replace the machine's name.

A decision model (`api: decisions`, answering `POST /v1/systemone`) generates
no tokens, so its recipe reports these numbers instead, from
`capyctl_bench.py run --decisions --accuracy` through CapyCTL with the bench
defaults (100 timed runs per point; `--plan` prints the request count and an
estimated time first):

| Number | How |
|---|---|
| Ready time, cold and warm | as above |
| Latency p50 and p95, per question | one request at a time, client side, request sent to the whole answer read, at 1, 3 and 5 questions and about 200, 2k and 8k state tokens; per question is the amortized cost |
| Cache | a repeated state against new states, p50 and p95 |
| Requests/s and questions/s | closed loop with 1, 2, 4 and 8 users, each request its own state, with latency and error rate |
| Peak memory | as above, CapyCTL's `startup.measured` next to the reservation |
| Quality | Typed Decisions (all 400 test cases: accuracy, KL, Brier, ECE), the Decision Index components API-Bank, GPQA Diamond and Home appliances (score, coverage, skill; single components, not an index), and AG News and BoolQ (500 rows each, seed 0: accuracy, macro-F1, Brier, NLL, ECE) |
| Revisions | the model revision, and the dataset revisions and row hashes the report lists |

State the engine's decision settings and any `--extra-body`.

A custom engine (one CapyCTL starts from a manifest, registered with
`capyctl engine add --custom`; CapyCTL 0.1.6 or later) goes in
`custom/<model>-<gpu>/`, and its recipe also includes:

- the manifest, as `manifest.yaml`, exactly as it was registered, and the
  `capyctl engine add --custom <executable> --name <profile> --manifest
  manifest.yaml` command with what it printed; the deployment's `engine:` is
  that profile name;
- the engine's exact version (the manifest's `version` and the package
  version installed), and how it was installed;
- the root CapyCTL fingerprinted and its digest, as `engine add` printed them
  (`pinned root` and `installation`), so a reader can tell whether their
  installation matches.

Every pull request runs `capyctl validate config --file` on each
`deployment.yaml` with CapyCTL `v0.2.0-rc.2`. That check is offline: it does not
prove the recipe runs.

## License

Apache-2.0, as CapyCTL. See [LICENSE](LICENSE).
