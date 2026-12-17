# GPT-OSS-120B: MXFP4 experts and FP8 attention on vLLM 0.34.0, one GB10

Re-verified through Keystone 0.2.3 on vLLM 0.34.0. Converts OpenAI's pinned GPT-OSS-120B checkpoint for one GB10. [Weights](https://huggingface.co/shardiolabs/gpt-oss-120b-MXFP4-FP8) · [comparison and raw evidence](../../comparisons/gpt-oss-120b-builds-gb10/) · [model card](convert/MODEL_CARD.md).

| | |
|---|---|
| Hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, kernel `6.17.0-1031-nvidia`, NVIDIA driver 580.173.02, CUDA 13.0 |
| Engine | vLLM 0.34.0 (torch 2.14.0+cu130, transformers 5.22.2) |
| Model | [`shardiolabs/gpt-oss-120b-MXFP4-FP8`](https://huggingface.co/shardiolabs/gpt-oss-120b-MXFP4-FP8) at `628e2ca15177aaea61dfe8cb4fbe1be9737129dc` (unchanged MXFP4 experts, per-channel FP8 E4M3 attention, 64,294,452,864-byte tensor payload) |
| Keystone | 0.2.3 release; `keystone start standalone`; `lmcache: off` |
| Measured | 2026-12-11 (vLLM 0.34.0 refresh through Keystone 0.2.3) |

## What changed

OpenAI's MXFP4 experts, E8M0 scales and expert biases are preserved in a reversible per-expert Quark layout. Only the 144 attention Q/K/V/O matrices change to E4M3 FP8 with one FP32 multiplicative scale per output channel (`max(abs(weight))/448`, clamped to positive FP32 tiny). The BF16 output head, embeddings, routers, norms, sinks and other biases remain unchanged. No calibration or fine-tuning is used.

The exhaustive CPU audit covers 687 source tensors and 28,263 output tensors. All 216 expert packed-weight/scale/bias tensors reconstruct byte-identically, all retained tensors are unchanged, and attention bytes/scales match the conversion rule. Tensor payload is 64,294,452,864 bytes. Shape-derived serialized selected-weight reads fall from **5.003 to 4.049 GB/token** (19.076% reduction).

## Measured through Keystone 0.2.3 (vLLM 0.34.0)

| Measurement | vLLM 0.34.0 (Keystone 0.2.3) | Prior vLLM 0.32.0 (Keystone 0.1.12) |
|---|---:|---:|
| Ready, cold (first start + digest + compile; recorded outside `bench/`) | 521.89 s | 480.64 s |
| Ready, warm restart *(recorded outside `bench/`)* | 377.52 s | — |
| Aggregate tokens/s, 1 / 2 / 4 / **8** streams (`reasoning_effort: low`) | **43.5 / 65.1 / 86.5 / 110** | 45.3 (c1 decode) / 66.9 / 88.2 / 112.1 |
| Per-stream decode, 1 / 2 / 4 / 8 streams (tok/s) | **44.5 / 33.5 / 22.1 / 14.0** | — |
| Short TTFT p50, 1 / 2 / 4 / 8 streams (s) | 0.282 / 0.459 / 0.529 / 0.771 | — |
| Context decode, 0.5k / 2k / 8k / 16k / 32k (tok/s) | **45.0 / 45.7 / 43.7 / 42.6 / 40.3** | 43.8 (8k) / 40.3 (32k) |
| Context prompt processing, 0.5k / 2k / 8k / 16k / 32k (tok/s) | 1,505 / 3,671 / 4,198 / 4,039 / 3,553 | — |
| Context TTFT, 0.5k / 2k / 8k / 16k / 32k (s) | 0.333 / 0.554 / 1.92 / 3.99 / 9.09 | — |
| Engine GPU memory (`VLLM::EngineCore`, ready / post-bench; recorded outside `bench/`) | 76,859 / 76,959 MiB (75.1–75.2 GiB) | — |
| Peak sampled unified memory in use (`MemTotal - MemAvailable`, `bench/results.json`) | **86.6 GiB** (35.4 GiB available at ready, recorded outside `bench/`) | 39.7 GiB min avail |
| GSM8K-250 / Tools-30 | **241/250 (96.4%, 0 trunc)** / **29/30** | 239/250 (0 trunc) / 30/30 |

Full `shardiolabs-bench 0.3.1` output (2 runs per context point, 128 output tokens; 3 rounds at 1, 2, 4, and 8 streams, 512 output tokens, `temperature: 0`, `reasoning_effort: low`): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length](bench/charts/context-decode_tps.png)

