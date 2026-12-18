# Mistral 5 Nano (95B-A7B) Q8Trunk-MXFP4 + MTP-1 on llama.cpp PR #35025 (1× NVIDIA GB10)

Single-node Keystone `0.5.0` deployment of **Mistral 5 Nano** (`mistralai/NemoChonk-Nano-95B-A7B-Preview`, `95.2B` total / `7.2B` active parameters: `40` layers with `28` sparse MoE blocks of `512` MXFP4 routed experts / `8` active + `1` shared expert, Gated Delta Product linear attention + sparse top-k `2048` global attention, `1M` native context, bundled `3.3 GiB` MTP head, optional `3.2 GiB` Pixtral-30L vision encoder) on one `128 GB` NVIDIA DGX Spark GB10 unified-memory host.

Rather than re-quantizing routed experts or running BF16 dense layers, [`convert/convert_nano_q8trunk_mxfp4.sh`](convert/convert_nano_q8trunk_mxfp4.sh) converts the official Hugging Face checkpoint locally into **`Q8Trunk-MXFP4`** (`50 GiB` main GGUF + `3.3 GiB` MTP GGUF): all `90.19B` routed experts stay byte-exact `MXFP4`, while the `~3.4B` BF16 text trunk (attention, GDP, router, embeddings, `lm_head`) is quantized to `Q8_0`. This saves `5 GiB` VRAM, improves trunk decode throughput, and measures **zero WikiText-2 perplexity loss** (`6.0809 ± 0.0824` vs `6.0872 ± 0.0826` for the official BF16-trunk MXFP4 conversion), achieving **GSM8K-250 `245/250` (`98.0%`)**, **Tools-30 `30/30` (`100.0%`)**, and **`6/6` serving contract PASS**.

For the full head-to-head against `chonkengine` (`6` variants), `Q8Trunk-IQ3S-imatrix`, and the 48 / 16 / 8 GiB discrete GPU ladder, see [comparisons/nemochonk-nano-engines-gb10](../../comparisons/nemochonk-nano-engines-gb10/).

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.5.0` (`custom` engine profile running `llama-server` directly; zero wrapper scripts) |
| Engine | `llama.cpp` PR `#35025` (commit `c6d7b7c1bd1352b054218084e1d097fd0950590a`, stacked on merged upstream `#35028` `80ca635e1`, CUDA `13.0`, `sm_121a`) |
| Upstream checkpoint | `mistralai/NemoChonk-Nano-95B-A7B-Preview` @ `9cd610c3f4de49ebdaed5ca745acee74757713d6` (`58.98 GiB`, Mistral 5 Ecosystem Open-Weight License) |
| Local GGUF build | [`convert/convert_nano_q8trunk_mxfp4.sh`](convert/convert_nano_q8trunk_mxfp4.sh) → `NemoChonk-Nano-Q8Trunk-MXFP4.gguf` (`50 GiB`) + `mtp-NemoChonk-Nano-Q8Trunk-MXFP4.gguf` (`3.3 GiB`) + optional `mmproj-NemoChonk-Nano-95B-A7B-Preview-bf16.gguf` (`3.2 GiB`) |
| Hardware | 1× NVIDIA DGX Spark GB10 (`121.7 GiB` usable unified memory, driver `580.x`, CUDA `13.0`) |
| Context & concurrency | `32,768` tokens/slot × `8` slots (`262,144` total KV, `--no-kv-unified`, `Q8_0` KV cache, `--flash-attn on`) |
| Speculative decoding | Standalone MTP-1 (`-md ... -ngld 999 --spec-draft-n-max 1`, `67.1%` C1 / `60.8%` C8 draft acceptance) |
| Tool, reasoning & metrics | `--jinja --reasoning-format auto --metrics` (`LLAMA_API_KEY` env var; Keystone `idle` gauges wired) |
| Measured | `2026-12-17` |

Recommended client-side sampling defaults (intentionally omitted from `manifest.yaml` so callers can override per request): `temperature: 1.0`, `min_p: 0.005` (per Mistral model card; avoid `top_p: 0.95` on long reasoning traces), and `temperature: 0` for deterministic verification.

> [!NOTE]
> **License & local conversion:** `mistralai/NemoChonk-Nano-95B-A7B-Preview` uses the **Mistral 5 Ecosystem Open-Weight License** (modified MIT requiring a commercial agreement for MaaS providers or >$1B annual revenue). Section 3(a) permits internal testing and local derivative conversion without redistributing modified weights. This recipe therefore keeps `convert/convert_nano_q8trunk_mxfp4.sh` local, copies `LICENSE.md` into the model directory, and uses `model.source.type: local` in [`deployment.yaml`](deployment.yaml). Avoid symlinks inside the local model directory (Keystone `0.5.0` rejects symlinks with `unsafe_file`; use regular files or hard links).

