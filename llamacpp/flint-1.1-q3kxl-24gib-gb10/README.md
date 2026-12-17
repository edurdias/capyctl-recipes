# Flint 1.1 UD-Q3_K_XL on llama.cpp, sized for 24 GiB on a GB10, 4 streams × 32k

| | |
|---|---|
| Hardware | One NVIDIA GB10 machine (DGX Spark class), 121 GiB unified memory, aarch64 |
| System | Ubuntu 24.04.5 LTS, kernel 6.17.0-1031-nvidia, NVIDIA driver 580.173.02, CUDA 13.0.3 |
| Engine | llama.cpp `llama-server` `1.1.0`, commit `1715275`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/flint-v1.1-GGUF`](https://huggingface.co/unsloth/flint-v1.1-GGUF) at `3a53d35c54c9cc25c24d535df4d262e10ab04b33`, `flint-v1.1-UD-Q3_K_XL.gguf` (17.27 GiB) |
| Keystone | `0.2.3`, `keystone start standalone` |
| Measured | 2026-12-10 |

[Flint 1.1](https://huggingface.co/RecursiveSI/flint-v1.1) (39.8B parameters, about 2.5B
active per token) sized to fit 24 GiB on a GB10: all layers on the GPU, 4 fixed 32,768-token
slots with `q8_0` KV cache. **48.8 tokens/s per stream at 4 streams** (189 aggregate) on the
benchmark's varied prompts in **20.00 GiB**.

The layout comes from the [GB10 engine comparison](../../comparisons/flint-1.1-engines-gb10/):
vLLM with the 21.3 GiB NVFP4 checkpoint needs 22.7 GiB before its KV cache, leaving roughly
1 GiB for KV under a 24 GiB cap. Moving down to the 17.27 GiB `UD-Q3_K_XL` GGUF on
llama.cpp leaves room for four full 32k slots while matching the NVFP4 recipes on GSM8K
(237/250).

For 32 GiB and up, vLLM with the NVFP4 checkpoint holds twice as many streams at higher
long-prompt speed: [32 GiB, 8×32k](../../vllm/flint-1.1-nvfp4-32gib-gb10/),
[48 GiB, 8×64k](../../vllm/flint-1.1-nvfp4-48gib-gb10/), and
[whole GB10, 8×128k](../../vllm/flint-1.1-nvfp4-gb10/).

## Run it

The manifest pins the GGUF file at the commit above, so no manual download is needed: the
host downloads and verifies it into its model store on the first start.
`keystone start deployment --wait` waits a limited time for that download; if the first call
exits with `model_source_pending`, run it again while the download finishes.

```bash
keystone engine add /home/me/llamacpp-v1.1.0/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment flint-1.1-24gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
# The key goes to curl on stdin (-H @-), so it never appears in the process arguments.
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"flint-1.1-24gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":1024,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

`shardiolabs-bench` 0.3.1, `temperature: 0`: 3 runs a context point with 128 output tokens, 3
rounds a concurrency level with 512 output tokens on the benchmark's varied prompts.

| | |
|---|---|
| Aggregate, 1 / 2 / 3 / 4 streams | **76.2 / 127 / 92.3 / 189** tokens/s |
| Per-stream decode, 1 / 2 / 3 / 4 streams | 77.3 / 65.0 / 31.3 / 48.8 tokens/s |
| TTFT p50, 1 / 2 / 3 / 4 streams | 0.114 / 0.205 / 0.295 / 0.324 s |
| TTFT p95, 1 / 2 / 3 / 4 streams | 0.122 / 0.216 / 0.321 / 0.333 s |
| Decode, 1k / 8k / 24k prompt | 74.3 / 66.7 / 58.0 tokens/s |
| Prompt processing, 1k / 8k / 24k | 2,878 / 3,461 / 3,275 tokens/s |
| Time to first token, 1k / 8k / 24k | 0.351 / 2.31 / 7.39 s |
| Peak GPU memory (all compute processes, `nvidia-smi`) | **20.00 GiB** (against `resources: {gpu: 23GiB, ram: 1GiB}`) |

