# Fish Audio Realtime1-Mini-Thinker on llama.cpp 1.1.1-dev (1× NVIDIA GB10 & 32 GiB tier)

Single-node Keystone `0.3.2` recipes for **[`fishaudio/realtime1-mini-thinker`](https://huggingface.co/fishaudio/realtime1-mini-thinker)** (`36.2B` total / `3B` active hybrid Gated DeltaNet + GQA MoE + 32-layer causal streaming audio encoder, speech-in → text/tool-call-out, Fish Audio Community License 1.1) using official **`ggml-org/Realtime1-Mini-Thinker-GGUF`** conversions on **`llama.cpp 1.1.1-dev`** (commit `557d166`, including [PR #34738](https://github.com/ggml-org/llama.cpp/pull/34738)).

Four measured deployment variants are included:

- **[`deployment-mtp-q4-k1.yaml`](deployment-mtp-q4-k1.yaml) (Recommended — `Q4_K_M` + `mmproj-BF16` + `mtp-Q4_0 k=1`, `4×32k`):** Fastest interactive and C4 configuration on 1× GB10 — **`95.0 / 98.3 / 78.6 tok/s`** at `0.5k / 1k / 30k` (peak `98.6 tok/s`), **`186.8 tok/s`** C4 aggregate (`+30.8%` C1 and `+17.9%` C4 over plain), `77.4%` MTP acceptance, `32.2 GiB` startup, `6/6` serving contract PASS.
- **[`deployment.yaml`](deployment.yaml) (`Q4_K_M` + `mmproj-BF16` plain, `4×32k`, 1-command HF deploy):** Self-contained Hugging Face deployment requiring no local drafter directory (`71.0 → 60.1 tok/s` across `0.5k–30k`, `158.5 tok/s` C4 aggregate, `29.2 GiB` startup, `6/6` contract PASS).
- **[`deployment-q8-mtp-k1.yaml`](deployment-q8-mtp-k1.yaml) (`Q8_0` + `mmproj-BF16` + `mtp-Q8_0 k=1`, `4×32k`):** Near-lossless 8-bit GGUF (`74.8 → 61.7 tok/s` across `0.5k–30k`, `130.0 tok/s` C4 aggregate, `79.3%` MTP acceptance, `49.2 GiB` startup, `6/6` contract PASS).
- **[`deployment-32gib-1x32k.yaml`](deployment-32gib-1x32k.yaml) (`Q4_K_M` + `mmproj-Q8_0` + `mtp-Q4_0 k=1`, `1×32k`):** Compact single-stream profile (`25.2 GiB` startup — fits `32 GiB` GPUs as well as 1× GB10; **`94.5 tok/s`** median / **`98.7 tok/s`** peak at `0.5k`, `77.5 tok/s` at `30k`).

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.3.2` (built-in `engine: llamacpp`) |
| Engine | `llama.cpp 1.1.1-dev` (commit `557d166`, CUDA `13.0`, SM121a; includes [PR #34738](https://github.com/ggml-org/llama.cpp/pull/34738)) |
| Checkpoint | `ggml-org/Realtime1-Mini-Thinker-GGUF` @ `06902aba731361f593257b4497de1952aa096f28` (converted from `fishaudio/realtime1-mini-thinker` @ `ef956067ef3ec89fc59d9391719b5472854d8a59`) |
| Weight files | `Realtime1-Mini-Thinker-Q4_K_M.gguf` (`19.14 GiB` / `20,556,053,376` B), `Realtime1-Mini-Thinker-Q8_0.gguf` (`34.39 GiB` / `36,920,523,648` B), `mmproj-Realtime1-Mini-Thinker-BF16.gguf` (`1.21 GiB` / `1,296,964,768` B), `mmproj-Realtime1-Mini-Thinker-Q8_0.gguf` (`0.65 GiB` / `703,147,168` B) |
| MTP drafters | `mtp-Realtime1-Mini-Thinker-Q4_0.gguf` (`1.00 GiB` / `1,069,296,288` B, recommended at `k=1`) · `mtp-Realtime1-Mini-Thinker-Q8_0.gguf` (`1.87 GiB` / `2,008,033,952` B) |
| Hardware | One `128 GB` NVIDIA GB10 unified-memory host (`121.7 GiB` usable unified memory, driver `580.173.02`, CUDA `13.0`) |
| Measured | `2026-12-15` |

## Prerequisites & Quickstart

### 1. Build `llama-server` with CUDA

```bash
git clone --depth 20 https://github.com/ggml-org/llama.cpp.git llama.cpp-fish-rt
cd llama.cpp-fish-rt
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=121 \
  -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build build --target llama-server -j$(nproc)
```

### 2. Register with Keystone & Deploy

**Option A — 1-command plain `Q4_K_M` (`4×32k`, `29.2 GiB` startup):**

```bash
keystone engine add /path/to/llama.cpp-fish-rt/build/bin/llama-server
keystone deploy model --file llamacpp/fish-realtime1-mini-thinker-gb10/deployment.yaml --activate --wait
```

**Option B — Recommended `Q4_K_M` + `mtp-Q4_0` (`k=1`, `4×32k`, `32.2 GiB` startup, `95–98 tok/s` C1 / `186.8 tok/s` C4):**

```bash
hf download ggml-org/Realtime1-Mini-Thinker-GGUF mtp-Realtime1-Mini-Thinker-Q4_0.gguf \
  --revision 06902aba731361f593257b4497de1952aa096f28 --local-dir "$HOME/drafters"

keystone engine add /path/to/llama.cpp-fish-rt/build/bin/llama-server \
  --name llamacpp-mtp \
  --approve-option=--spec-draft-model --approve-path "$HOME/drafters"

# Update /home/me/drafters in deployment-mtp-q4-k1.yaml to "$HOME/drafters", then:
keystone deploy model --file llamacpp/fish-realtime1-mini-thinker-gb10/deployment-mtp-q4-k1.yaml --activate --wait
```

## Audio & Realtime Verification

Both OpenAI-compatible audio chat (`POST /v1/chat/completions` with `input_audio` WAV parts through Keystone) and streaming WebSocket audio (`ws://127.0.0.1:8100/v1/realtime` direct to `llama-server`, 16 kHz mono PCM16 in 1-second blocks) were verified live:

| Test | Endpoint | Audio Clip | TTFT | Total | Result | Source |
|---|---|---|---:|---:|---|---|
| Chat `input_audio` | Keystone `/v1/chat/completions` | `agent_16k.wav` (`7.99 s`) | `0.354 s` | `1.646 s` | Exact summary of customer-support greeting, clean `reasoning_content` separation | [audio-agent.json](bench/audio-agent.json) |
| Chat `input_audio` | Keystone `/v1/chat/completions` | `sample_speech.wav` (`8.58 s`) | `0.235 s` | `2.889 s` | Verbatim quote of LibriSpeech narration + correctly identified no caller question | [audio-sample.json](bench/audio-sample.json) |
| Realtime WebSocket | `llama-server /v1/realtime` | `agent_16k.wav` (1 s PCM16 chunks) | `0.502 s` *(after commit)* | `1.794 s` | Full GA lifecycle (`session.created` → `input_audio_buffer.committed` → `response.output_text.delta` → `response.done`) | [realtime-ws.json](bench/realtime-ws.json) |

## Benchmark Results (1× NVIDIA GB10, Keystone `0.3.2`)

Full interactive report and PNG charts: [bench/report.html](bench/report.html) · [bench/summary.md](bench/summary.md) · [bench/data.csv](bench/data.csv).

### Context Sweep Medians (`0.5k–30k`, generation tok/s & TTFT)

| Config | Startup | 0.5k | 1k | 2k | 4k | 8k | 16k | 24k | 30k | 30k prefill |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`Q4_K_M` + `mtp-Q4_0` (`k=1`, `4×32k`)** | `32.2 GiB` | **95.0** (`0.268 s`) | **98.3** (`0.384 s`) | **93.1** (`0.662 s`) | **91.0** (`1.26 s`) | **87.0** (`2.44 s`) | **84.8** (`5.03 s`) | **81.6** (`7.78 s`) | **78.6** (`10.0 s`) | `3,018 tok/s` |
| `Q4_K_M` plain (`4×32k`) | `29.2 GiB` | 71.0 (`0.239 s`) | 70.4 (`0.344 s`) | 70.5 (`0.610 s`) | 69.1 (`1.18 s`) | 67.5 (`2.29 s`) | 64.4 (`4.71 s`) | 62.2 (`7.23 s`) | 60.1 (`9.24 s`) | `3,263 tok/s` |
| `Q8_0` + `mtp-Q8_0` (`k=1`, `4×32k`) | `49.2 GiB` | 74.8 (`0.345 s`) | 73.1 (`0.461 s`) | 72.7 (`0.756 s`) | 70.5 (`1.43 s`) | 68.9 (`2.80 s`) | 66.8 (`5.68 s`) | 61.8 (`8.86 s`) | 61.7 (`11.3 s`) | `2,674 tok/s` |
| `Q4_K_M` + `mmproj-Q8` + `mtp-Q4_0` (`k=1`, `1×32k`) | `25.2 GiB` | 94.5 (`0.263 s`) | — | — | 89.3 (`1.36 s`) | — | 83.3 (`5.49 s`) | — | 77.5 (`11.0 s`) | `2,740 tok/s` |

### Concurrency Scaling (`C1–C4`, aggregate tok/s / TTFT p50)

| Config | C1 agg (per-stream) | C2 agg | C3 agg | C4 agg (per-stream) | C4 TTFT p50 | Draft acceptance |
|---|---:|---:|---:|---:|---:|---:|
| **`Q4_K_M` + `mtp-Q4_0` (`k=1`)** | **91.7** (94.2) | **136.5** | **163.9** | **186.8** (48.7) | `0.444 s` | `77.4%` (`1.774` tok/step) |
| `Q4_K_M` plain | 70.1 (71.3) | 65.0 | 85.6 | 158.5 (40.9) | `0.408 s` | — |
| `Q8_0` + `mtp-Q8_0` (`k=1`) | 69.7 (71.4) | 66.5 | 112.1 | 130.0 (34.3) | `0.572 s` | `79.3%` (`1.793` tok/step) |

### Serving Contract (`verify_chat_contract.py`)

All three `4×32k` configurations passed **6/6** checks ([`deployment.json`](bench/contract/deployment.json), [`plain.json`](bench/contract/plain.json), [`q8.json`](bench/contract/q8.json)):

- `thinking_on`: PASS (`391`, `reasoning_content` separated, zero tag leaks)
- `thinking_off` (`enable_thinking: false`): PASS (`399`, `answer_correct: true`, `0.149–0.201 s`)
- `tool_call`: PASS (`get_weather({"city":"Lisbon","unit":"celsius"})`)
- `json_schema`: PASS (strict JSON object match)
- `prefix_cache`: PASS (**`98.86%`** hit rate, `4.71–5.42×` TTFT speedup)
- `long_context_retrieval`: PASS (`ORBIT-9481-COBALT` at `27,838` prompt tokens)

## Key Tuning Findings

1. **Single-step MTP (`k=1`) dominates `k=2` and upstream's `k=3`:** Because `Realtime1-Mini-Thinker` ships a 1-layer MTP head, multi-step rollout decays sharply across positions (`78.4%` pos-0 → `43.8%` pos-1 → `18.2%` pos-2). At `k=3` with `mtp-Q8_0`, C4 aggregate actually dropped below plain (`154.5` vs `158.5 tok/s`). Setting `--spec-draft-n-max 1` eliminates rollout waste and yields `+27–31%` C1 and `+13–18%` C4 speedup.
2. **`mtp-Q4_0` beats `mtp-Q8_0` at `k=1` on GB10:** Halving draft weight size (`1.00` vs `1.87 GiB`) cuts draft memory bandwidth on GB10's unified memory bus far more than the `-2.6%` acceptance delta (`77.4%` vs `80.0%`), raising `0.5k` median decode from `88.9` to **`95.0 tok/s`** and C4 aggregate from `178.3` to **`186.8 tok/s`** while saving `1.0 GiB`.

## License & Notes

`fishaudio/realtime1-mini-thinker` and its GGUF conversions are distributed under the **Fish Audio Community License Agreement v1.1** (research, non-commercial, and commercial use below USD 500k annual gross revenue; hosted services and larger commercial deployments require a separate license from Fish Audio). See [`comparisons/fish-realtime1-mini-thinker-gb10`](../../comparisons/fish-realtime1-mini-thinker-gb10/) for head-to-head comparisons against `vLLM-Omni` (FP8 & BF16) and [`custom/fish-realtime1-mini-duplex-gb10`](../../custom/fish-realtime1-mini-duplex-gb10/) for pairing this Thinker with `realtime1-mini-atd` and `s2-pro` in a full-duplex voice agent.
