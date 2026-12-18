# Mistral 5 Nano (95B-A7B) Q8Trunk-IQ3S-imatrix + MTP-1 on llama.cpp PR #35025 (48 GiB GPU)

Full-GPU `48 GiB` discrete recipe for **Mistral 5 Nano** (`mistralai/NemoChonk-Nano-95B-A7B-Preview`, `95.2B` total / `7.2B` active) using an imatrix-calibrated **`Q8Trunk-IQ3S-imatrix`** GGUF (`42 GiB`: `Q8_0` text trunk + `IQ3_S` routed experts) paired with the standalone `3.3 GiB` MTP-1 head (`44.71 GiB` total GPU VRAM across **`8 × 16k`** `Q8_0` KV slots).

Measured on `1× NVIDIA DGX Spark GB10` (`44.71 GiB` GPU process memory, projected `48 GiB` discrete fit — e.g., RTX 6000 Ada / RTX PRO 6000 / L40S): stays **100% resident in VRAM** with zero host-RAM expert offload, reaches **`42.4 tok/s` C1 / `105.8 tok/s` C4 / `156.6 tok/s` C8 aggregate** (faster at C4/C8 than full MXFP4 due to lower routed-expert weight bandwidth), and stays within a `-2%` quality margin (**GSM8K-250 `240/250` = `96.0%`**, **Tools-30 `30/30` = `100.0%`**, WikiText-2 PPL `6.677`).

## Exact Pins & Hardware

| Field | Value |
|---|---|
| Keystone | `0.5.0` (`custom` engine profile running `llama-server` directly) |
| Engine | `llama.cpp` PR `#35025` (commit `c6d7b7c1bd1352b054218084e1d097fd0950590a`, stacked on merged upstream `#35028` `80ca635e1`, CUDA `13.0`) |
| Upstream checkpoint | `mistralai/NemoChonk-Nano-95B-A7B-Preview` @ `9cd610c3f4de49ebdaed5ca745acee74757713d6` (Mistral 5 Ecosystem Open-Weight License) |
| Local GGUF build | `NemoChonk-Nano-Q8Trunk-IQ3S-imatrix.gguf` (`42 GiB`) + `mtp-NemoChonk-Nano-Q8Trunk-MXFP4.gguf` (`3.3 GiB`) |
| Target hardware | `48 GiB` discrete NVIDIA GPU (`44.71 GiB` / `45,784 MiB` observed GPU memory; measured on `1× GB10`) |
| Context & concurrency | `16,384` tokens/slot × `8` slots (`131,072` total KV, `--no-kv-unified`, `Q8_0` KV cache, `--flash-attn on`) |
| Speculative decoding | Standalone MTP-1 (`-md ... -ngld 999 --spec-draft-n-max 1`, `80.3%` acceptance on GSM8K/Tools) |
| Measured | `2026-12-17` |

> [!NOTE]
> **Why `IQ3_S` and not `IQ2_S`?** We also built and tested `Q8Trunk-IQ2S-imatrix` (`32 GiB`) with the same 40-chunk imatrix to screen a `36–40 GiB` all-GPU tier, but WikiText-2 PPL collapsed from `6.087 → 14.207` (`+133%`). For `16 GiB` and `8 GiB` GPUs, keeping zero-loss `Q8Trunk-MXFP4` (`PPL 6.081`) with routed-expert host-RAM offload is strictly superior to 2-bit quantization; see [16 GiB](../nemochonk-nano-95b-a7b-llamacpp-mxfp4-16gib/) and [8 GiB](../nemochonk-nano-95b-a7b-llamacpp-mxfp4-8gib/).

## Build Local `Q8Trunk-IQ3S-imatrix` Checkpoint

Starting from `NemoChonk-Nano-Q8Trunk-MXFP4.gguf` and `mtp-NemoChonk-Nano-Q8Trunk-MXFP4.gguf` built by [`../nemochonk-nano-95b-a7b-llamacpp-mxfp4-gb10/convert/convert_nano_q8trunk_mxfp4.sh`](../nemochonk-nano-95b-a7b-llamacpp-mxfp4-gb10/convert/convert_nano_q8trunk_mxfp4.sh):

