# Qwen3.6-35B-A3B `UD-IQ2_M` on llama.cpp: small-card negative finding (no recipe published)

Tested through published **Keystone 0.2.3** and **llama.cpp `8b8662c`** on a 16 GB RTX 4090 Laptop GPU to check whether Unsloth's dynamic 2-bit GGUF ([`unsloth/Qwen3.6-35B-A3B-GGUF`](https://huggingface.co/unsloth/Qwen3.6-35B-A3B-GGUF) at `a483e9e6cbd595906af30beda3187c2663a1118c`, `Qwen3.6-35B-A3B-UD-IQ2_M.gguf`, 10.72 GiB) could unlock 8–16 GiB recipes after earlier `MXFP4_MOE` and `MTP` GGUFs failed HumanEval screens in [qwen3.6-35b-a3b-builds-gb10](../qwen3.6-35b-a3b-builds-gb10/).

## Finding: fits 16 GiB full-GPU cleanly, but fails Tools and HumanEval gates

- **Footprint:** All 40 MoE blocks (`232.8 MiB/layer`, `1.63 GiB` non-MoE) and `8×16,384` `q8_0` KV loaded full-GPU at **12.83 GiB** (`13,134 MiB`, `2,749 MiB` free on a 16 GB card).
- **Full quality gate (`C8`, `temperature: 0`, default thinking, `max_tokens: 12288`):**
  - **Tools:** **28/30 (FAIL)** — `convert_units` and `run_sql` ran to the 12,288-token cap (`finish_reason: length`) without emitting a tool call; Qwen3.6's gate requires `30/30` ([bench/tools.json](bench/tools.json)).
  - **HumanEval:** **150/164 (91.5%, 6 truncated, FAIL)** — below the NVIDIA baseline's `159/164 (2 trunc)` 95% Wilson lower accuracy endpoint (`92.75%`) and above its truncation upper bound ([bench/humaneval.json](bench/humaneval.json)).
  - **GSM8K:** **237/250 (94.8%, 8 truncated)**, 0 HTTP errors ([bench/gsm8k.json](bench/gsm8k.json)).

No `llama.cpp` small-card recipe is published for `Qwen3.6-35B-A3B`. For 8–24 GiB cards in this model family, use its direct successor **Qwen4-35B-A3B** ([8 GiB C1](../../llamacpp/qwen4-35b-a3b-iq1s-8gib/) · [8 GiB C8](../../llamacpp/qwen4-35b-a3b-iq1s-8gib-8x16k/) · [12 GiB](../../llamacpp/qwen4-35b-a3b-iq1s-12gib/) · [16 GiB](../../llamacpp/qwen4-35b-a3b-iq2s-16gib/) · [24 GiB](../../llamacpp/qwen4-35b-a3b-iq4xs-24gib/)).
