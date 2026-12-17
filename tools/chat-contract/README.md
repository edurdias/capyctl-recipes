# chat-contract

`verify_chat_contract.py` runs the serving-contract checks every chat recipe records, against a
live Keystone inference endpoint. It uses only the Python standard library.

| Check | Passes when |
|---|---|
| `thinking_on` | the answer is in `content`, `reasoning_content` is non-empty, no thinking tags leak into `content` |
| `thinking_off` | with thinking disabled, `reasoning_content` is empty and no tags leak (`answer_correct` is recorded separately) |
| `tool_call` | `finish_reason: tool_calls` with the expected function name and valid JSON arguments |
| `json_schema` | a strict JSON-schema `response_format` returns an object matching the schema |
| `prefix_cache` | turns 2 and 3 of a three-turn conversation report at least 90% cached prompt tokens |
| `long_context_retrieval` | a code planted 63% into a prompt of `--retrieval-tokens` tokens is returned exactly |

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
python3 tools/chat-contract/verify_chat_contract.py \
  --api-key "$KEY" --model <deployment-name> \
  --thinking-off-mode enable_thinking \
  --retrieval-tokens 28000 \
  --out contract.json
```

`--thinking-off-mode` selects how thinking is disabled: `enable_thinking` or `thinking` (sent in
`chat_template_kwargs`), `reasoning_effort_low`, `reasoning_effort_none`, `always_on` (the model cannot disable thinking;
the default request is repeated and reasoning is allowed), or `skip`. Size
`--retrieval-tokens` below the per-request context. The filler text is calibrated at about
45 tokens per line on Qwen tokenizers; the result records the real `prompt_tokens`.
