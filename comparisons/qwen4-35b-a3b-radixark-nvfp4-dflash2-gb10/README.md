# Qwen4-35B-A3B on one DGX Spark: RadixArk NVFP4 and DFlash2

One 128 GB NVIDIA DGX Spark (GB10) decoded **87.5 reasoning tokens/s with DFlash2** on a greedy Rust prompt, up from **31.6 without drafts**. On the greedy essay prompt it went from 31.6 to 65.5. All 16 timed responses reached the 600-token limit before producing final answer text. These numbers measure decode speed, not time to working code or a finished essay.

This is a **direct TensorFold launch recipe**. The measurements did not go through CapyCTL, and there is no managed deployment or smaller-GPU memory claim. The weights are RadixArk’s; the Qwen4 engine port and prebuilt binary are from [drowzeys’ DGX Spark recipe](https://github.com/drowzeys/keys-TF-Qwen4-35B-NVFP4-DFlash2-DGX-Spark/tree/00508f436ab541a783d115f45240afc05d3ee11f), based on [TensorFold](https://github.com/ashhart/TensorFold). The measurements below are our independent run on 2026-12-05.

## Run it

Use an idle aarch64 GB10 with a working CUDA 13-compatible NVIDIA driver. Allow room for both pinned snapshots (44.4 GiB together), the release archive, caches and any optional grammar build. The benchmark required at least 60 GiB of available unified memory before each launch; that is an admission threshold, not a measured minimum. Do not start this alongside another GPU workload.

Setup uses Bash, Python 3, curl, tar and sha256sum. It verifies existing files before reusing them. By default it writes under `.local/` beside this README; pass `--root DIR` to each script to use another private directory. Start from a clean shell without TensorFold tuning or grammar-library overrides when comparing with these results.

```bash
git clone https://github.com/edurdias/capyctl-recipes.git
cd capyctl-recipes/comparisons/qwen4-35b-a3b-radixark-nvfp4-dflash2-gb10
bash setup.sh
bash serve.sh
```

Setup leaves the target’s shards untouched and uses its `tokenizer-compat` tokenizer and chat template. The server runs in the foreground on `127.0.0.1:8000`. In a second terminal, wait for `GET /v1/models` to return the model, then send a request:

```bash
curl --fail --silent --show-error http://127.0.0.1:8000/v1/models
curl --fail --show-error --no-buffer http://127.0.0.1:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"Write a Rust function that parses a CSV line with quoted fields into a Vec<String>, with tests."}],"temperature":0,"seed":1235,"max_tokens":600,"stream":true,"stream_options":{"include_usage":true}}'
```

To compare, stop the foreground server with Ctrl-C, let it release the GPU, then run `bash serve.sh --no-drafts`. Both modes load the same binary, target and drafter; the baseline adds only `--no-drafts`. Both use a 65,536-token context, `--prompt-cache-gib 0` and `TF_FLASHNEXT_CHUNK_SOLO=16384`.

**Required tool calls:** the release binary does not bundle `libtfgrammar.so`. Run `bash setup-grammar.sh`, then start `bash serve.sh --grammar` (or `bash serve.sh --grammar --no-drafts`). The timing runs did not load this optional library.

## Measurements

| Workload | Drafts off | DFlash2 on | Speedup |
|---|---:|---:|---:|
| Rust prompt, greedy | 31.6 | 87.5 | 2.77× |
| Rust prompt, sampled | 31.1 | 68.6 | 2.21× |
| Essay prompt, greedy | 31.6 | 65.5 | 2.08× |
| Essay prompt, sampled | 30.9 | 62.0 | 2.01× |
| Five concurrent Rust requests, aggregate | 128.4 | 187.6 | 1.46× |

The first four rows are engine-reported **single-stream decode tokens/s**, two passes per setting with a 600-token cap. The last is **aggregate completion tokens divided by batch wall time**, five requests capped at 128 tokens each. Do not compare it with single-stream decode. [Method and per-pass results](bench/README.md).

All four grammar-enabled weather requests returned the required function and arguments. The server-generated call IDs differed across arms. All four literal-marker requests returned the six requested strings in order but wrapped them in Markdown fences; **none passed exact plain-text echo**. These probes do not establish general tool accuracy, code correctness, vision support, or long-context retrieval quality.

## Pinned inputs

| Input | Revision |
|---|---|
| [RadixArk/Qwen4-35B-A3B-NVFP4](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4/tree/7d83fac3c8f038eebf69d6373e332853fb5001a7) | `7d83fac3c8f038eebf69d6373e332853fb5001a7` |
| [RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2/tree/cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7) | `cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7` |
| [Patched v1.1 binary release](https://github.com/drowzeys/keys-TF-Qwen4-35B-NVFP4-DFlash2-DGX-Spark/releases/tag/v1.1) | Archive SHA-256 `1bb41f5459b6e4340d7f89dc3e1ccdc3c8a12b17f17b5b317573955bce291712`; executable `de4cee42c0211b48e4954ad4353e4fa15500d2a5d0b32b1f34260cb309d963b0` |

Weights and the engine are fetched from their publishers rather than redistributed here. The `v1.1` tag refers to the linked Spark port, not a stock TensorFold release.
