# Clef (Q6_K GGUF) on llama.cpp 1.1.0, 32 GiB

Measured through published Keystone 0.2.3 on one NVIDIA GB10 (128 GB unified memory); **32 GiB discrete-card fit is projected** from the GB10 measurement. Keeps all layers **100% GPU-resident** (`tp=1, pp=1`, `context_length: 16384`) at **29.30 GiB** (`30,008 MiB` `llama-server` GPU allocation observed at `--ubatch-size 10240`, covering 8k-state 5-question inputs up to 8,680 archived tokens; `resources.gpu: 30100MiB` = `29.39 GiB` clears both the `30,008 MiB` observation and Keystone 0.2.3's nominal 32 GiB standalone 8% reserve of ~`30,146 MiB` managed, leaving ~`138 MiB` of managed margin and ~`2.70 GiB` below nominal 32 GiB VRAM).

Clef is Cloudflare's 27B decision model (Qwen3.8-27B), `21.74 GiB` as `Cloudflare_clef-Q6_K.gguf`. It answers typed questions about a text (`POST /v1/systemone`) with calibrated probabilities in one forward pass. On GB10, it answers one question about a 200-token text in **491 ms p50** (faster than the earlier `v0.7.0` Q8_0 recipe's 560 ms), starts in **28.4 s** warm (operator observation outside `bench/`), reproduces the BF16 SGLang gold scores exactly on API-Bank (**91.5%**) and GPQA Diamond (**48.0%**), exceeds BF16 on Typed Decisions (**72.5%** vs. 72.4%), BoolQ (**92.6%** vs. 92.4%), and Home appliances (**81.8%** vs. 79.5%), and matches `Q8_0`'s exact BF16 top-1 agreement rates on AG News (**99.60%**), BoolQ (**99.80%**), API-Bank (**99.41%**), and GPQA Diamond (**97.96%**).

For a **24 GiB** projected target (`Q4_K_M`, 19.38 GiB at shipped `--ubatch-size 4096` / 23.45 GiB at `8192`, 399 ms p50 on GB10), see [Clef Q4_K_M 24 GiB](../clef-q4km-24gib/) and the [Clef 24–32 GiB comparison](../../comparisons/clef-24-32gib-llamacpp/).

