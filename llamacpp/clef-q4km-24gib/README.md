# Clef (Q4_K_M GGUF) on llama.cpp 1.1.0, 24 GiB

Measured through published Keystone 0.2.3 on one NVIDIA GB10 (128 GB unified memory); **24 GiB discrete-card fit is projected** from the GB10 measurements. The shipped manifest sets `--ubatch-size 4096` and `resources.gpu: 20GiB` (`20,480 MiB`), staying above the **19.38 GiB (`19,841 MiB`)** observed `llama-server` allocation at `ubatch=4096` and clearing Keystone 0.2.3's default 8% discrete standalone reserve (~`22,600 MiB` managed) for inputs up to 4,096 tokens (`100% GPU-resident`, `tp=1, pp=1`, `context_length: 16384`). The full six-suite accuracy evaluation and 7k-token latency sweep below were recorded in a separate GB10 run at `--ubatch-size 8192` (**23.45 GiB** / `24,009 MiB` observed) because all 508 API-Bank inputs span 6,428–7,389 tokens.

Clef is Cloudflare's 27B decision model (Qwen3.8-27B), `18.20 GiB` as `Clef-Q4_K_M.gguf`. It answers typed questions about a text (`POST /v1/systemone`) with calibrated probabilities in a single forward pass. On GB10 (measured at `--ubatch-size 8192`), it answers one question about a 200-token text in **399 ms p50** (29% faster than the earlier `v0.7.0` Q8_0 recipe's 560 ms, matching SGLang BF16's 395 ms), starts in **25.4 s** warm (operator observation outside `bench/`), and beats BF16 gold accuracy on **four of six** benchmark suites (**91.7%** API-Bank, **92.8%** BoolQ, **49.0%** GPQA Diamond, **80.7%** Home appliances; trails on **90.0%** AG News vs. 90.4% and **72.2%** Typed Decisions vs. 72.4%).

For a **32 GiB** projected target with higher BF16 top-1 agreement (`98.79%`) and full 10,240-token batch headroom, see [Clef Q6_K 32 GiB](../clef-q6k-32gib/). For **≥99%** five-suite BF16 top-1 agreement (`99.00%`), see [Clef Q8_0 38 GiB](../clef-gb10/) or [Clef BF16 SGLang](../../sglang/clef-gb10/).