## Prerequisites & Quickstart

1. Build `llama-server` and `llama-quantize` from `llama.cpp` PR `#35025` (`c6d7b7c1bd1352b054218084e1d097fd0950590a`) with CUDA enabled (`-DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=121a-real`):

```bash
git clone https://github.com/ggml-org/llama.cpp.git ~/llama.cpp-nemochonk
cd ~/llama.cpp-nemochonk
git fetch origin pull/35025/head:pr35025
git checkout c6d7b7c1bd1352b054218084e1d097fd0950590a
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=121a-real -DLLAMA_BUILD_TESTS=OFF
cmake --build build -j --target llama-server llama-quantize llama-perplexity
```

2. Download the pinned official checkpoint and convert locally into `/var/lib/keystone/models/nemochonk-nano-q8trunk-mxfp4`:

```bash
huggingface-cli download mistralai/NemoChonk-Nano-95B-A7B-Preview \
  --revision 9cd610c3f4de49ebdaed5ca745acee74757713d6 \
  --local-dir ~/models/NemoChonk-Nano-95B-A7B-Preview

bash custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-gb10/convert/convert_nano_q8trunk_mxfp4.sh \
  ~/models/NemoChonk-Nano-95B-A7B-Preview \
  /var/lib/keystone/models/nemochonk-nano-q8trunk-mxfp4 \
  ~/llama.cpp-nemochonk
```

3. Register `llama-server` with [`manifest.yaml`](manifest.yaml) and deploy [`deployment.yaml`](deployment.yaml) on Keystone `0.5.0`:

```bash
keystone engine add --custom ~/llama.cpp-nemochonk/build/bin/llama-server \
  --name llamacpp-nemochonk-mtp1 \
  --manifest custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-gb10/manifest.yaml --yes

keystone deploy model \
  --file custom/nemochonk-nano-95b-a7b-llamacpp-mxfp4-gb10/deployment.yaml --activate --wait
```

4. Query through the Keystone inference listener (API key passed via stdin so it stays out of process `argv`):

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -sS http://127.0.0.1:8443/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H @- <<EOF -d '{
    "model": "nemochonk-nano-q8trunk-mxfp4-mtp1-gb10",
    "messages": [{"role": "user", "content": "What is 17 * 23? Reply with the number only."}],
    "reasoning_effort": "low",
    "temperature": 0
  }'