| | |
|---|---|
| Test hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 (measured on GB10; discrete 32 GiB fit projected) |
| System | Ubuntu 24.04, NVIDIA driver 580.173.02, CUDA 13.0 |
| Engine | llama.cpp `llama-server` `1.1.0` (commit `1715275`, `-DGGML_CUDA=ON`) |
| Model | [`bartowski/Cloudflare_clef-GGUF`](https://huggingface.co/bartowski/Cloudflare_clef-GGUF) at `9d3b28af7cfe8b3575e9f06ea42f12ed4ccf3f3c`, `Cloudflare_clef-Q6_K.gguf` (21.74 GiB / 23.34 GB, SHA-256 `273baf4e3e8576c51650d14ad24914fd791cd0860caa25f985335a9d81bc230c`) |
| Keystone | `0.2.3` (`keystone-0.2.3-linux-aarch64`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Run it

Decision models need Keystone 0.1.5 or later (`api: decisions`). The manifest pins the GGUF at the commit above, so the host downloads and verifies it into its model store (`~/models/sources`) on the first start:

```bash
keystone engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment clef-q6k-32gib --wait
```

Ask it something:

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/systemone \
  -H @- -H 'Content-Type: application/json' \
  -d '{"model": "clef-q6k-32gib", "state": "The ticket says: my card was charged twice for one order.", "questions": {"team": {"type": "choice", "instructions": "Which team should handle this ticket?", "criteria": {"billing": "charges, refunds, invoices", "shipping": "deliveries and tracking", "technical": "bugs and errors"}}, "urgent": {"type": "noul", "instructions": "Is the customer losing money right now?"}}}' \
  <<< "Authorization: Bearer $KEY" | python3 -m json.tool
```

Chat completions are refused with HTTP 400 (`api_mismatch`).

## Measured through Keystone 0.2.3

Measurements used a local copy of `Cloudflare_clef-Q6_K.gguf` whose SHA-256 matches the pinned Hugging Face revision (`273baf4e…230c`), with every other manifest field unchanged.

| Number | Value |
|---|---|
| Ready time, cold *(operator observation outside `bench/`)* | 71.0 s (checkpoint digest + load; excludes download) |
| Ready time, warm *(operator observation outside `bench/`)* | 28.4 s after `keystone stop deployment clef-q6k-32gib` |
| `llama-server` GPU memory *(observed `nvidia-smi` outside `bench/`)* | **29.30 GiB** (`30,008 MiB` post-benchmark; `29,852 MiB` ready) at `--ubatch-size 10240` |
| Machine unified memory in use, max sampled (`MemTotal - MemAvailable`) | 39.0 GiB max (`39.043 GiB` max sampled; `38.4 GiB` latency-point median; host-wide unified memory) |
| Decisions/s, 1 / 2 / 4 / 8 users (3q, 2k state) | **0.365 / 0.365 / 0.360 / 0.363** (0 failed) |
| Questions/s, 1 / 2 / 4 / 8 users (3q, 2k state) | **1.10 / 1.10 / 1.08 / 1.09** |
| Repeated text (3q, 2k state) | 2,866 ms p50 against 2,744 ms cold (prompt cache off for decision models) |
| AG News (500 test rows) | **90.0%** accuracy, Brier 0.167, ECE 0.039 |
| BoolQ (500 validation rows) | **92.6%** accuracy, Brier 0.062 |
| Typed Decisions (400 cases, 2,000 decisions) | **72.5%** accuracy, KL from gold 0.190, ECE 0.021 |
| Decision Index components | API-Bank **91.5%** (`465/508`), GPQA Diamond **48.0%** (`94/196`), Home appliances **81.8%** (`72/88`) |

Latency, one request at a time, request sent to the whole answer read, p50 / p95 in ms (20 timed runs per point after 3 warm-up runs; 0 errors):

| Questions | 200-token state | 2k-token state | 8k-token state |
|---|---:|---:|---:|
| 1 | 491 / 560 | 2,578 / 2,611 | 12,985 / 13,132 |
| 3 | 758 / 767 | 2,741 / 2,778 | 13,239 / 13,428 |
| 5 | 860 / 868 | 2,949 / 3,075 | 13,543 / 13,627 |

Full `shardiolabs-bench 0.3.1` output: [bench/report.html](bench/report.html) · [bench/summary.md](bench/summary.md) · [bench/data.csv](bench/data.csv) · [bench/results/clef-q6k.json](bench/results/clef-q6k.json) · [bench/vs-bf16.json](bench/vs-bf16.json).

![Latency 1 question](bench/charts/latency-1q.png)

![Concurrency throughput](bench/charts/concurrency-requests_per_s.png)

## BF16 agreement and probability drift

Compared row-for-row against the pinned `Cloudflare/clef` BF16 SGLang reference ([`sglang/clef-gb10`](../../sglang/clef-gb10/), `0b331204`) across all five prediction suites (`3,704` scored decisions; TVD covers the `3,000` decisions with probability distributions) ([bench/vs-bf16.json](bench/vs-bf16.json)):

| Suite | Decisions | BF16 gold | Q6_K gold | Top-1 agreement vs BF16 (95% Wilson) | Mean TVD | Max TVD |
|---|---:|---:|---:|---|---:|---:|
| AG News | 500 | 90.4% | 90.0% | **99.60%** (`498/500`, 98.55–99.89%) | **0.0036** | **0.0638** |
| BoolQ | 500 | 92.4% | **92.6%** | **99.80%** (`499/500`, 98.88–99.96%) | **0.0035** | **0.0640** |
| Typed Decisions | 2,000 | 72.4% | **72.5%** | 98.25% (`1,965/2,000`, 97.58–98.74%) | **0.0123** | **0.1048** |
| API-Bank | 508 | 91.5% | **91.5%** | **99.41%** (`505/508`, 98.28–99.80%) | — | — |
| GPQA Diamond | 196 | 48.0% | **48.0%** | 97.96% (`192/196`, 94.87–99.20%) | — | — |
| **5 prediction suites combined** | **3,704** | — | — | **98.79%** (`3,659/3,704`, 98.38–99.09%) | **0.0093** | **0.1048** |

Home appliances (88 cases, tracked separately because the benchmark artifact records case correctness rather than predicted values): Q6_K gold **81.8%** (`72/88`, field acc `98.87%`) vs. BF16 **79.5%** (`70/88`); case-correctness match with BF16 is `82/88` (`93.18%`).

Across the five prediction suites, `Q6_K` scores **98.79%** (`3,659/3,704`, 95% Wilson `98.38–99.09%`, `mean TVD 0.0093`, `max TVD 0.1048`) — slightly below the 99% target (8 fewer matches to BF16 than `Q8_0`'s `3,667/3,704 = 99.00%`, `mean TVD 0.0071`, `max TVD 0.0832`; directly comparing `Q6_K` against `Q8_0` row-for-row, the two predict different answers on `48/3,704` rows) while cutting observed GPU allocation from `35.4 GiB` down to **29.30 GiB** for a projected 32 GiB discrete fit. Workloads strictly requiring **≥99%** five-suite BF16 top-1 agreement should use [Clef Q8_0 38 GiB](../clef-gb10/) (`99.00%`) or [Clef BF16 SGLang](../../sglang/clef-gb10/).

## Notes

- **VRAM sizing (`--ubatch-size 10240`).** `llama.cpp` evaluates a decision request in one physical batch and reserves an `O(ubatch²)` F32 compute buffer in the Clef decision head. `--ubatch-size 10240` with `--flash-attn on` holds observed GB10 GPU allocation to **29.30 GiB** (`30,008 MiB`, ~`138 MiB` below a nominal 32 GiB card's `30,146 MiB` default standalone managed limit and ~`2.70 GiB` below nominal 32 GiB VRAM) while covering 8k-state 5-question requests (largest archived timed input **8,680 tokens**) and all six accuracy suites with zero errors.
- **No parking.** Decision models start and stop (`residency: restart_only`).
- **Unauthenticated loopback surfaces.** As for every llama.cpp deployment, `llama-server`'s own routes answer without a key on its loopback listener; Keystone's endpoint requires one.