```bash
# 1. Generate 40-chunk importance matrix on WikiText-2 (or mixed calibration corpus)
~/llama.cpp-nemochonk/build/bin/llama-imatrix \
  -m /var/lib/keystone/models/nemochonk-nano-q8trunk-mxfp4/NemoChonk-Nano-Q8Trunk-MXFP4.gguf \
  -f wikitext-2-raw/wiki.train.raw -ngl 999 -c 512 --chunks 40 \
  -o /tmp/nemochonk-nano.imatrix

# 2. Quantize routed experts to IQ3_S while preserving the Q8_0 text trunk
mkdir -p /var/lib/keystone/models/nemochonk-nano-q8trunk-iq3s
~/llama.cpp-nemochonk/build/bin/llama-quantize \
  --imatrix /tmp/nemochonk-nano.imatrix \
  --output-tensor-type Q8_0 --token-embedding-type Q8_0 \
  --tensor-type '\.ffn_.*_exps\.=iq3_s' \
  /var/lib/keystone/models/nemochonk-nano-q8trunk-mxfp4/NemoChonk-Nano-Q8Trunk-MXFP4.gguf \
  /var/lib/keystone/models/nemochonk-nano-q8trunk-iq3s/NemoChonk-Nano-Q8Trunk-IQ3S-imatrix.gguf \
  Q8_0 16

# 3. Hard-link (not symlink) MTP head + LICENSE.md into the target directory
ln /var/lib/keystone/models/nemochonk-nano-q8trunk-mxfp4/mtp-NemoChonk-Nano-Q8Trunk-MXFP4.gguf \
   /var/lib/keystone/models/nemochonk-nano-q8trunk-iq3s/mtp-NemoChonk-Nano-Q8Trunk-MXFP4.gguf
cp /var/lib/keystone/models/nemochonk-nano-q8trunk-mxfp4/LICENSE.md \
   /var/lib/keystone/models/nemochonk-nano-q8trunk-iq3s/LICENSE.md
```

Register and deploy on Keystone `0.5.0`:

```bash
keystone engine add --custom ~/llama.cpp-nemochonk/build/bin/llama-server \
  --name llamacpp-nemochonk-iq3s-48gib \
  --manifest custom/nemochonk-nano-95b-a7b-llamacpp-iq3s-48gib/manifest.yaml --yes

keystone deploy model \
  --file custom/nemochonk-nano-95b-a7b-llamacpp-iq3s-48gib/deployment.yaml --activate --wait
```

## Measured Performance & Quality

Measured on `1× GB10` (`256`-token low-effort decode probes, `temperature: 0`, `8×16k` `Q8_0` KV):

| Metric | Measured (`Q8Trunk-IQ3S-imatrix + MTP-1`) | Reference (`Q8Trunk-MXFP4 + MTP-1`) |
|---|---:|---:|
| GPU VRAM (`nvidia-smi`) | **`44.71 GiB`** (`45,784 MiB`) | `54.21 GiB` (`55,512 MiB`) |
| C1 decode (`256`-tok probe) | **`42.4 tok/s`** | `43.2 tok/s` |
| C4 aggregate (`256`-tok probe) | **`105.8 tok/s`** | `99.1 tok/s` |
| C8 aggregate (`256`-tok probe) | **`156.6 tok/s`** | `143.1 tok/s` |
| WikiText-2 PPL (`32×512`) | `6.6767 ± 0.0931` | `6.0809 ± 0.0824` |
| **Tools-30** (`temperature: 0`) | **30 / 30 (`100.0%`)** ([bench/accuracy-tools.json](bench/accuracy-tools.json)) | 30 / 30 (`100.0%`) |
| **GSM8K-250** (`temperature: 0`) | **240 / 250 (`96.0%`, 1 trunc, 0 err)** ([bench/accuracy-gsm8k.json](bench/accuracy-gsm8k.json)) | 245 / 250 (`98.0%`) |
