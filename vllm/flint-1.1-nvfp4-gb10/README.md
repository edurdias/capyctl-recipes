# Flint 1.1 NVFP4 on vLLM, one whole GB10, 8 streams × 128k

| | |
|---|---|
| Hardware | One NVIDIA GB10 machine (DGX Spark class), 121 GiB unified memory, aarch64 |
| System | Ubuntu 24.04.5 LTS, kernel 6.17.0-1031-nvidia, NVIDIA driver 580.173.02, CUDA 13.0.3 |
| Engine | vLLM `0.34.0` |
| Model | [`RecursiveSI/flint-v1.1-nvfp4`](https://huggingface.co/RecursiveSI/flint-v1.1-nvfp4) at `cfe46781e18094d2cd010f043dafb67c280e6ff1` (W4A16 NVFP4, 21.3 GiB) |
| Keystone | `0.2.3`, `keystone start standalone`, `managed_limit: 90GiB` (see Run it) |
| Measured | 2026-12-10 |

[Flint 1.1](https://huggingface.co/RecursiveSI/flint-v1.1) (39.8B parameters, about 2.5B
active per token) for several users at once on a GB10, using the whole machine: up to 8 requests decoded
together, 131,072 tokens of context for each request, a 40 GiB BF16 KV cache shared by
all of them. **42.8 tokens/s per stream at 8 streams** (337 aggregate) in **62.95 GiB**.

The layout comes from the [GB10 engine comparison](../../comparisons/flint-1.1-engines-gb10/):
of the engine and checkpoint paths that started on this machine, vLLM with the NVFP4
checkpoint was the one that kept each stream near 40 tokens/s at 8 streams. On 30k-token
prompts this recipe measured 35.4 tokens/s on the slowest of 8 streams, against 40.2 and 40.6 for the 48 GiB and 32 GiB recipes on the same test; the cause was not investigated.

Sibling recipes with the same engine and checkpoint: [32 GiB, 32k context](../flint-1.1-nvfp4-32gib-gb10/) and [48 GiB, 64k context](../flint-1.1-nvfp4-48gib-gb10/). For 24 GiB there is a
[llama.cpp recipe](../../llamacpp/flint-1.1-q3kxl-24gib-gb10/) (this checkpoint leaves about
1 GiB for the KV cache at that size).

## Run it

The manifest pins the checkpoint at the commit above, so no manual download is needed: the
host downloads and verifies it into its model store on the first start.
`keystone start deployment --wait` waits a limited time for that download (the first start in
this work exited with `model_source_pending` and was run again while the download continued).

Keystone's CLI refusal messages during deployment sized this manifest at 71.8 GiB of unified
memory, above a GB10 standalone's default 60.8 GiB managed limit (`capacity_blocked`; those
CLI outputs are not stored in `bench/`). The measured run set this in the standalone's
configuration and restarted it (`108GiB` was refused by Keystone because the limit plus the
free reserve exceeds machine memory):

```yaml
host:
  resource_policy:
    memory:
      system:
        managed_limit: 90GiB
```

