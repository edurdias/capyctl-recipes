# Qwen4-35B-A3B NVFP4 on SGLang: DFlash2, PLE file offload, and drafts-off baseline

[Benchmark report](bench/report.html) · [Tables](bench/summary.md) · [CSV](bench/data.csv) · [Baseline manifest](deployment-baseline.yaml) · [Summary card (dark)](bench/summary/summary-wide-dark.png) · [(light)](bench/summary/summary-wide.png)

![Qwen4-35B-A3B NVFP4 on SGLang summary card](bench/summary/summary-wide-dark.png)

All three configurations serve [`RadixArk/Qwen4-35B-A3B-NVFP4`](https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4) (`b5e5f103d0413640b83981af5b9cb932fd0e6d53`) on the same NVIDIA GB10 through published **Keystone 0.2.3** and **SGLang `0.0.0.dev1+gb69214f35`** (PR #55182), measured with `shardiolabs-bench 0.3.1` on 2026-12-08.

- **DFlash2 vs. baseline (resident PLE):** **+74% to +89%** faster decode across 0.5k–64k prompts (**56.7–63.8** vs. **32.7–34.1 tok/s**), **+122% (+2.22×)** at 1 stream on 512-token concurrency prompts (**74.9** vs. **33.8 tok/s**), and **+15%** higher aggregate at 8 streams (**205** vs. **178 tok/s**), for ~20 GiB more unified memory (**83.8** vs. **63.0 GiB**).
- **48 GiB target (`--ple-offload-embedding --ple-offload-backend file` + DFlash2):** cuts SGLang's GPU allocation to **41.5 GiB** (54.0 GiB total unified incl. 8 GiB PLE page-cache budget), stays **+78%** faster than drafts-off at 1 stream (**60.2** vs. **33.8 tok/s**) and hits **162 tok/s** at 8 streams with **245/250 (98.0%)** GSM8K. With `file` offload on NVMe, cold random-token page faults slow 16k and 32k prefill TTFT to **28.4 s** and **169 s** (discrete 48 GiB cards with separate host RAM should use `--ple-offload-backend pinned`).

## Concurrency (512 output tokens, 3 rounds, temperature 0)

| Variant | Recipe | C1 (tok/s) | C2 (tok/s) | C4 (tok/s) | **C8 (tok/s)** | Peak unified GiB | SGLang GPU GiB | GSM8K (250) | Tool calls (30) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Baseline (no drafts)** | [deployment-baseline.yaml](deployment-baseline.yaml) | 33.8 | 67.2 | 115 | 178 | 63.0 | — | — | — |
| **Full (DFlash2, resident PLE)** | [sglang/qwen4-35b-a3b-nvfp4-dflash2](../../sglang/qwen4-35b-a3b-nvfp4-dflash2/) | **74.9** (+122%) | **92.1** (+37%) | **135** (+17%) | **205** (+15%) | 83.8 | ~79.6 | 244/250 (97.6%) | 29/30 |
| **48 GiB target (DFlash2 + PLE file offload)** | [sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib](../../sglang/qwen4-35b-a3b-nvfp4-dflash2-48gib/) | 60.2 (+78%) | 79.5 (+18%) | 102 (-11%) | 162 (-9%) | **54.0** | **41.5** | **245/250 (98.0%)** | 29/30 |

## Context sweep (1 stream, 128 output tokens, 2 runs)

| Context | Baseline decode / TTFT | GB10 DFlash2 decode / TTFT | 48 GiB PLE-offload decode / TTFT |
|---|---:|---:|---:|
| 0.5k | 34.1 tok/s / 0.156 s | **63.8 tok/s** / 0.180 s | 44.8 tok/s / 0.433 s |
| 2k | 33.2 tok/s / 0.439 s | **61.6 tok/s** / 0.464 s | 46.4 tok/s / 0.849 s |
| 8k | 33.0 tok/s / 1.73 s | **59.0 tok/s** / 2.07 s | 44.2 tok/s / 3.04 s |
| 16k | 32.7 tok/s / 3.31 s | **56.7 tok/s** / 3.34 s | 45.6 tok/s / 28.4 s |
| 32k | 33.0 tok/s / 6.69 s | **59.5 tok/s** / 6.72 s | 45.5 tok/s / 169 s |
| 64k | 32.8 tok/s / 13.9 s | **62.0 tok/s** / 15.7 s | — |

![Concurrency aggregate throughput](bench/charts/concurrency-aggregate_tps.png)

![Context decode speed](bench/charts/context-decode_tps.png)