Authorization: Bearer $KEY
EOF
```

> [!TIP]
> **Optional vision (`mmproj`, `+2.2 GiB` GPU):** Adding `-mm {model_dir}/mmproj-NemoChonk-Nano-95B-A7B-Preview-bf16.gguf` to `manifest.yaml` brings Pixtral-30L vision online at **`56.4 GiB`** GPU memory (`1×64k` tested directly at **`43.1 tok/s`** C1 and **`6/6` contract PASS** including a `59,605`-token needle retrieval in `65.2 s` TTFT with `99.33%` prefix cache hit and `10.78×` TTFT speedup).

## Memory & Startup

- **Keystone admission bounds:** `resources: {gpu: 62GiB, ram: 4GiB}` (leaves `~56 GiB` free on a `121.7 GiB` GB10 for co-resident services or larger KV pools).
- **`nvidia-smi` GPU process memory:** **`54.21 GiB`** (`55,512 MiB`) steady-state across the full `shardiolabs-bench` sweep, `6/6` contract, Tools-30, and GSM8K-250.
- **Keystone startup peak:** **`62.0 GiB`** (`63.4 s` warm start-to-ready via `keystone start --wait`).

## Performance

[Full HTML report](bench/report.html) · [Summary tables](bench/summary.md) · [CSV data](bench/data.csv) · [Full archive](bench/report.zip)

### Context Sweep (`shardiolabs-bench 0.3.1`, `C1`, 3 runs/point, `128` output tokens, `reasoning_effort: low`, `temperature: 0`)

From [bench/results.json](bench/results.json), [bench/summary.md](bench/summary.md), and [bench/data.csv](bench/data.csv):

| Prompt context | Median decode (tok/s) | Prefill (tok/s) | TTFT (s) | TPOT (ms) | Total (s) |
|---:|---:|---:|---:|---:|---:|
| 0.5k | 46.3 | 728 | 0.712 | 21.6 | 3.43 |
| 1k | 46.8 | 891 | 1.11 | 21.4 | 3.86 |
| 2k | 44.1 | 974 | 2.07 | 22.7 | 4.94 |
| 4k | 44.8 | 1,013 | 3.97 | 22.3 | 6.79 |
| 8k | 42.2 | 1,032 | 7.85 | 23.7 | 10.9 |
| 16k | 43.0 | 1,026 | 15.5 | 23.2 | 18.5 |
| 30k | 40.7 | 999 | 30.2 | 24.6 | 33.2 |

Prefill scales linearly at `~1,000 tok/s` across `4k–30k` thanks to hybrid Gated Delta Product + sparse top-k `2048` attention, and decode holds **`40.7 tok/s`** at `30k` context (`-12.1%` vs `0.5k`).

![Context decode speed](bench/charts/context-decode_tps.png)

### Concurrency Sweep (`shardiolabs-bench 0.3.1`, 3 rounds/level, `512` output tokens, `reasoning_effort: low`, `temperature: 0`)

From [bench/results.json](bench/results.json), [bench/summary.md](bench/summary.md), and [bench/data.csv](bench/data.csv):

| Streams | Per-stream decode (tok/s) | Aggregate (tok/s) | TTFT p50 / p95 (s) | TPOT (ms) | MTP-1 acceptance (%) |
|---:|---:|---:|---:|---:|---:|
| 1 | 45.4 | 44.3 | 0.294 / 0.300 | 22.0 | 67.1% |
| 2 | 34.2 | 64.4 | 0.467 / 0.491 | 29.2 | 63.0% |
| 3 | 27.9 | 78.6 | 0.686 / 0.718 | 35.8 | 62.2% |
| 4 | 23.1 | 87.1 | 0.868 / 0.872 | 43.2 | 61.2% |
| 5 | 21.6 | 103 | 1.14 / 1.24 | 46.2 | 61.5% |
| 6 | 19.0 | 107 | 1.11 / 1.23 | 52.7 | 58.7% |
| 7 | 17.6 | 114 | 1.07 / 1.44 | 56.7 | 64.0% |
| **8** | **16.3** | **122** (`121.8` med, `122.2` peak) | **0.498 / 0.748** | **61.3** | **60.8%** |

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Serving Contract & Quality Gates

### Thinking Contract
- **Can thinking be disabled completely?** **No (`reasoning_effort: "low"` minimum).** Mistral 5 Nano is a hybrid reasoning model with named effort tiers (`low`, `high`, `max`). With `--reasoning-format auto`, `reasoning_content` and `content` separate cleanly with zero tag leakage; `reasoning_effort: "low"` trims reasoning to brief traces (`65` chars on `19 * 21`, `0.680 s`).

### Gate Results

| Check | Result | Source |
|---|---|---|
| Thinking ON (`--reasoning-format auto`) | **PASS** (`391`, `reasoning_len=78`, zero tag leak, `0.862 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Thinking LOW (`reasoning_effort: "low"`) | **PASS** (`399`, `reasoning_len=65`, zero tag leak, `0.680 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Tool calling (`--jinja`) | **PASS** (`finish_reason: "tool_calls"`, `get_weather({"city":"Lisbon","unit":"celsius"})`, `1.663 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| JSON Schema `response_format` | **PASS** (valid schema-conforming JSON, `2.430 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Prefix cache (2.3k multi-turn) | **PASS** (**`99.33%`** cached, `2,363 / 2,379`, **`10.87×`** TTFT speedup: `2.460 s → 0.226 s`, Turn 3 `0.223 s`) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| Long-context needle retrieval (`27,835` tok) | **PASS** (`ORBIT-9481-COBALT`, `28.042 s` TTFT, `29.278 s` total) | [bench/contract/deployment.json](bench/contract/deployment.json) |
| **WikiText-2 PPL** (`32×512` chunks) | **`6.0809 ± 0.0824`** (zero loss vs official BF16-trunk MXFP4 `6.0872 ± 0.0826`) | `llama-perplexity` |
| **Tools-30** (`max_tokens: 4096`, `temperature: 0`) | **30 / 30 (100.0%)** (`valid_json: 30, right_function: 30, required_present: 30`) | [bench/accuracy-tools.json](bench/accuracy-tools.json) |
| **GSM8K-250** (`max_tokens: 8192`, `temperature: 0`) | **245 / 250 (98.0%)** (`truncated: 0, errors: 0`) | [bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json) |
