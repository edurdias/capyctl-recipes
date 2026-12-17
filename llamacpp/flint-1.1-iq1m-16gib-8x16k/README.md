# Flint 1.1 UD-IQ1_M on llama.cpp, 16 GB card, 8 streams × 16k

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (Keystone card limit 14.7 GiB), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`unsloth/flint-v1.1-GGUF`](https://huggingface.co/unsloth/flint-v1.1-GGUF) at `3a53d35c54c9cc25c24d535df4d262e10ab04b33`, `flint-v1.1-UD-IQ1_M.gguf` (10.62 GiB) |
| Keystone | `0.2.3`, `keystone start standalone` |
| Measured | 2026-12-09 |

The concurrent recipe for [Flint 1.1](https://huggingface.co/RecursiveSI/flint-v1.1)
(39.8B parameters, about 2.5B active per token) on a 16 GB card: every layer on the GPU,
8 slots of 16,384 tokens with a `q8_0` KV cache, **495 tokens/s aggregate at 8 streams** in
**13.32 GiB**. `UD-IQ1_M` is the largest of the checkpoints tried that leaves room for 8×16k
on this card; `UD-Q2_K_XL` and `UD-IQ3_XXS` do not fit that layout.

For one user at a time, [Atomic Engine with `UD-IQ3_XXS`](../../custom/flint-1.1-atomic/)
is the better choice on 8 and 12 GB cards (a larger checkpoint at higher single-stream
speed). On a 16 GB card it serves the larger checkpoint at 145 tokens/s against this
recipe's 151 at one stream. The [engine comparison](../../comparisons/flint-1.1-engines-small-cards/)
has the whole matrix.

## Run it

The manifest pins the GGUF at the commit above, so no manual download is needed: the host
downloads and verifies it into its model store on the first start.
`keystone start deployment --wait` waits at most 900 s for that download; if it takes longer, the
command exits with `model_source_pending` while the download continues, and running it again
resumes the wait.

```bash
keystone engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment flint-1.1-16gib-iq1m-8x16k --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
# The key goes to curl on stdin (-H @-), so it never appears in the process arguments.
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"flint-1.1-16gib-iq1m-8x16k","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":1024,"temperature":0}' <<< "Authorization: Bearer $KEY"
```

## Measured through Keystone 0.2.3

`shardiolabs-bench` 0.3.1, `temperature: 0`: 3 runs a context point with 128 output tokens, 3
rounds a concurrency level with 512 output tokens on the benchmark's varied prompts.

| | |
|---|---|
| Aggregate, 1 / 2 / 4 / 8 streams | **148 / 257 / 347 / 495** tokens/s |
| Per-stream decode, 1 / 2 / 4 / 8 streams | 151 / 131 / 88.5 / 62.8 tokens/s |
| TTFT p50, 1 / 2 / 4 / 8 streams | 0.063 / 0.084 / 0.114 / 0.130 s |
| Decode, 0.5k / 2k / 8k / 14k prompt | 146 / 139 / 131 / 122 tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 14k | 3,860 / 5,137 / 5,594 / 5,450 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 14k | 0.13 / 0.40 / 1.44 / 2.58 s |
| Ready time, checkpoint in the page cache (read from `keystone`, not in the raw results) | 4.9 s |
| Peak GPU memory (`llama-server`) | **13.32 GiB** (14 GiB GPU and 4 GiB RAM reserved) |

Full output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) ·
[bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate](bench/charts/concurrency-aggregate_tps.png)

## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/).

| Manifest | Thinking | Tool call | JSON schema | Cached prompt tokens, turn 2 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | always on, pass | pass | pass | 99.3% | 0.44 → 0.09 s | pass at 11,454 tokens (TTFT 2.1 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format auto`. Thinking arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking cannot be turned off.** The run in the table uses the verifier's `always_on` mode, which sends no switch. In a separate direct-launch run on llama.cpp, `chat_template_kwargs: {"enable_thinking": false}` did not empty `reasoning_content` ([raw](../../comparisons/flint-1.1-engines-small-cards/bench/contract/thinking-off/llamacpp-direct-enable_thinking.json)); `reasoning_effort: "none"` was not tried on llama.cpp. Leave room for thinking in `max_tokens`.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turn 2 of a conversation with a 2k-token shared prefix.

## Sampling

The manifest sets no sampler flags, so llama.cpp defaults apply unless the request overrides
them. Flint 1.1's model card recommends `temperature: 1.0`, `top_p: 0.95`, `top_k: 20`. The
measurements on this page use `temperature: 0`.

## Accuracy

Through Keystone 0.2.3 at 8 concurrent streams with the repo's
[chat comparison scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py)
and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/),
`temperature: 0`:

- **GSM8K:** **234/250 (93.6%)**, 6 truncated at the 4,096-token cap, 0 errors ([bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json)).
- **Tool calls:** **29/30** at a 2,048-token cap ([bench/accuracy-tools.json](bench/accuracy-tools.json)).

`UD-IQ1_M` is the smallest checkpoint in the comparison; `UD-IQ3_XXS` scored 237/250 on
llama.cpp and 242/250 on Atomic Engine.
