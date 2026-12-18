# chat-accuracy

Standard, dependency-free GSM8K-250 and Tools-30 quality evaluation harness for Shardio Labs chat
recipes. Uses only the Python standard library and verifies SHA-256 digests of the canonical pinned
datasets in `assets/` on every run.

## Canonical sets (`assets/`)

- `gsm8k-test-250.jsonl` (SHA-256 `687da67051177239f32b9e9fe602a753edd241824a627d59008c879b7e0bed80`):
  250-item seeded sample of `openai/gsm8k` test split (`sources.json`).
- `tool-cases.json` (SHA-256 `f28cb41662cc3b68be694b61afcdd28ac4acf23cf3df988ad562311fdf1d8bfd`):
  30 single-turn function-calling test cases checking valid JSON arguments, function name, required
  parameters, and absence of leaked markup in `content`.

Every length-truncated response (`finish_reason == "length"`) is counted as wrong and tracked in
`summary.truncated`.

## Usage

```bash
python3 tools/chat-accuracy/eval_accuracy.py \
  --endpoint http://127.0.0.1:8443/v1 \
  --api-key-file ~/.local/state/keystone/identity/credentials \
  --model <deployment-name> \
  --concurrency 8 \
  --max-tokens 4096 \
  --out results/accuracy
```

For single-stream (batch-1) engines, pass `--concurrency 1`. For fast screening, pass `--limit 50`.
To disable thinking on compatible endpoints, pass
`--extra-body '{"chat_template_kwargs":{"enable_thinking":false}}'`.

## Unit tests

```bash
python3 -m unittest discover -s tools/chat-accuracy -v
```
