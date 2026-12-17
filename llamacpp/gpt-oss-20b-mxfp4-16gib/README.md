# GPT-OSS-20B MXFP4 on llama.cpp, 16 GiB (8×16k C8)

Measured through published Keystone 0.2.3 on a 16 GB RTX 4090 Laptop GPU. Serves all 24 layers and `8×16,384`-token `q8_0` KV slots entirely on the GPU (**12.95 GiB** peak VRAM, leaving **2.56 GiB** free on the 16 GB card), reaching **151 tok/s** at 0.5k context and **324 tok/s** aggregate at 8 concurrent streams while clearing full GSM8K, tool-call, and HumanEval quality gates with zero truncations.

For **12 GiB** and **8 GiB** cards using the same pinned checkpoint with selective `--n-cpu-moe` offload, see [12 GiB 1×32k](../gpt-oss-20b-mxfp4-12gib/), [12 GiB 8×16k](../gpt-oss-20b-mxfp4-12gib-8x16k/), [8 GiB 1×32k](../gpt-oss-20b-mxfp4-8gib/), [8 GiB 8×16k](../gpt-oss-20b-mxfp4-8gib-8x16k/), and the side-by-side [small-card comparison](../../comparisons/gpt-oss-20b-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB (Keystone card limit 14.7 GiB), 61 GiB RAM, x86_64 |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`ggml-org/gpt-oss-20b-GGUF`](https://huggingface.co/ggml-org/gpt-oss-20b-GGUF) at `41e8a94d15d62070b36cf4553a0250717ecf46b8`, `gpt-oss-20b-MXFP4.gguf` (11.28 GiB: native MXFP4 experts + Q8_0 attention/head/embedding) |
| Keystone | `0.2.3` (official `keystone-0.2.3-linux-x86_64.tar.gz`), `keystone start standalone` |
| Measured | 2026-12-08 |

## Run it

The manifest pins the GGUF at the commit above, so no manual download is needed: the host
downloads and verifies it into its model store (`~/models/sources`) on the first start.
`keystone start deployment --wait` waits at most 900 s for that download; if it takes longer, the
command exits with `model_source_pending` while the download continues, and running it again
resumes the wait.

```bash
keystone engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment gpt-oss-20b-16gib --wait
```

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/chat/completions -H @- \
  -H 'content-type: application/json' \
  -d '{"model":"gpt-oss-20b-16gib","messages":[{"role":"user","content":"What is 17*23? Answer with the number only."}],"max_tokens":256,"temperature":0,"reasoning_effort":"low"}' <<< "Authorization: Bearer $KEY"
```

Returned `content: "391"` (`finish_reason: stop`, 20 completion tokens). A tool call (`get_weather`, `{"city":"Lisbon"}`) returned `finish_reason: tool_calls` through the Keystone endpoint.

## Measured through Keystone 0.2.3

All benchmarks use `temperature: 0` and `reasoning_effort: low`.

| | |
|---|---|
| Ready time, cold | 5.30 s (checkpoint digest cached; 19.0 s including first-time digest hash) |
| Ready time, warm | 4.26 s |
| Decode, 0.5k / 2k / 8k / 15k prompt | **151 / 148 / 139 / 130** tokens/s |
| Prompt processing, 0.5k / 2k / 8k / 15k | 4,239 / 5,349 / 6,162 / 5,986 tokens/s |
| Time to first token, 0.5k / 2k / 8k / 15k | 0.119 / 0.386 / 1.30 / 2.53 s |
| Concurrency aggregate (1 / 2 / 4 / **8** streams, 512 tok) | **146 / 201 / 253 / 324** tokens/s |
| Per-stream decode (1 / 2 / 4 / **8** streams) | 150 / 103 / 65.3 / **41.0** tokens/s |
| TTFT p50 (1 / 2 / 4 / 8 streams) | 0.079 / 0.134 / 0.206 / 0.164 s |
| Peak GPU memory (`llama-server`) | **12.95 GiB** (`13,258 MiB`, 2,623 MiB free on the 16 GB card), against the 14.5 GiB GPU and 8 GiB RAM reserved |

Full `shardiolabs-bench 0.3.1` output (3 runs/context point, 128 output tokens; 3 rounds/concurrency point, 512 output tokens): [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json).

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)

> [!NOTE]
> `8×32k` Q8 KV also loads on a 16 GB card (`15,162 MiB` = `14.81 GiB` `llama-server` VRAM, 719 MiB free), but exceeds Keystone's derived `14.7 GiB` card limit on a 16 GB GPU (`capacity_blocked` at a `15 GiB` reservation). `8×16k` fits cleanly inside `14.5 GiB` with 2.56 GiB free headroom.

## Serving contract

Checked 2026-12-09 through Keystone 0.2.3 with [verify_chat_contract.py](../../tools/chat-contract/) on the RTX 4090 Laptop GPU.

| Manifest | Thinking on | Thinking off | Tool call | JSON schema | Cached prompt tokens, turn 2 / 3 | TTFT, cold → cached | Retrieval | Raw |
|---|---|---|---|---|---|---|---|---|
| [deployment.yaml](deployment.yaml) | pass | pass | pass | pass | 99.0% / 98.9% | 0.40 → 0.09 s | pass at 11,811 tokens (TTFT 1.9 s) | [JSON](bench/contract/deployment.json) |

- **Tool calling:** `--jinja`. A `get_weather` call returned `finish_reason: tool_calls` with valid JSON arguments.
- **Reasoning separation:** `--reasoning-format deepseek`. Reasoning arrives in `reasoning_content`; `content` holds only the answer.
- **Thinking cannot be turned off.** Use `reasoning_effort`: `low` (about 20 characters of reasoning on the test prompt), `medium` (the default, about 130) or `high` (about 190). `minimal` behaves as `low`; `none` and `enable_thinking: false` do not disable it. The "Thinking off" column is the `reasoning_effort: low` run.
- **Structured output:** a strict `json_schema` `response_format` returned a matching object.
- **Prefix caching:** on (llama.cpp default). The table shows the share of prompt tokens served from cache on turns 2 and 3 of a three-turn conversation with a 2.4k-token shared prefix.

## Accuracy

Run through published Keystone 0.2.3 at **8 concurrent streams** (`temperature: 0`, `reasoning_effort: low`, `max_tokens: 8192`) using the repo's pinned GSM8K-250, Tools-30, and HumanEval-164 suites:

- **GSM8K:** **239/250 (95.6%)**, **0 truncated**, **0 errors** ([bench/gsm8k.json](bench/gsm8k.json)). The repetition/cap hit previously observed on llama.cpp `b12242` did not recur on `8b8662c`.
- **Tool-call format checks:** **30/30 (100%)**, **0 truncated**, **0 errors** ([bench/tools.json](bench/tools.json)).
- **HumanEval pass@1:** **153/164 (93.3%)**, **0 truncated**, **0 errors** ([bench/humaneval.json](bench/humaneval.json)).
- Summary: [bench/accuracy-summary.json](bench/accuracy-summary.json).
