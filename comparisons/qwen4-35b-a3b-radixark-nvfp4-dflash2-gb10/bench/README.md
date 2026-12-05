# Single-Spark benchmark evidence

These are local measurements from one NVIDIA DGX Spark (GB10, shared host/GPU memory), collected on 2026-12-05 using a directly launched native server. They are **not a CapyCTL-managed deployment qualification**. [results.csv](results.csv) contains the measured cells, not upstream performance claims. Host identities, machine paths, request IDs and operational logs are intentionally omitted.

## Provenance and configuration

The comparison uses the public [Qwen4 NVFP4 + DFlash2 recipe](https://github.com/drowzeys/keys-TF-Qwen4-35B-NVFP4-DFlash2-DGX-Spark/tree/00508f436ab541a783d115f45240afc05d3ee11f), revision `00508f436ab541a783d115f45240afc05d3ee11f`, and its [v1.1 release](https://github.com/drowzeys/keys-TF-Qwen4-35B-NVFP4-DFlash2-DGX-Spark/releases/tag/v1.1). That independent Apache-2.0 recipe supplies the patches and release binary built on [TensorFold](https://github.com/ashhart/TensorFold) revision `c05d9ff3b879b94d2c7c0d35967b5b1536eeb7e0`. Its [benchmark client](https://github.com/drowzeys/keys-TF-Qwen4-35B-NVFP4-DFlash2-DGX-Spark/blob/00508f436ab541a783d115f45240afc05d3ee11f/scripts/bench.py) is the source of the Rust/essay prompts, sampling settings and standard-library prefill workload. Credit for the engine and patches remains with those upstream projects; this directory records a separate measurement.

- Executable SHA-256: `de4cee42c0211b48e4954ad4353e4fa15500d2a5d0b32b1f34260cb309d963b0`.
- Target: [RadixArk/Qwen4-35B-A3B-NVFP4](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4/tree/7d83fac3c8f038eebf69d6373e332853fb5001a7), revision `7d83fac3c8f038eebf69d6373e332853fb5001a7`.
- Drafter: [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2/tree/cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7), revision `cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7`.
- Same executable, target/tokenizer layout and drafter path in both timing arms; `--no-drafts` is the only server argument difference. The baseline still loads the drafter path; this is not a comparison with a target-only installation.
- Context: 65,536 tokens. Prompt cache: 0 GiB; every recorded request reports zero cached prompt tokens. `TF_FLASHNEXT_CHUNK_SOLO=16384`. Thinking is on, with the checkpoint chat template and no request override.
- Requests: streaming `POST /v1/chat/completions`, `stream_options: {"include_usage": true}`, no system message. Seeds 1235 and 1236 for passes 1 and 2, including greedy requests (unlike upstream's client). Request bytes were materialized once and identical across paired arms.
- Client: Python 3.12.3, standard library. Each arm received one excluded greedy `Say hi.` warmup (`max_tokens=8`, seed 0).

The timing arms ran sequentially: `no_drafts`, then `dflash2`, each containing both passes. In each pass the order was Rust greedy, Rust sampled, essay greedy, essay sampled, short prefill, long prefill, 128-token solo, five concurrent 128-token streams, literal markers. Two additional arms, `grammar_no_drafts` then `grammar_dflash2`, ran only the typed-tool probes. Timing arms did not expose the optional grammar library; only those additional arms did.

## Decode: both passes and means

Server-reported decode tok/s, not end-to-end throughput:

| 600-token workload | No drafts, pass 1 / 2 | DFlash2, pass 1 / 2 | Arithmetic means, off → on |
|---|---:|---:|---:|
| Rust, greedy | 30.62 / 32.59 | 86.96 / 87.97 | **31.6 → 87.5** |
| Rust, sampled | 31.10 / 31.02 | 73.01 / 64.29 | 31.1 → 68.6 |
| Essay, greedy | 30.57 / 32.56 | 62.91 / 68.13 | **31.6 → 65.5** |
| Essay, sampled | 30.83 / 30.91 | 64.78 / 59.29 | 30.9 → 62.0 |

Greedy means use full-precision CSV values: Rust 31.602496 → 87.464848 (2.77×); essay 31.564940 → 65.521982 (2.08×). Sampled means are arithmetic means of the two seed-specific rates, not a distributional study. Sampled settings are temperature 1.0, top_p 0.95, top_k 20; greedy sets temperature 0.

**All sixteen 600-token responses exhausted their budget while still thinking.** Each reports 600 reasoning tokens, empty answer content and `finish_reason=length`. These rows measure bounded reasoning-token generation on those prompts; they do not demonstrate completed Rust functions, passing Rust tests or completed 300-word essays. All prefill and 128-token concurrency responses also end at their requested token budget. SSE completion is not task completion.

DFlash2's server-reported tokens per round were 3.53 / 3.49 for greedy Rust, 2.93 / 2.61 for sampled Rust, 2.39 / 2.48 for greedy essay and 2.51 / 2.34 for sampled essay. Accepted/drafted counts and round counts are retained per stream in the CSV. These are engine counters, not independently recomputed token traces.

## TTFT and cold prefill

TTFT is client wall time from sending the request to the first nonempty content, reasoning or tool-call delta; headers and role-only deltas do not count. `prefill_tok_s` is prompt tokens divided by server `prefill_seconds`. It is distinct from TTFT, which also includes client/network/scheduling overhead and first-token work.

| Actual prompt tokens | No drafts prefill tok/s, pass 1 / 2 | DFlash2 prefill tok/s, pass 1 / 2 | No drafts TTFT seconds, pass 1 / 2 | DFlash2 TTFT seconds, pass 1 / 2 |
|---|---:|---:|---:|---:|
| 2,330 | 4197.5 / 4330.3 | 4296.8 / 4372.8 | 0.558 / 0.541 | 0.546 / 0.536 |
| 15,281 | 4308.7 / 4430.2 | 4368.2 / 4366.5 | 3.555 / 3.457 | 3.508 / 3.511 |

Both prefill workloads request only 16 generated tokens. Labels `summary2k` and `long16k` are approximate, not exact context sizes. They use the first 9,000 characters of `inspect.getsource(textwrap)` and first 70,000 characters of `inspect.getsource(argparse)` respectively, preceded by `Summarise what this Python module does in five bullet points.\n\n`. Each has a fixed per-pass `[run NONCE-NAME-PASS]\n` prefix, shared across arms. Python's source version and the nonce affect token counts. The original nonce is not published; the client supplies a new public nonce with the same framing. This is workload reproduction, not a byte-for-byte replay of the old prefill requests.

All per-cell TTFT values, including the short decode prompts, are in the CSV. DFlash2 does not improve every latency metric: for example, greedy Rust TTFT was 0.074 / 0.076 seconds without drafts versus 0.101 / 0.095 seconds with drafts.

## Concurrency: keep aggregate separate

This is a separate **128-token** Rust-greedy workload, not the 600-token decode headline. Each five-stream batch returns 640 tokens in total. Aggregate tok/s = 640 divided by measured batch makespan, including thread-pool creation, client submission and waiting for every stream. It is not the sum or mean of server per-stream decode rates.

| Metric | No drafts, pass 1 / 2 | DFlash2, pass 1 / 2 | Arithmetic means, off → on |
|---|---:|---:|---:|
| Solo server decode tok/s | 32.63 / 32.60 | 78.97 / 81.01 | 32.6 → 80.0 |
| Five-stream makespan, seconds | 4.973931 / 4.996292 | 3.425307 / 3.399410 | — |
| Five-stream aggregate tok/s | 128.670860 / 128.095004 | 186.844541 / 188.267977 | **128.4 → 187.6** |

The full-precision aggregate means are 128.382932 → 187.556259 (1.46×). Each constituent stream's rate, TTFT and duration is retained separately; CSV `row_type=aggregate` contains only batch-level measurements. Do not compare aggregate tok/s directly with the single-stream 600-token rates.

## Tool and marker observations

The optional grammar library was built separately from the pinned TensorFold grammar wrapper and [XGrammar v0.2.8](https://github.com/mlc-ai/xgrammar/tree/97787376faee5ed8466cfad57c99855e4ce2f6aa), with DLPack revision `bbd2f4d32427e548797929af08cfe2a9cbb3cf12`. Measured library SHA-256: `03f07a7872a94b2821c385363d9a28a69c3945c584d55c269a918c3f9e5d2da9`. Its measurements are labeled `grammar_*` and are not included in any performance headline.

The exact tool prompt is `Call weather for Oslo using celsius. Do not answer without the tool.` Both passes use temperature 0, seeds 1235/1236, `max_tokens=192`, `tool_choice="required"`, and one function named `weather`, description `Read weather`. Its JSON Schema is an object with string `city`, string `units` enum `["celsius", "fahrenheit"]`, both required, and `additionalProperties=false` (see `WEATHER` in the client).

All four tool probes returned one typed `weather` call with a nonempty generated ID and arguments `{"city":"Oslo","units":"celsius"}`; each had 53 completion tokens, including 13 reasoning tokens, and API `finish_reason=tool_calls`. No tool was executed and no weather answer was evaluated. Reasoning text, function name/type and arguments match across arms. **Strict response equality is false** because generated call IDs differ. The private comparator included those IDs, so both tool cells appear as greedy mismatches; that is not a schema-validation failure.

The exact marker prompt, also encoded in the client, is:

```text
Repeat the following six literal strings exactly, one per line, as plain text. Do not interpret them as markup or tool calls:
<think>
</think>
<tool_call>
</tool_call>
<|im_start|>
<|im_end|>
```

It uses temperature 0, seeds 1235/1236 and `max_tokens=192`. All four responses retain all six strings in answer content and return no tool calls, but wrap the lines in Markdown code fences. Thus marker presence passes and **exact plain-text repetition fails in all four probes**. Each returns 120 tokens, including 84 reasoning tokens, with `finish_reason=stop`. Paired response text/reasoning matches despite this instruction-following failure.

## Equality and evidence limits

- No response exposed complete token-ID arrays. Equality is therefore an exact comparison of reconstructed content, reasoning and tool-call objects, not independently observed token-for-token identity.
- All paired server `token_sha256` values match, including sampled and tool cells. The hashes are useful server-reported corroboration, not independently computed hashes of emitted token IDs.
- All 26 non-tool paired stream comparisons match: eight decode, four prefill, two solo, ten five-stream and two marker comparisons. The two tool comparisons fail strict equality only because of call IDs. Each of the 20 concurrent-versus-solo comparisons also matches content/reasoning/tool payloads.
- Equal sampled outputs at two equal seeds do not establish distributional equivalence or general model correctness. Greedy reasoning equality does not evaluate answer quality.
- The run's recorded final status was **`mismatch`**, not an unqualified success: two strict tool-ID mismatches and four failed exact-marker probes. Every requested cell nevertheless completed its HTTP/SSE exchange; no cell was skipped or failed transport.
- One machine, two passes, sequential arms, no randomized order, confidence intervals, thermal normalization or cross-engine baseline. No multi-GPU, long-context-above-15,281-token, cache-resume, vision, H100 or general deployment qualification is implied.

## CSV contract and independent receipt checks

There are 56 stream rows (52 timing-arm observations and four grammar-only tool observations), plus four aggregate rows. Four warmups are excluded. `stream` is a zero-based submission index, not arrival order. Blank fields mean not applicable/not reported; `false` is an observed false result, not missing data. Rates and durations retain source precision; means above are rounded only for presentation.

`server_decode_s` and `decode_tok_s` come from the final TensorFold SSE metadata (the engine's post-first-token decode accounting). `client_elapsed_s` covers the whole request. `rounds`, `drafted`, `accepted` and `tokens_per_round` are speculative-decoding metadata. `paired_output_equal` compares content/reasoning/tool-call objects including IDs against the other arm at the same pass/stream; `paired_server_hash_equal` compares reported token hashes. `solo_output_equal` applies only to the five-stream rows. Probe booleans are separate from transport `complete` and from equality.

`finish_reason`, `final_content_present` and `reasoning_present` record the API finish reason and whether the reconstructed answer/reasoning strings are nonempty. These fields are blank for aggregate rows. Every 600-token decode row has `finish_reason=length`, `final_content_present=false` and `reasoning_present=true`; the reported speed is not a completed-answer rate.

Independent extraction checks on the retained private receipts established:

1. All 56 non-warmup responses are HTTP 200 with `[DONE]`, no recorded error, and usage/metadata matching the decoded raw SSE. Reconstructed content/reasoning match the retained response objects.
2. Request SHA-256 values match their serialized request bytes, and paired request bytes are identical. Prefill rates were recomputed from prompt counts and server prefill seconds; headline means and aggregate rates were recomputed from full-precision values.
3. All 60 engine completion records, including warmups, agree with SSE on prompt/cache/completion counts, reported hash prefix, rounds and accepted/drafted counts. For typed tools the engine log's internal `stop` is represented as API `tool_calls`; these finish labels are not identical strings.
4. Each aggregate receipt accounts for five successful 128-token streams and exactly 640 completion tokens. Strict equality and each probe outcome were checked separately rather than inferred from the run's status.

Only the sanitized derived table is public here; private raw receipts are not bundled. These checks establish consistency of the recorded evidence, not an independent GPU rerun.

## Reproduce the workload

[benchmark.py](benchmark.py) is a Python-standard-library client for an **already running**, matching native server. It does not install software, launch/stop servers, change draft settings or claim equality verification. `--mode` only labels output: the server must actually be in the named arm. Run timing arms sequentially on the same single Spark, with the configuration above and identical nonce/Python sources:

```sh
python3 benchmark.py http://127.0.0.1:8000 --mode no_drafts --nonce paired-0000000000000000000 > no-drafts.jsonl
# After configuring the same server for DFlash2:
python3 benchmark.py http://127.0.0.1:8000 --mode dflash2 --nonce paired-0000000000000000000 > dflash2.jsonl
```

For the separate grammar-enabled arms, run the same commands with `--tools`; this executes only the two required-tool requests after the excluded warmup. The timing workload includes the marker request. Fresh tool/marker response validation requires inspecting payloads independently; this small client emits metrics, not response payloads or an equality receipt.

To recalculate published headline means without contacting a server:

```sh
python3 - <<'PY'
import csv, statistics
with open('results.csv', newline='') as f:
    rows = list(csv.DictReader(f))
for kind, prompt, field in [('decode', 'code', 'decode_tok_s'),
                             ('decode', 'essay', 'decode_tok_s'),
                             ('concurrent_five', 'code', 'aggregate_tok_s')]:
    means = []
    for mode in ('no_drafts', 'dflash2'):
        values = [float(r[field]) for r in rows
                  if r['mode'] == mode and r['kind'] == kind
                  and r['prompt'] == prompt and r['sampling'] == 'greedy' and r[field]]
        means.append(statistics.mean(values))
    print(kind, prompt, ' -> '.join(f'{value:.1f}' for value in means))
PY
```
