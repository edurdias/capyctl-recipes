# Qwen4-35B-A3B NVFP4 + DFlash2 + PLE offload on SGLang, sized for 48 GiB, 8 streams, one GB10

Measured through published CapyCTL 0.2.3 on one NVIDIA GB10 (DGX Spark class). Offloading the 20.5B FP8 PLE table (`--ple-offload-embedding --ple-offload-backend file`) brings SGLang's GPU allocation down to **41.5 GiB** (44.6 GB) with DFlash2 and 8 concurrent slots, saving ~30 GiB compared to the [resident-PLE GB10 recipe](../qwen4-35b-a3b-nvfp4-dflash2-gb10/). Validated on a GB10, not on a discrete 48 GB card.

| | |
|---|---|
| Hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121 GiB OS-visible), aarch64 |
| System | Ubuntu 24.04.5 LTS, NVIDIA driver 580.173.02, CUDA 13.0 (`13.0.r13.0`), kernel `6.17.0-1031-nvidia` |
| Engine | SGLang `0.0.0.dev1+gb69214f35` (PR #55182, includes PR #55681 DFlash aux capture), torch `2.14.1+cu130`, FlashInfer `0.7.4`, transformers `5.19.0` |
| Model | [`RadixArk/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4) at `b5e5f103d0413640b83981af5b9cb932fd0e6d53` |
| Drafter | [`RadixArk/Qwen4-35B-A3B-Dflash2`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2) at `162f0a55c9d0649a91eaf7d4514df15f6c5c95c8` (754 MiB BF16) |
| CapyCTL | `0.2.3` (official `capyctl-0.2.3-linux-aarch64.tar.gz`), standalone with `managed_limit=100GiB` |
| Measured | 2026-12-08 |

### Memory breakdown

| Component | Size |
|---|---|
| Target weights loaded on GPU (PLE offloaded to sparse NVMe file, 19.1 GiB) | 24.91 GB (`23.2 GiB`) |
| DFlash2 drafter weights | 1.26 GB (`1.17 GiB`) |
| KV pool (`8 GiB` BF16 target + draft KV) + GDN Mamba state + CUDA graphs | 18.43 GB (`17.2 GiB`) |
| **Total SGLang GPU allocation** (`avail mem: 112.62 -> 68.02 GB`) | **44.60 GB (`41.5 GiB`)** |
| CapyCTL measured unified startup peak (`startup.measured.peak_bytes`) | 49.54 GiB |
| Machine memory in use under load (`MemTotal - MemAvailable`, incl. up to 8 GiB PLE page cache) | 53.6–54.5 GiB |

> [!NOTE]
> On a discrete 48 GiB GPU with separate host RAM, replace `--ple-offload-backend file` with `--ple-offload-backend pinned` in [deployment.yaml](deployment.yaml). With `file` on GB10, cold random-token n-gram lookups beyond the 8.0 GiB resident page-cache cap hit NVMe reads, causing 16k and 32k prefill TTFT to climb to 28.4 s and 169 s; `pinned` keeps the PLE table in host RAM and avoids SSD page faults.

## Run it

```bash
hf download RadixArk/Qwen4-35B-A3B-Dflash2 \
  --revision 162f0a55c9d0649a91eaf7d4514df15f6c5c95c8 \
  --local-dir /home/me/drafters/Qwen4-35B-A3B-Dflash2
capyctl engine add /home/me/sglang-qwen4-pr55182-venv \
  --allow-remote-code \
  --approve-option=--speculative-draft-model-path \
  --approve-path /home/me/drafters \
  --env MAX_JOBS=2
capyctl deploy model --file deployment.yaml
capyctl start deployment qwen4-35b-a3b-48gib --wait
```

## Measured through CapyCTL 0.2.3

- **Ready (warm FlashInfer kernel caches):** **221 s**
- **Context sweep** (`capyctl-bench 0.3.1`, 2 runs/point, `max_tokens: 128`, `temperature: 0`, 1 stream):

| Context | Decode (tok/s) | Prompt processing (tok/s) | TTFT (s) | TPOT (ms) | Peak unified mem (GiB) |
|---|---:|---:|---:|---:|---:|
| 0.5k | 44.8 | 1,293 | 0.433 | 22.3 | 53.6 |
| 2k | 46.4 | 2,394 | 0.849 | 21.6 | 53.6 |
| 8k | 44.2 | 2,654 | 3.04 | 22.9 | 54.5 |
| 16k | 45.6 | 715 | 28.4 | 22.0 | 54.2 |
| 32k | 45.5 | 204 | 169 | 22.0 | 54.3 |

- **Concurrency** (`capyctl-bench 0.3.1`, 3 rounds + 1 warmup, `max_tokens: 512`, `temperature: 0`):

| Streams | Aggregate (tok/s) | Per stream (tok/s) | TTFT p50 / p95 (s) | TPOT (ms) | Peak unified mem (GiB) |
|---:|---:|---:|---:|---:|---:|
| 1 | 60.2 | 62.1 | 0.219 / 0.276 | 16.1 | 54.0 |
| 2 | 79.5 | 40.5 | 0.169 / 0.183 | 24.7 | 54.1 |
| 4 | 102 | 28.2 | 0.159 / 0.168 | 35.5 | 54.0 |
| 8 | 162 | 21.5 | 0.197 / 0.217 | 46.5 | 54.1 |

Full `capyctl-bench` output: [bench/summary.md](bench/summary.md) · [bench/report.html](bench/report.html) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json). See [comparisons/qwen4-35b-a3b-gb10-sglang/](../../comparisons/qwen4-35b-a3b-gb10-sglang/) for the side-by-side comparison against the drafts-off baseline and resident-PLE GB10 recipe.

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

## Accuracy

Run through published CapyCTL 0.2.3 (`temperature: 0`, 8 concurrent streams, 2,048-token cap) using the repo's [chat comparison scorer](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/b18.py) and [pinned inputs](../../comparisons/qwen3.8-27b-sglang-dflash2-vs-mtp-eagle-gb10/accuracy/):

- **GSM8K:** **245/250 (98.0%)**, 0 truncated, 0 HTTP errors.
- **Tool-call format checks:** **29/30**, 0 HTTP errors (missed only `schedule_meeting`).

[Per-case scores and dataset hashes](bench/accuracy.json).
