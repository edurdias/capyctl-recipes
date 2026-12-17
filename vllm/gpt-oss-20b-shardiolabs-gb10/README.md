# GPT-OSS-20B Shardio Labs MXFP4 + FP8 attention on vLLM 0.34.0, one GB10

Re-verified through Keystone 0.2.3 on vLLM 0.34.0.

| | |
|---|---|
| Hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, kernel `6.17.0-1031-nvidia`, NVIDIA driver 580.173.02, CUDA 13.0 |
| Engine | vLLM 0.34.0 (torch 2.14.0+cu130, transformers 5.22.2) |
| Model | [`shardiolabs/gpt-oss-20b-MXFP4-FP8`](https://huggingface.co/shardiolabs/gpt-oss-20b-MXFP4-FP8) at `66d5d29bb56ebef0d24c0333b7646d058b581170`; unchanged OpenAI MXFP4 experts, per-channel FP8 E4M3 attention, BF16 head/embedding/router; Quark format |
| Drafter | None |
| Keystone | 0.2.3 release, standalone; explicit `lmcache: off` |
| Measured | 2026-12-11 (vLLM 0.34.0 refresh through Keystone 0.2.3) |

**Use this recipe without a drafter across context lengths.** On vLLM 0.34.0 through Keystone 0.2.3, this recipe measures **57.0 tokens/s aggregate (57.7 per stream) at C1 and 197 tokens/s aggregate (24.9 per stream) at C8**, holding **58.9–53.5 tokens/s** across 0.5k–32k context, with **238/250 (95.2%) GSM8K** and **29/30 tools**. The [comparison](../../comparisons/gpt-oss-20b-builds-gb10/) retains every measured alternative, including OpenAI's baseline checkpoint and drafter ablations.

### The checkpoint

Made from [`openai/gpt-oss-20b`](https://huggingface.co/openai/gpt-oss-20b) at `6cee5e81ee83917806bbde320786a8fb61efebee` with [`convert/`](convert/):

| Tensors | Stored format |
|---|---|
| Routed expert weights and E8M0 scales | Original MXFP4, group 32; reversible per-expert Quark layout |
| Expert biases | Original BF16, byte-identical |
| Attention: 96 Q/K/V/O projection matrices | FP8 E4M3, FP32 multiplicative scale per output channel; dynamic FP8 inputs at runtime |
| Output head, input embedding, routers, norms, sinks and other biases | Unchanged BF16 |
| KV cache | Selected by serving flags: FP8 E4M3 (`kv_cache_dtype: fp8_e4m3`) |

Batch-one weight-read arithmetic falls from 3.708 to 3.072 GB/token (-17.2%). Tensor payload is 13,125,022,848 bytes. See [`convert/checkpoint-audit.json`](convert/checkpoint-audit.json) and [the agreement method](../../comparisons/gpt-oss-20b-builds-gb10/tensors/NOTES.md).

### The settings

- **No drafter:** preserves consistent speed across long prompts without long-context regression.
- **131,072 context, max 16 requests, 40 GiB FP8 E4M3 KV pool, `--max-cudagraph-capture-size 16`, `--no-enable-prefix-caching`, `lmcache: off`, `residency: restart_only`.**
- **Harmony parsers:** `reasoning_parser: openai_gptoss` and `tool_call_parser: openai`. Speed benchmarks pass `reasoning_effort: low`.

## Run it

Place `o200k_base.tiktoken` (SHA-256 `446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d`, from [OpenAI's tokenizer assets](https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken)) in a local tokenizer directory, register vLLM 0.34.0, and start Keystone 0.2.3 standalone:

```bash
CUDA_HOME=/usr/local/cuda-13.0 keystone engine add /path/to/vllm-0.34.0-venv \
  --name vllm \
  --env TIKTOKEN_ENCODINGS_BASE=/path/to/gpt-oss-tokenizer
keystone start standalone \
  --set host.resource_policy.memory.system.managed_limit=104GiB \
  --set host.resource_policy.memory.system.free_reserve=10GiB
```

From this recipe directory in another terminal:

```bash
keystone deploy model --file deployment.yaml
keystone start deployment gpt-oss-20b-keystone-vllm --wait
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'Content-Type: application/json' \
  -d '{"model":"gpt-oss-20b-keystone-vllm","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"temperature":0,"max_tokens":512,"reasoning_effort":"low"}' <<< "Authorization: Bearer $KEY"
```

The shipped [`deployment.yaml`](deployment.yaml) pins `shardiolabs/gpt-oss-20b-MXFP4-FP8@66d5d29bb56ebef0d24c0333b7646d058b581170` with explicit runtime files and validated offline on both Keystone `0.2.0-rc.2` and `0.2.3`. The qualification run used a hash-verified local copy of the pinned commit with no engine setting changes.

## Measured through Keystone 0.2.3 (vLLM 0.34.0)

| Measurement | vLLM 0.34.0 (Keystone 0.2.3) | Prior vLLM 0.32.0 (Keystone 0.1.12) |
|---|---:|---:|
| Ready, cold (first start + digest + compile; recorded outside `bench/`) | **98.83 s** | — |
| Ready, warm restart *(recorded outside `bench/`)* | **78.49 s** | — |
| Aggregate tokens/s, 1 / 2 / 4 / **8** streams (`reasoning_effort: low`) | **57.0 / 93.8 / 133 / 197** | 57.77 (c1) / 196.71 (c8) |
| Per-stream decode, 1 / 2 / 4 / 8 streams (tok/s) | **57.7 / 47.6 / 33.7 / 24.9** | — |
| Short TTFT p50, 1 / 2 / 4 / 8 streams (s) | **0.123 / 0.131 / 0.204 / 0.248** | — |
| Context decode, 0.5k / 2k / 8k / 16k / 32k (tok/s) | **58.9 / 58.6 / 57.5 / 56.0 / 53.5** | 56.25 (8k) / 52.30 (32k) |
| Context prompt processing, 0.5k / 2k / 8k / 16k / 32k (tok/s) | **3,224 / 6,737 / 7,707 / 7,314 / 6,271** | — |
| Context TTFT, 0.5k / 2k / 8k / 16k / 32k (s) | **0.155 / 0.302 / 1.05 / 2.20 / 5.15** | — |
| Engine GPU memory (`VLLM::EngineCore`, ready / post-bench; recorded outside `bench/`) | 56,905 / 56,989 MiB (55.6 GiB) | — |
| Peak sampled unified memory in use (`MemTotal - MemAvailable`, `bench/results.json`) | **66.2 GiB** | — |
| GSM8K-250 / Tools-30 | **238/250 (95.2%, 3 trunc)** / **29/30** | 237/250 / 30/30 |

Full `shardiolabs-bench 0.3.1` output (2 runs per context point, 128 output tokens; 3 rounds at 1, 2, 4, and 8 streams, 512 output tokens, `temperature: 0`, `reasoning_effort: low`): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Single-stream decode speed by prompt length](bench/charts/context-decode_tps.png)

![Aggregate throughput across 1 to 8 concurrent streams](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-11 through Keystone 0.2.3 on vLLM 0.34.0 with [verify_chat_contract.py](../../tools/chat-contract/):

| Check | Result | Detail | Raw |
|---|---|---|---|
| Thinking on (default) | **pass** | `content: "391"`, `reasoning_len: 126`, zero tag leaks | [contract.json](bench/contract/contract.json) |
| Low reasoning effort (`reasoning_effort: low`) | **pass** | `content: "399"`, `reasoning_len: 20`, zero tag leaks | [contract.json](bench/contract/contract.json) |
| Tool call (`openai` parser) | **pass** | `get_weather({"city":"Lisbon","unit":"celsius"})`, `finish_reason: tool_calls` (`0.944 s`) | [contract.json](bench/contract/contract.json) |
| JSON schema (`response_format`) | **pass** | Exact strict schema match (`name`, `score`, `tags`) | [contract.json](bench/contract/contract.json) |
| Prefix caching | disabled | Explicitly off (`--no-enable-prefix-caching` in manifest) | [contract.json](bench/contract/contract.json) |
| Long-context retrieval (32k) | **pass** | Exact needle `ORBIT-9481-COBALT` at 29,031 tokens (TTFT `4.50 s`) | [contract.json](bench/contract/contract.json) |

## Accuracy

Run through Keystone 0.2.3 on vLLM 0.34.0 (`temperature: 0`, 8 concurrent streams, default reasoning effort) using the repo's [scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K-250 (`max_tokens: 8192`):** **238/250 (95.2%)**, 3 truncated, **0 HTTP errors** ([bench/gsm8k.json](bench/gsm8k.json)).
- **Tools-30 (`max_tokens: 4096`):** **29/30 (96.7%)**, **0 HTTP errors** ([bench/tools.json](bench/tools.json); missed only `translate_text`, where the model replied directly in text with zero raw markup leaked).

## License

Apache-2.0 derivative of [OpenAI GPT-OSS-20B](https://huggingface.co/openai/gpt-oss-20b). Independent conversion, not an OpenAI release or endorsement. Preserve the upstream license and usage policy.
