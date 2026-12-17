# Fish Audio Realtime1-Mini Full-Duplex 3-Model Voice Stack (1× NVIDIA GB10)

End-to-end full-duplex speech-to-speech deployment combining all three models in the **[Fish Audio Realtime1-Mini collection](https://huggingface.co/collections/fishaudio/fish-audio-realtime1-mini)** simultaneously on **one `128 GB` NVIDIA GB10 unified-memory host** (`121.7 GiB` usable unified memory):

1. **Turn Detection (`fishaudio/realtime1-mini-atd` @ `74fd4dba04ac608d2e1594d04a9fd9281aa30bb9`, `4.86B` BF16):** 320 ms streaming turn-taking, barge-in, eager-drafting, and backchannel detection.
2. **Audio Reasoner (`fishaudio/realtime1-mini-thinker` @ `ef956067ef3ec89fc59d9391719b5472854d8a59` / `ggml-org/Realtime1-Mini-Thinker-GGUF` @ `06902aba731361f593257b4497de1952aa096f28`, `36.2B / 3B` active):** Direct audio-in reasoning and tool calling (zero intermediate ASR).
3. **Streaming Speech Synthesis (`fishaudio/s2-pro` @ `1de9996b6be38b745688de084d87a5633f714e4e`, `4.56B` Dual-AR + 44.1 kHz DAC):** Streaming voice-cloned speech synthesis.

Two complete, live-verified 1× GB10 architectures are documented and compared below.

## Head-to-Head Full-Duplex Stack Comparison (1× NVIDIA GB10, 2026-12-15)

| Architecture | Components | Unified Memory Used (Free) | Startup | Live Speech-to-Speech TTFA *(after speech end)* | Spoken Tool Call + Reply | Source |
|---|---|---:|---:|---:|---|---|
| **Architecture A (Recommended): Decoupled Keystone Hybrid Stack** | **Keystone `0.3.2` `llama.cpp`** Thinker (`Q4_K_M + mmproj-BF16 + mtp-Q4_0 k=1`) + `atd_server` (`PyTorch BF16`) + **`vLLM-Omni 0.35.0`** S2-Pro (`TRITON_ATTN`) + `fish_duplex` OpenAI Realtime gateway | **`75 GiB`** (`46 GiB` free) | `~105 s` | **`1.770 s`** (`+0.707 s` after ATD `turn_end`; `3.48 s` reply WAV verified verbatim round-trip) | **PASS** — `get_weather({"city":"Lisbon","unit":"celsius"})` at `+0.547 s` after `turn_end`, spoken reply TTFA `2.781 s` | [duplex-hybrid-stack-call.json](bench/duplex-hybrid-stack-call.json) · [duplex-hybrid-tool-call.json](bench/duplex-hybrid-tool-call.json) |
| **Architecture B: Unified Single-Command `vLLM-Omni 0.35.0`** | All 4 stages on GPU 0 inside one `vllm serve --omni` process: Online FP8 Thinker + MTP `k=1` + ATD + S2-Pro SlowAR + stateful 44.1 kHz DAC (`/v1/realtime?duplex=1`) | `101 GiB` (`19 GiB` free) | `383 s` | `5.274 s` *(cold first turn including DAC warmup; `3.707 s` TTFT, `4.18 s` @ 44.1 kHz)* | Supported via Realtime session tools | [duplex-unified-vllm-call.json](bench/duplex-unified-vllm-call.json) |

## Component-Level Benchmarks on 1× NVIDIA GB10

### 1. Automatic Turn Detection (`fishaudio/realtime1-mini-atd`, BF16)

Verified with `quickstart.py` (PyTorch SDPA, no optional `causal_conv1d`/`flash-linear-attention` extensions) on `2026-12-15` ([`bench/atd-gb10-bench.json`](bench/atd-gb10-bench.json)):

- **Golden fixture verification (`examples/reference_chunks_preroll4.jsonl`):** **PASS `26/26`** across all 11 columns (`max_prob_abs_diff = 0.01251`, `max_logit_abs_diff = 0.125`, `0` mismatches).
- **Per-320 ms chunk latency:**
  - `sample_speech.wav` (`8.58 s`, 26 chunks): **`69.0 ms` p50** / `70.4 ms` p90 (**`4.6×` real-time**).
  - `sample_multiturn.wav` (`34.5 s`, 107 chunks): **`74.43 ms` p50** / `77.59 ms` p95 (**`4.14×` real-time**), accurately tracking `user_turn_taken` → `user_turn_end_eager` → `user_turn_resumed` → `user_turn_end_eager` → `user_turn_end`.
- **Peak GPU memory:** **`9.29 GiB`** allocated (`9.41 GiB` reserved).

### 2. Streaming TTS (`fishaudio/s2-pro`, `vLLM-Omni 0.35.0`, `TRITON_ATTN`)

Measured on `POST /v1/audio/speech` (`response_format: "pcm"`, `stream: true`, `stream_format: "audio"`, 44.1 kHz mono s16le with voice-cloning reference `agent.wav`) while coexisting on the same GB10 with Keystone Thinker and ATD ([`bench/s2pro-vllm-tts-bench.json`](bench/s2pro-vllm-tts-bench.json)):

| Utterance | Chars | Audio Duration | Streaming TTFA | Total Synthesis | RTF *(lower is faster)* |
|---|---:|---:|---:|---:|---:|
| Caller math question | 100 | `6.41 s` | **`0.562 s`** | `13.49 s` | `2.11×` |
| Short spoken answer | 81 | `4.50 s` | **`0.555 s`** | `9.49 s` | `2.11×` |
| Order status update | 94 | `4.88 s` | **`0.554 s`** | `10.30 s` | `2.11×` |

> [!IMPORTANT]
> **Two critical GB10 / `vLLM-Omni 0.35.0` findings for S2-Pro:**
> 1. **`sglang-omni 0.2.0` rejects S2-Pro on SM121:** Launching `sgl-omni serve --config examples/configs/s2pro_tts.yaml` on GB10 raises `RuntimeError: FishAudio S2-Pro Fast-AR does not support SM121; supported architectures are SM89, SM90, SM100, and SM120`. Use `vLLM-Omni` with `attention_config: {backend: TRITON_ATTN}` on Stage 0 instead.
> 2. **Mandatory `"stream_format": "audio"` for `fish_duplex` ↔ `vLLM-Omni 0.35.0`:** When `stream: true` and `response_format: "pcm"` are sent without `stream_format`, `vLLM-Omni 0.35.0` returns `Content-Type: text/event-stream` SSE JSON (`event: speech.audio.delta`), which upstream `fish_duplex/tts.py` interprets as raw PCM bytes (audible static). Adding `"stream_format": "audio"` to `fish_duplex/tts.py`'s request payload switches `vLLM-Omni` to raw binary `audio/pcm` (`44100 Hz`, 1 ch, s16le) and produces crystal-clear speech verified verbatim by round-trip transcription.
> 3. **RTF on GB10:** At `RTF ≈ 2.11` (`~0.47×` real-time) with `TRITON_ATTN` + `enforce_eager: true` DAC on GB10's unified memory bandwidth, short 1-sentence replies stream cleanly with `~0.56 s` TTFA, while long multi-sentence paragraphs will outpace playout buffer pacing unless shortened or served on a higher-bandwidth GPU.

---

## Quickstart — Architecture A (Recommended Hybrid Keystone Stack, `75 GiB`)

### 1. Start Keystone-Managed Thinker (`llama.cpp Q4_K_M + MTP-Q4_0 k=1`, `:8443`)

Deploy [`llamacpp/fish-realtime1-mini-thinker-gb10/deployment-mtp-q4-k1.yaml`](../../llamacpp/fish-realtime1-mini-thinker-gb10/deployment-mtp-q4-k1.yaml) through Keystone `0.3.2` (`32.2 GiB` startup, `95 tok/s` C1).

### 2. Start ATD Sidecar (`:9300`, `~9.3 GiB`)

```bash
git clone --depth 5 https://github.com/fishaudio/fish-realtime.git
PYTHONPATH=fish-realtime/realtime python -m atd_server.server \
  --model /path/to/models/fishaudio/realtime1-mini-atd \
  --host 127.0.0.1 --port 9300 --max-sessions 4
```

### 3. Start S2-Pro TTS via `vLLM-Omni 0.35.0` (`:8091`, `~27 GiB`)

```bash
vllm serve /path/to/models/fishaudio/s2-pro \
  --omni \
  --served-model-name fishaudio/s2-pro \
  --deploy-config custom/fish-realtime1-mini-duplex-gb10/s2pro-gb10-coexist.yaml \
  --host 127.0.0.1 --port 8091 \
  --stage-init-timeout 600 --init-timeout 900
```

### 4. Start the OpenAI Realtime Full-Duplex Gateway (`ws://127.0.0.1:8795/v1/realtime`)

Ensure `fish-realtime/realtime/fish_duplex/tts.py` includes `"stream_format": "audio"` in `self.options` when targeting `vLLM-Omni 0.35.0`, export your Keystone inference key (`KEYSTONE_API_KEY`), and start:

```bash
export KEYSTONE_API_KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
PYTHONPATH=fish-realtime/realtime python -m fish_duplex.server \
  --host 127.0.0.1 --port 8795 \
  --atd-url ws://127.0.0.1:9300/v1/atd/session \
  --thinker-url http://127.0.0.1:8443/v1 \
  --thinker-model fish-realtime1-mini-thinker-q4km-mtp-gb10 \
  --thinker-key-env KEYSTONE_API_KEY \
  --server-parses \
  --tts server \
  --tts-url http://127.0.0.1:8091/v1 \
  --tts-model fishaudio/s2-pro \
  --voice fish-realtime/realtime/voices/agent.wav \
  --voice-text "$(cat fish-realtime/realtime/voices/agent.txt)"
```

---

## Quickstart — Architecture B (Unified Single-Command `vLLM-Omni`, `101 GiB`)

If you prefer a single process managing all 4 stages over `ws://127.0.0.1:8095/v1/realtime?duplex=1` (with `fish-realtime.js` browser UI support):

```bash
vllm serve /path/to/models/fishaudio/realtime1-mini-thinker \
  --omni \
  --served-model-name fishaudio/realtime1-mini-thinker \
  --deploy-config custom/fish-realtime1-mini-duplex-gb10/fish-realtime-duplex-s2pro-fp8-1xgb10.yaml \
  --host 127.0.0.1 --port 8095 \
  --stage-init-timeout 900 --init-timeout 1200
```

Clients connect to `ws://127.0.0.1:8095/v1/realtime?duplex=1&model=fishaudio/realtime1-mini-thinker`, send `session.update` with `overlap_policy: "turn_controller"` and `extra_body: {"auto_response": true}`, and stream 16 kHz PCM16 audio frames (`320 ms` cadence) via `input_audio_buffer.append` with `format: "pcm16", sample_rate_hz: 16000`.

## License

All three models (`fishaudio/realtime1-mini-thinker`, `fishaudio/realtime1-mini-atd`, `fishaudio/s2-pro`) and `fishaudio/fish-realtime` are licensed under the **Fish Audio Community License Agreement v1.1**.