The 3-stream concurrency median dipped below 4 streams in the recorded sweep (31.3 against
48.8 tokens/s per stream); the raw per-round numbers are kept in [bench/results.json](bench/results.json).

Full output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) ·
[bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency per stream](bench/charts/concurrency-per_stream_tps.png)

### Long shared prompts

A second ladder sends every stream the same long prefix with a different closing question
and 300 output tokens. The figure is the decode rate of the slowest stream.

| Streams | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| 6.3k-token prompt | 69.2 | 50.1 | 26.5 | 36.9 |
| 29.8k-token prompt | 55.1 | 21.0 | 18.3 | 16.1 |

Cold prompt processing in the same runs: 3,254 tokens/s at 6.3k and 3,738 at 29.8k.
Unlike vLLM's shared prefix cache, llama.cpp keeps a separate KV cache per slot, so streams
2 to 4 did not hit slot 0's cached prefix on their first request (`cached_min: 0` at 6.3k
and `6,301` leftover tokens at 29.8k), giving 4-stream TTFT median / max of 1.71 / 2.13 s at
6.3k and 2.05 / 8.38 s at 29.8k.
Raw: [bench/ladder-6k.jsonl](bench/ladder-6k.jsonl) · [bench/ladder-30k.jsonl](bench/ladder-30k.jsonl).

## Serving contract

Checked 2026-12-10 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/).

| Manifest | Thinking | Tool call | JSON schema | Cached prompt tokens, turn 2 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | always on; reasoning separated, no tag in `content` | pass | pass | 99.3% | 0.70 → 0.12 s | pass at 21,174 tokens (TTFT 6.6 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto`. Thinking arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking cannot be turned off.** The verifier's thinking-off check sends `chat_template_kwargs: {"enable_thinking": false}` and is recorded as not passing: the answer is correct (`399`) and no tag leaks into `content`, but the model still emits 67 characters of reasoning. Leave room for thinking in `max_tokens`.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** llama.cpp's prompt cache stays on by default. Turn 2 of a conversation with a 2k-token shared prefix hit 99.28% (`2,077 / 2,092` prompt tokens), cutting TTFT from 0.70 s to 0.12 s.

## Memory and context

`llama-server` allocates 4 fixed slots of 32,768 tokens (`131,072` KV tokens total) with
`kv_cache_dtype: q8_0` and FlashAttention on. Peak GPU memory stayed flat at **20.00 GiB**
across all context lengths and concurrency levels, leaving about 3 GiB of headroom under the
23 GiB reservation for a 24 GiB GPU.

## Sampling

The manifest sets no sampler flags (`--temp`, `--top-p`, `--top-k`), so callers control
sampling per request. Flint 1.1's model card recommends `temperature: 1.0`, `top_p: 0.95`,
`top_k: 20`. The measurements on this page use `temperature: 0`.

## Accuracy

Through Keystone 0.2.3 with the repo's
[chat comparison scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py)
and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/),
`temperature: 0`:

- **GSM8K:** **237/250 (94.8%)**, 4 truncated at the 4,096-token cap, 0 errors ([bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json)).
- **Tool calls:** **27/30** (invoked with a 2,048-token cap; runner settings are not stored inside the JSON: [bench/accuracy-tools.json](bench/accuracy-tools.json)). All three misses hit the output token limit (`finish_reason: length`): `create_calendar_event`, `send_email`, `schedule_meeting`.

## Limits

- Validated on a unified-memory GB10, not on a discrete 24 GB card: the 20.00 GiB peak fits a 24 GiB card with headroom, while decode speed reflects GB10 memory bandwidth rather than a discrete GPU's.
- Per-stream speed at long shared prompts drops past 2 streams (36.9 tokens/s at 4×6.3k and 16.1 at 4×29.8k on the slowest stream), alongside higher cold/partial-prefill TTFT on slots 1–3 (max 2.13 s and 8.38 s).
- DFlash2 speculative decoding (`incoai/Flint-DFlash2-GGUF`) was measured on `UD-Q4_K_XL` in the [GB10 comparison](../../comparisons/flint-1.1-engines-gb10/): it helped at 1–2 streams (+35% / +18%) but slowed 4–8 streams and added 2.6 GiB, so this concurrent recipe omits it.