![Aggregate throughput across 1 to 8 concurrent streams](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 on vLLM 0.34.0 with [verify_chat_contract.py](../../tools/chat-contract/):

| Check | Result | Detail | Raw |
|---|---|---|---|
| Thinking on (default) | **pass** | `content: "391"`, `reasoning_len: 166`, zero tag leaks | [contract.json](bench/contract/contract.json) |
| Low reasoning effort (`reasoning_effort: low`) | **pass** | `content: "399"`, `reasoning_len: 55`, zero tag leaks | [contract.json](bench/contract/contract.json) |
| Tool call (`openai` parser) | **pass** | `get_weather({"city":"Lisbon","unit":"celsius"})`, `finish_reason: tool_calls` | [contract.json](bench/contract/contract.json) |
| JSON schema (`response_format`) | **pass** | Exact strict schema match (`name`, `score`, `tags`) | [contract.json](bench/contract/contract.json) |
| Prefix caching | disabled | Explicitly off (`--no-enable-prefix-caching` in manifest) | [contract.json](bench/contract/contract.json) |
| Long-context retrieval (32k) | **pass** | Exact needle `ORBIT-9481-COBALT` at 29,031 tokens (TTFT `8.008 s`) | [contract.json](bench/contract/contract.json) |

## Accuracy

Run through Keystone 0.2.3 on vLLM 0.34.0 (`temperature: 0`, 8 concurrent streams, default reasoning effort) using the repo's [scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250 (`max_tokens: 8192`):** **241/250 (96.4%)**, **0 truncated**, **0 HTTP errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30 (`max_tokens: 4096`):** **29/30 (96.7%)**, **0 HTTP errors** ([bench/tools.json](bench/tools.json); missed only `compute_bmi`, where the model answered in plain text with zero raw markup leaked).

Original full comparison results (including 110k decode, HumanEval 157/164, 47/48 long-context retrieval up to 111k, and 100/100 strict copy) are preserved in [comparison and raw evidence](../../comparisons/gpt-oss-120b-builds-gb10/).

## Loading and allocator finding

Explicit lazy loading (`safetensors_load_strategy: lazy`) plus `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` prevents CUDA caching-allocator fragmentation across the 28,263 output tensors during shard loading. Register the engine with `--approve-env PYTORCH_CUDA_ALLOC_CONF`; do not remove the variable.

## Run it

Place `o200k_base.tiktoken` (SHA-256 `446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d`) in a local tokenizer directory, register vLLM 0.34.0, and start Keystone 0.2.3 standalone:

```bash
CUDA_HOME=/usr/local/cuda-13.0 keystone engine add /path/to/vllm-0.34.0-venv \
  --name vllm \
  --env TIKTOKEN_ENCODINGS_BASE=/path/to/gpt-oss-tokenizer \
  --approve-env PYTORCH_CUDA_ALLOC_CONF
keystone start standalone \
  --set host.resource_policy.memory.system.managed_limit=104GiB \
  --set host.resource_policy.memory.system.free_reserve=10GiB
```

In another terminal, from this directory:

```bash
keystone deploy model --file deployment.yaml
keystone start deployment gpt-oss-120b-keystone-vllm --wait
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'Content-Type: application/json' \
  -d '{"model":"gpt-oss-120b-keystone-vllm","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"temperature":0,"max_tokens":512,"reasoning_effort":"low"}' <<< "Authorization: Bearer $KEY"
```

The shipped [`deployment.yaml`](deployment.yaml) pins `shardiolabs/gpt-oss-120b-MXFP4-FP8@628e2ca15177aaea61dfe8cb4fbe1be9737129dc` with explicit runtime files and validated offline on both Keystone `0.2.0-rc.2` and `0.2.3`. The vLLM 0.34.0 qualification run converted the pinned local OpenAI source with `convert/mixed_attention.py` (`64,294,452,864` bytes, 216 expert tensors, identical payload) and changed no engine settings.

## Conversion

The conversion uses torch and safetensors, CPU only, buffers at most one layer, and never reconstructs whole-model BF16:

```sh
python3 -B convert/download_source.py --help
CUDA_VISIBLE_DEVICES='' python3 -B convert/mixed_attention.py /path/to/gpt-oss-120b /path/to/gpt-oss-120b-MXFP4-FP8 --scale channel
CUDA_VISIBLE_DEVICES='' python3 -B convert/audit_mixed.py /path/to/gpt-oss-120b /path/to/gpt-oss-120b-MXFP4-FP8 --vllm-root "$VLLM_PACKAGE" --out checkpoint-audit.json
```

## License

Apache-2.0 derivative of [OpenAI GPT-OSS-120B](https://huggingface.co/openai/gpt-oss-120b). Independent conversion, not an OpenAI release or endorsement. Preserve the upstream license and usage policy.