```bash
keystone engine add /home/me/vllm-0.34.0-venv
keystone deploy model --file deployment.yaml
keystone start deployment flint-1.1-gb10 --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
# The key goes to curl on stdin (-H @-), so it never appears in the process arguments.
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"flint-1.1-gb10","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":1024,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

`shardiolabs-bench` 0.3.1, `temperature: 0`: 3 runs a context point with 128 output tokens, 3
rounds a concurrency level with 512 output tokens on the benchmark's varied prompts.

| | |
|---|---|
| Aggregate, 1 / 2 / 4 / 8 streams | **108 / 161 / 247 / 337** tokens/s |
| Per-stream decode, 1 / 2 / 4 / 8 streams | 110 / 82.1 / 62.9 / 42.8 tokens/s |
| TTFT p50, 1 / 2 / 4 / 8 streams | 0.085 / 0.132 / 0.167 / 0.210 s |
| Decode, 1k / 8k / 24k / 48k / 96k prompt | 108 / 97.3 / 78.5 / 63.7 / 46.4 tokens/s |
| Prompt processing, 1k / 8k / 24k / 48k / 96k | 5,153 / 7,463 / 6,643 / 5,423 / 3,955 tokens/s |
| Time to first token, 1k / 8k / 24k / 48k / 96k | 0.19 / 1.08 / 3.64 / 8.90 / 24.43 s |
| Ready time, checkpoint in the page cache (wall time of `keystone start deployment --wait`, not in the raw results) | 63 s |
| Peak GPU memory (all compute processes, `nvidia-smi`) | **62.95 GiB** |

Full output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) ·
[bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency per stream](bench/charts/concurrency-per_stream_tps.png)

### Long shared prompts

A second ladder sends every stream the same long prefix with a different closing question
and 300 output tokens, so the prefix is served from vLLM's prefix cache after the first
request. The figure is the decode rate of the slowest stream.

| Streams | 1 | 4 | 8 |
|---|---|---|---|
| 6.3k-token prompt | 99.7 | 63.1 | 47.3 |
| 29.8k-token prompt | 74.5 | 51.5 | 35.4 |

Cold prompt processing in the same runs: 6,812 tokens/s at 6.3k and 7,197 at 29.8k.
Raw: [bench/ladder-6k.jsonl](bench/ladder-6k.jsonl) · [bench/ladder-30k.jsonl](bench/ladder-30k.jsonl).

## Serving contract

Checked 2026-12-10 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/).

| Manifest | Thinking | Tool call | JSON schema | Cached prompt tokens, turn 2 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | always on; reasoning separated, no tag in `content` | pass | pass | 97.9% | 0.34 → 0.09 s | pass at 84,774 tokens (TTFT 20.3 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `tool_call_parser: glm47`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `reasoning_parser: deepseek_r1`. On both the default request and the recorded `chat_template_kwargs: {"enable_thinking": false}` request, thinking arrived in the reasoning field and `content` held only the answer. In an earlier check with vLLM's `glm47` reasoning parser, a default request separated cleanly, while a request passing `reasoning_effort: "none"` returned raw `<think>…</think>` text in `content` ([raw](../../comparisons/flint-1.1-engines-gb10/bench/contract/vllm-glm47-reasoning-parser-thinking-off.json)); `reasoning_effort: "none"` was not re-run under `deepseek_r1`.
- **Thinking cannot be turned off.** The verifier's thinking-off check sends `chat_template_kwargs: {"enable_thinking": false}` and is recorded as not passing: the answer is correct and the model still reasons (67 characters of reasoning). Leave room for thinking in `max_tokens`.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** `--enable-prefix-caching`, with `--enable-prompt-tokens-details` so `usage` reports cached tokens. The table shows the share of prompt tokens served from cache on turn 2 of a conversation with a 2k-token shared prefix.

## Memory and context

`context_length` is the limit of one request. The KV cache is one pool for all requests, not
a slot for each. In a direct launch of the same checkpoint the engine log reported 486,748
tokens for 17.34 GiB of BF16 KV cache (the log is not stored here); in proportion, 40 GiB
is an **estimate** of about 1,122,800 tokens, above 8 × 131,072 = 1,048,576. By that estimate 8 requests can each hold a full context.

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
- **Tool calls:** **28/30** (invoked at 4 concurrent streams with a 2,048-token cap; runner settings are not stored inside the JSON: [bench/accuracy-tools.json](bench/accuracy-tools.json)). Not passing: `run_sql` (`finish_reason: length`), `schedule_meeting` (`finish_reason: length`).

## Limits

- Drafter: vLLM 0.34.0 did not start with [`incoai/Flint-DFlash2`](https://huggingface.co/incoai/Flint-DFlash2) (`Model does not support EAGLE3 interface`), so this recipe has none.
- Per-stream speed falls with prompt length: 108 tokens/s after a 1k prompt, 46.4 after 96k.
- On 29.8k-token prompts, 8 streams measured **35.4 tokens/s** on the slowest stream — below the 40 tokens/s target and below the 40.6 and 40.2 tokens/s of the 32 and 48 GiB recipes on the same test (the cause was not investigated; see the [comparison](../../comparisons/flint-1.1-engines-gb10/) for the full ladder).
