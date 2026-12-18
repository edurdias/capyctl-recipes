# chat-contract

`verify_chat_contract.py` runs the serving-contract checks every chat recipe records, against a
live Keystone inference endpoint. It uses only the Python standard library.

## Core contract checks (`results["checks"]`)

| Check | Passes when |
|---|---|
| `thinking_on` | the answer is in `content`, `reasoning_content` is non-empty, no thinking tags leak into `content` |
| `thinking_off` | with thinking disabled, `reasoning_content` is empty and no tags leak (`answer_correct` is recorded separately) |
| `tool_call` | `finish_reason: tool_calls` with the expected function name and valid JSON arguments |
| `json_schema` | a strict JSON-schema `response_format` returns an object matching the schema |
| `prefix_cache` | turns 2 and 3 of a three-turn conversation report at least 90% cached prompt tokens (or `>= 3.0×` TTFT speedup when usage details are absent, flagged `timing_inference_only: true`) **and** turn 2 retrieves the verification code |
| `long_context_retrieval` | a code planted 63% into a prompt of `--retrieval-tokens` tokens is returned exactly |

Every check is individually error-guarded: an HTTP 400 or transport error on one check never
aborts the run before `--out` is written. Restricted engines record the exact `http_status`,
response `error_body`, and `unsupported: true` so the output forms a clean capability matrix
alongside `summary.contract_pass`.

## Speculative & robustness probes (`results["probes"]`)

Run by default alongside the core checks (skip with `--skip-probes`):

| Probe | Checks |
|---|---|
| `stop_clipping` | A stop sequence inside a generated block clips cleanly in both non-streaming and streaming responses without leaking trailing tokens, and respects a tight `max_tokens: 2` cap |
| `prestream_error_survival` | Invalid streaming requests (`temperature: -5.0`, plus any repeatable `--negative-control JSON`) fail with HTTP 4xx before streaming starts, and an immediate follow-up valid request succeeds uncorrupted |

## Usage

```bash
python3 tools/chat-contract/verify_chat_contract.py \
  --api-key-file ~/.local/state/keystone/identity/credentials \
  --model <deployment-name> \
  --thinking-off-mode enable_thinking \
  --prefix-cache-tokens 8192 \
  --retrieval-tokens 28000 \
  --out contract.json
```

- `--api-key`, `--api-key-file`, or `$KEYSTONE_API_KEY` supplies the bearer token.
- `--thinking-off-mode` selects how thinking is disabled: `enable_thinking` or `thinking` (sent in
  `chat_template_kwargs`), `reasoning_effort_low`, `reasoning_effort_none`, `reasoning_effort_no_think`,
  `always_on` (the model cannot disable thinking; the default request is repeated and reasoning is allowed),
  or `skip`.
- `--prefix-cache-tokens` defaults to `8192` so TTFT fallback inference is not masked by fixed
  HTTP/decode overhead. For vLLM recipes, enable `--enable-prompt-tokens-details` so
  `usage.prompt_tokens_details.cached_tokens` is reported directly.
- Size `--retrieval-tokens` below the per-request context. The filler text is calibrated at about
  45 tokens per line on Qwen tokenizers; the result records the real `prompt_tokens`.

## Unit tests

```bash
python3 -m unittest discover -s tools/chat-contract -v
```