| | |
|---|---|
| Test hardware | 1x NVIDIA GB10, compute capability 12.1, 128 GB unified memory (121.7 GiB OS-visible), aarch64 (measured on GB10; discrete 24 GiB fit projected at `--ubatch-size 4096`) |
| System | Ubuntu 24.04, NVIDIA driver 580.173.02, CUDA 13.0 |
| Engine | llama.cpp `llama-server` `1.1.0` (commit `1715275`, `-DGGML_CUDA=ON`) |
| Model | [`ggml-org/Clef-GGUF`](https://huggingface.co/ggml-org/Clef-GGUF) at `415c1d23f2355fb087cfd4cdb2c04ff6422f4970`, `Clef-Q4_K_M.gguf` (18.20 GiB / 19.54 GB, SHA-256 `06a819954debafc9664ac6bf3898818185d21d7efe36d0f01009d9958bf6e1fd`) |
| Keystone | `0.2.3` (`keystone-0.2.3-linux-aarch64`), `keystone start standalone` |
| Measured | 2026-12-11 |

## Run it

Decision models need Keystone 0.1.5 or later (`api: decisions`). The manifest pins the GGUF at the commit above, so the host downloads and verifies it into its model store (`~/models/sources`) on the first start:

```bash
keystone engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment clef-q4km-24gib --wait
```

Ask it something:

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/systemone \
  -H @- -H 'Content-Type: application/json' \
  -d '{"model": "clef-q4km-24gib", "state": "The ticket says: my card was charged twice for one order.", "questions": {"team": {"type": "choice", "instructions": "Which team should handle this ticket?", "criteria": {"billing": "charges, refunds, invoices", "shipping": "deliveries and tracking", "technical": "bugs and errors"}}, "urgent": {"type": "noul", "instructions": "Is the customer losing money right now?"}}}' \
  <<< "Authorization: Bearer $KEY" | python3 -m json.tool
```

Chat completions are refused with HTTP 400:

```text
{"code":"api_mismatch","message":"model clef-q4km-24gib serves the decisions API, which /v1/chat/completions does not answer; send its requests to POST /v1/systemone"}
HTTP 400
```

## Measured through Keystone 0.2.3

All latency, concurrency, and six-suite accuracy measurements below were collected on 1× NVIDIA GB10 using a hash-verified local copy of `Clef-Q4_K_M.gguf` (`06a81995…e1fd`) in a separate GB10 run at `--ubatch-size 8192` (`23.45 GiB` observed GPU allocation) so all 508 API-Bank inputs (6,428–7,389 tokens) and the 7k latency sweep ran in a single batch. The shipped `deployment.yaml` sets `--ubatch-size 4096` and `resources.gpu: 20GiB` (`19.38 GiB` observed on GB10) to clear Keystone 0.2.3's default 8% standalone reserve (~`22,600 MiB`) on a discrete 24 GiB card for inputs ≤ 4,096 tokens.

| Number | Value |
|---|---|
| Ready time, cold *(operator observation outside `bench/`)* | 35.0 s (checkpoint digest + load; excludes download) |
| Ready time, warm *(operator observation outside `bench/`)* | 25.4 s after `keystone stop deployment clef-q4km-24gib` |
| `llama-server` GPU memory *(observed `nvidia-smi` outside `bench/`)* | **19.38 GiB** (`19,841 MiB`) at shipped `--ubatch-size 4096`; **23.45 GiB** (`24,009 MiB` post-bench / `23,873 MiB` ready) at `--ubatch-size 8192` |
| Machine unified memory in use, max sampled (`MemTotal - MemAvailable`) | 31.7 GiB max (`31.679 GiB` max sampled at `--ubatch-size 8192`, `31.6 GiB` highest point median; host-wide unified memory) |
| Decisions/s, 1 / 2 / 4 / 8 users (3q, 2k state) | **0.434 / 0.434 / 0.432 / 0.431** (0 failed) |
| Questions/s, 1 / 2 / 4 / 8 users (3q, 2k state) | **1.30 / 1.30 / 1.30 / 1.29** |
| Repeated text (3q, 2k state) | 2,428 ms p50 against 2,316 ms cold (prompt cache off for decision models) |
| AG News (500 test rows) | **90.0%** accuracy, Brier 0.168, ECE 0.036 |
| BoolQ (500 validation rows) | **92.8%** accuracy, Brier 0.059, ECE 0.019 |
| Typed Decisions (400 cases, 2,000 decisions) | **72.2%** accuracy, KL from gold 0.193, ECE 0.022 |
| Decision Index components | API-Bank **91.7%** (`466/508`), GPQA Diamond **49.0%** (`96/196`), Home appliances **80.7%** (`71/88`) |

Latency, one request at a time, request sent to the whole answer read, p50 / p95 in ms (20 timed runs per point after 3 warm-up runs; 0 errors):

| Questions | 200-token state | 2k-token state | 7k-token state |
|---|---:|---:|---:|
| 1 | 399 / 459 | 2,149 / 2,190 | 10,954 / 11,143 |
| 3 | 630 / 639 | 2,315 / 2,352 | 11,156 / 11,407 |
| 5 | 703 / 713 | 2,493 / 2,605 | 11,415 / 11,589 |

Full `shardiolabs-bench 0.3.1` output: [bench/report.html](bench/report.html) · [bench/summary.md](bench/summary.md) · [bench/data.csv](bench/data.csv) · [bench/results/clef-q4km.json](bench/results/clef-q4km.json) · [bench/vs-bf16.json](bench/vs-bf16.json).

![Latency 1 question](bench/charts/latency-1q.png)

![Concurrency throughput](bench/charts/concurrency-requests_per_s.png)

## BF16 agreement and probability drift

Compared row-for-row against the pinned `Cloudflare/clef` BF16 SGLang reference ([`sglang/clef-gb10`](../../sglang/clef-gb10/), `0b331204`) across all five prediction suites (`3,704` scored decisions; TVD covers the `3,000` decisions with probability distributions), recorded in the separate GB10 `--ubatch-size 8192` run ([bench/vs-bf16.json](bench/vs-bf16.json)):

| Suite | Decisions | BF16 gold | Q4_K_M gold | Top-1 agreement vs BF16 (95% Wilson) | Mean TVD | Max TVD |
|---|---:|---:|---:|---|---:|---:|
| AG News | 500 | 90.4% | 90.0% | **99.20%** (`496/500`, 97.96–99.69%) | 0.0068 | 0.1667 |
| BoolQ | 500 | 92.4% | **92.8%** | **99.60%** (`498/500`, 98.55–99.89%) | 0.0081 | 0.2053 |
| Typed Decisions | 2,000 | 72.4% | 72.2% | 96.65% (`1,933/2,000`, 95.77–97.35%) | 0.0234 | 0.1991 |
| API-Bank | 508 | 91.5% | **91.7%** | 98.82% (`502/508`, 97.45–99.46%) | — | — |
| GPQA Diamond | 196 | 48.0% | **49.0%** | 96.43% (`189/196`, 92.81–98.26%) | — | — |
| **5 prediction suites combined** | **3,704** | — | — | **97.68%** (`3,618/3,704`, 97.14–98.12%) | **0.0181** | **0.2053** |

Home appliances (88 cases, tracked separately because the benchmark artifact records case correctness rather than predicted values): Q4_K_M gold **80.7%** (`71/88`) vs. BF16 **79.5%** (`70/88`); case-correctness match with BF16 is `87/88` (`98.86%`).

While `Q4_K_M` beats BF16 gold accuracy on four of six suites and reaches **99.2%–99.6%** BF16 top-1 agreement on AG News and BoolQ, its five-suite BF16 top-1 agreement is **97.68%** (`3,618/3,704`, `mean TVD 0.0181`, `max TVD 0.2053`), below the 99% target. Note that `Q6_K` (`98.79%`, `3,659/3,704`) is also slightly below 99%; workloads strictly requiring **≥99%** five-suite BF16 top-1 agreement should use [Clef Q8_0 38 GiB](../clef-gb10/) (`99.00%`, `3,667/3,704`) or [Clef BF16 SGLang](../../sglang/clef-gb10/).

## Notes

- **VRAM scaling with `--ubatch-size` *(separately observed `nvidia-smi` snapshots on GB10 outside `bench/`)*.** `llama.cpp` evaluates a decision request in one physical batch and reserves an `O(ubatch²)` F32 compute buffer in the Clef decision head. Observed `llama-server` GPU memory for `Clef-Q4_K_M.gguf` (`18.20 GiB`) with `--flash-attn on`:
  - `--ubatch-size 2048`: **18.50 GiB** (`18,945 MiB`)
  - `--ubatch-size 4096` (**shipped default**, `resources.gpu: 20GiB`): **19.38 GiB** (`19,841 MiB`) — clears Keystone 0.2.3's default 8% standalone reserve (~`22,600 MiB` managed) on a discrete 24 GiB card for inputs ≤ 4,096 tokens
  - `--ubatch-size 8192` *(used for the full-suite GB10 accuracy and 7k latency run above)*: **23.45 GiB** (`24,009 MiB`) — covers inputs up to 8,192 tokens including API-Bank (6,428–7,389 tokens), but exceeds a 24 GiB card's default standalone managed limit
  - `--ubatch-size 10240`: **25.90 GiB** (`26,523 MiB`)
  - `--ubatch-size 16384`: **37.66 GiB** (`38,561 MiB`, or `47.25 GiB` with `--flash-attn off`)
- **No parking.** Decision models start and stop (`residency: restart_only`).
- **Unauthenticated loopback surfaces.** As for every llama.cpp deployment, `llama-server`'s own routes answer without a key on its loopback listener; Keystone's endpoint requires one.
