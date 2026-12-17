# Flint 1.1 NVFP4 on vLLM, sized for 32 GiB on a GB10, 8 streams × 32k

| | |
|---|---|
| Hardware | One NVIDIA GB10 machine (DGX Spark class), 121 GiB unified memory, aarch64 |
| System | Ubuntu 24.04.5 LTS, kernel 6.17.0-1031-nvidia, NVIDIA driver 580.173.02, CUDA 13.0.3 |
| Engine | vLLM `0.34.0` |
| Model | [`RecursiveSI/flint-v1.1-nvfp4`](https://huggingface.co/RecursiveSI/flint-v1.1-nvfp4) at `cfe46781e18094d2cd010f043dafb67c280e6ff1` (W4A16 NVFP4, 21.3 GiB) |
| Keystone | `0.2.3`, `keystone start standalone` |
| Measured | 2026-12-10 |

[Flint 1.1](https://huggingface.co/RecursiveSI/flint-v1.1) (39.8B parameters, about 2.5B
active per token) for several users at once on a GB10, sized to fit 32 GiB: up to 8 requests decoded
together, 32,768 tokens of context for each request, a 8 GiB BF16 KV cache shared by
all of them. **42.4 tokens/s per stream at 8 streams** (334 aggregate) in **30.94 GiB**.

The layout comes from the [GB10 engine comparison](../../comparisons/flint-1.1-engines-gb10/):
of the engine and checkpoint paths that started on this machine, vLLM with the NVFP4
checkpoint was the one that kept each stream near 40 tokens/s at 8 streams. On 30k-token
prompts this recipe measured 40.6 tokens/s on the slowest of 8 streams (an earlier run of the same layout, before the reasoning parser change and not stored here, read 39.2).

Sibling recipes with the same engine and checkpoint: [48 GiB, 64k context](../flint-1.1-nvfp4-48gib-gb10/) and [whole GB10, 128k context](../flint-1.1-nvfp4-gb10/). For 24 GiB there is a
[llama.cpp recipe](../../llamacpp/flint-1.1-q3kxl-24gib-gb10/) (this checkpoint leaves about
1 GiB for the KV cache at that size).

## Run it

The manifest pins the checkpoint at the commit above, so no manual download is needed: the
host downloads and verifies it into its model store on the first start.
`keystone start deployment --wait` waits a limited time for that download (the first start in
this work exited with `model_source_pending` and was run again while the download continued).

```bash
keystone engine add /home/me/vllm-0.34.0-venv
keystone deploy model --file deployment.yaml
keystone start deployment flint-1.1-32gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
# The key goes to curl on stdin (-H @-), so it never appears in the process arguments.
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"flint-1.1-32gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":1024,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

`shardiolabs-bench` 0.3.1, `temperature: 0`: 3 runs a context point with 128 output tokens, 3
rounds a concurrency level with 512 output tokens on the benchmark's varied prompts.

| | |
|---|---|
| Aggregate, 1 / 2 / 4 / 8 streams | **109 / 162 / 246 / 334** tokens/s |
| Per-stream decode, 1 / 2 / 4 / 8 streams | 111 / 82.4 / 62.7 / 42.4 tokens/s |
| TTFT p50, 1 / 2 / 4 / 8 streams | 0.074 / 0.127 / 0.165 / 0.195 s |
| Decode, 1k / 8k / 24k prompt | 109 / 98.8 / 82.3 tokens/s |
| Prompt processing, 1k / 8k / 24k | 5,478 / 7,594 / 6,726 tokens/s |
| Time to first token, 1k / 8k / 24k | 0.18 / 1.06 / 3.60 s |
| Ready time, checkpoint in the page cache (wall time of `keystone start deployment --wait`, not in the raw results) | 58 s |
| Peak GPU memory (all compute processes, `nvidia-smi`) | **30.94 GiB** |

Full output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) ·
[bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency per stream](bench/charts/concurrency-per_stream_tps.png)

### Long shared prompts

A second ladder sends every stream the same long prefix with a different closing question
and 300 output tokens, so the prefix is served from vLLM's prefix cache after the first
request. The figure is the decode rate of the slowest stream.

| Streams | 1 | 2 | 4 | 8 |
|---|---|---|---|---|
| 6.3k-token prompt | 101.6 | 78.7 | 65.7 | 47.4 |
| 29.8k-token prompt | 77.9 | 64.1 | 53.7 | 40.6 |

Cold prompt processing in the same runs: 6,883 tokens/s at 6.3k and 7,302 at 29.8k.
Raw: [bench/ladder-6k.jsonl](bench/ladder-6k.jsonl) · [bench/ladder-30k.jsonl](bench/ladder-30k.jsonl).

## Serving contract

Checked 2026-12-10 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/).

| Manifest | Thinking | Tool call | JSON schema | Cached prompt tokens, turn 2 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | always on; reasoning separated, no tag in `content` | pass | pass | 97.9% | 0.33 → 0.08 s | pass at 21,174 tokens (TTFT 3.2 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: glm47`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `reasoning_parser: deepseek_r1`. On both the default request and the recorded `chat_template_kwargs: {"enable_thinking": false}` request, thinking arrived in the reasoning field and `content` held only the answer. In an earlier check with vLLM's `glm47` reasoning parser, a default request separated cleanly, while a request passing `reasoning_effort: "none"` returned raw `<think>…</think>` text in `content` ([raw](../../comparisons/flint-1.1-engines-gb10/bench/contract/vllm-glm47-reasoning-parser-thinking-off.json)); `reasoning_effort: "none"` was not re-run under `deepseek_r1`.
- **Thinking cannot be turned off.** The verifier's thinking-off check sends `chat_template_kwargs: {"enable_thinking": false}` and is recorded as not passing: the answer is correct and the model still reasons (67 characters of reasoning). Leave room for thinking in `max_tokens`.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** `--enable-prefix-caching`, with `--enable-prompt-tokens-details` so `usage` reports cached tokens. The table shows the share of prompt tokens served from cache on turn 2 of a conversation with a 2k-token shared prefix.

## Memory and context

`context_length` is the limit of one request. The KV cache is one pool for all requests, not
a slot for each. In a direct launch of the same checkpoint the engine log reported 486,748
tokens for 17.34 GiB of BF16 KV cache (the log is not stored here); in proportion, 8 GiB
is an **estimate** of about 224,600 tokens, below 8 × 32,768 = 262,144. So 8 requests cannot all hold a full context at once; about 6.9 full contexts fit, and typical agent prompts (tens of thousands of tokens, mostly shared prefix) fit 8 at a time.

`--kv-cache-dtype fp8` would halve the cache, but vLLM 0.34.0 stopped with an
`AssertionError` at engine start with this model.

## Sampling

The manifest sets no sampler flags, so the checkpoint's `generation_config.json` and vLLM
defaults apply unless the request overrides them. Flint 1.1's model card recommends
`temperature: 1.0`, `top_p: 0.95`, `top_k: 20`. The measurements on this page use
`temperature: 0`.

## Accuracy

Through Keystone 0.2.3 with the repo's
[chat comparison scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py)
and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/),
`temperature: 0`:

- **GSM8K:** **237/250 (94.8%)**, 4 truncated at the 4,096-token cap, 0 errors (invoked at 8 concurrent streams; concurrency is not stored inside the JSON: [bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json)).
- **Tool calls:** **27/30** (invoked at 4 concurrent streams with a 2,048-token cap; runner settings are not stored inside the JSON: [bench/accuracy-tools.json](bench/accuracy-tools.json)). Not passing: `convert_timezone` (`finish_reason: length`), `create_ticket` (`finish_reason: tool_calls`), `schedule_meeting` (`finish_reason: length`).

## Limits

- Drafter: vLLM 0.34.0 did not start with [`incoai/Flint-DFlash2`](https://huggingface.co/incoai/Flint-DFlash2) (`Model does not support EAGLE3 interface`), so this recipe has none.
- Per-stream speed falls with prompt length: 109 tokens/s after a 1k prompt, 82.3 after 24k.
- 8 streams on 30k-token prompts is at the 40 tokens/s mark, not clearly above it; see the [comparison](../../comparisons/flint-1.1-engines-gb10/) for 6, 10 and 12 streams.
