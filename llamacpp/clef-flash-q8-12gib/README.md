# Clef-Flash (Q8_0 GGUF) on llama.cpp, 12 GiB discrete GPU

Measured through Keystone `0.2.1` on an RTX 4090 Laptop 16 GB discrete GPU. Sized to admit and run strictly inside Keystone standalone's managed GPU limit on a 12 GiB discrete card (`total - max(1 GiB, 8%)`, ~`11,258 MiB` on a `12,282 MiB` driver-reported card; `resources: {gpu: 10GiB, ram: 2GiB}`). Serves all 33/33 layers of [`ggml-org/Clef-Flash-GGUF`](https://huggingface.co/ggml-org/Clef-Flash-GGUF) (`Clef-Flash-Q8_0.gguf`, 8.99 GiB) entirely on the GPU at **9.83 GiB** (`10,070 MiB`) peak VRAM (**>1.1 GiB** headroom under the standalone managed limit), answering one question about a 200-token state in **84.7 ms** p50 (**87.6 ms** p95) and sustaining **2.14–2.16 requests/s** (**6.41–6.47 questions/s**) across C1–C8 with zero errors. Evaluated across all 2,192 held-out requests (5,294 questions, up to 7,389 tokens) using the same `Q8_0` checkpoint in an 8k 8-block CPU-offload run (`11.54 GiB` peak), `Q8_0` achieves **99.263%** held-out BF16 top-1 agreement (`5,255/5,294`) — clearing the **≥99%** agreement target.

For **8 GiB** cards (`Q4_K_M` at 6.79 GiB under standalone's 7.0 GiB managed limit), see [8 GiB Q4_K_M](../clef-flash-q4km-8gib/) and the [Clef-Flash small-card comparison](../../comparisons/clef-flash-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB discrete (Ada SM89), 61 GiB RAM, x86_64 (another workload's engine, 2.5 GiB, was resident; engine-process peak measured directly at **9.83 GiB** / `10,070 MiB` full-GPU and **10.78 GiB** / `11,038 MiB` on the 8k companion, both under the 11.0 GiB standalone managed limit of a 12 GiB card) |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`ggml-org/Clef-Flash-GGUF`](https://huggingface.co/ggml-org/Clef-Flash-GGUF) at `c3d925454595d792d5333da8b35f3c09911f7568`, `Clef-Flash-Q8_0.gguf` (8.99 GiB, SHA-256 `25f801e2a27610b0ccc0cb1558d7eda3d7a304e34e2c4a04e3079357ff7d906e`) |
| Keystone | `0.2.1` (`keystone start standalone`; manifests also validated with `0.2.0-rc.2`) |
| Measured | 2026-12-11 |

## Run it

Decision models need Keystone 0.1.5 or later (`api: decisions`). The manifest pins the GGUF at the commit above, so the host downloads and verifies it into its model store on the first start:

```bash
keystone engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment clef-flash-q8-12gib --wait
```

Ask it something:

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/systemone \
  -H @- -H 'Content-Type: application/json' \
  -d '{"model": "clef-flash-q8-12gib", "state": "The ticket says: my card was charged twice for one order.", "questions": {"team": {"type": "choice", "instructions": "Which team should handle this ticket?", "criteria": {"billing": "charges, refunds, invoices", "shipping": "deliveries and tracking", "technical": "bugs and errors"}}, "urgent": {"type": "noul", "instructions": "Is the customer losing money right now?"}}}' \
  <<< "Authorization: Bearer $KEY" | python3 -m json.tool
```

Chat completions are refused with HTTP 400:

```text
{"code":"api_mismatch","message":"model clef-flash-q8-12gib serves the decisions API, which /v1/chat/completions does not answer; send its requests to POST /v1/systemone"}
HTTP 400
```

## Measured through Keystone 0.2.1

| Number | Value |
|---|---|
| Ready time, cold / warm (CLI wall clock, off-record) | 3.84 s / 3.30 s (`4.93 s` warm on `deployment-8k.yaml`) |
| Peak GPU memory (`llama-server`) | **9.83 GiB** (`10,028 MiB` idle → `10,070 MiB` / `9.834 GiB` peak under load; all 33/33 layers on GPU) against `10GiB` GPU and `2GiB` RAM reserved |
| Decisions/s, 1 / 2 / 4 / 8 users (3q, 2k state) | **2.15 / 2.16 / 2.14 / 2.14** (0.0% error rate) |
| Questions/s, 1 / 2 / 4 / 8 users (3q, 2k state) | **6.46 / 6.47 / 6.41 / 6.41** |
| Repeated text (3q, 2k state) | 466 ms p50 against 463 ms cold (prompt cache off for decision models) |
| AG News (500 test rows) | 89.6% accuracy, Brier 0.166, ECE 0.039 |
| BoolQ (500 validation rows) | 89.6% accuracy, Brier 0.075, ECE 0.032 |
| Typed Decisions (400 cases, 2,000 decisions) | 70.6% accuracy, KL from gold 0.209, ECE 0.012 |
| Decision Index components | API-Bank **92.91%** (`472/508`, equal gold score to BF16's `472/508` with `503/508` top-1 agreement; measured in separate 8k 8-block CPU-offload run at `11.54 GiB` peak, [bench/api-bank-gold.json](bench/api-bank-gold.json)), GPQA Diamond **52.0%**, Home appliances **95.5%** |
| Held-out BF16 top-1 agreement (5,294 questions; 8k 8-block eval) | **99.263%** (`5,255/5,294`; 95% Wilson `98.995%–99.461%`), mean TV `0.00587`, max TV `0.21915`, mean KL `0.000459`, max probability-sum error `1.11e-15` ([bench/vs-bf16-heldout.json](bench/vs-bf16-heldout.json)) |

Latency, one request at a time, request sent to the whole answer read, p50 / p95 in ms (50 timed runs after 5 warm-ups, zero errors):

| Questions | 200-token state | 2k-token state | 3.2k-token state |
|---|---:|---:|---:|
| 1 | 84.7 / 87.6 | 437 / 450 | 735 / 786 |
| 3 | 115 / 120 | 464 / 519 | 804 / 828 |
| 5 | 144 / 149 | 506 / 525 | 845 / 856 |

> [!NOTE]
> For inputs up to **8,192 tokens** (such as full API-Bank tool catalogs) inside a 12 GiB standalone card's managed limit (~`11,258 MiB` on a `12,282 MiB` driver-reported card), use the companion [deployment-8k.yaml](deployment-8k.yaml): offloads 12 of 32 backbone blocks to host RAM (`--override-tensor "blk\\.([0-9]|1[01])\\..*=CPU"`, `resources: {gpu: 11200MiB, ram: 4GiB}`) so the `5.17 GiB` `--ubatch-size 8192` decision-head buffer fits at **10.78 GiB** (`11,038 MiB`) peak VRAM (`10,850 MiB` idle). Measured with the same 50-run / 100-request sample counts at **361 / 379 ms** (1q 200 tok), **709 / 721 ms** (1q 2k), **2,344 / 2,400 ms** (1q 7.2k), and **1.33–1.35 requests/s** (**3.98–4.05 questions/s**) across C1–C8 with zero errors ([bench/results-8k.json](bench/results-8k.json); accuracy was measured on the earlier 8-block 8k run rather than rerun on the 12-block companion). On a 16 GiB card, removing `--override-tensor` and raising `resources.gpu` to `14GiB` keeps all 33/33 layers on GPU at **13.47 GiB** (`13,794 MiB`, [ubatch-vram-probe.json](../../comparisons/clef-flash-llamacpp-small-cards/bench/ubatch-vram-probe.json)).

Full `shardiolabs-bench 0.3.1` output: [bench/report.html](bench/report.html) · [bench/summary.md](bench/summary.md) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json) · [bench/results-8k.json](bench/results-8k.json) · [bench/vs-bf16-heldout.json](bench/vs-bf16-heldout.json) · [bench/api-bank-gold.json](bench/api-bank-gold.json).

![Concurrency throughput](bench/charts/concurrency-requests_per_s.png)

## Held-out BF16 agreement breakdown (8k 8-block evaluation)

Evaluated across all 2,192 held-out requests (5,294 questions, longest request 7,389 tokens) against the pinned `Cloudflare/clef-flash` BF16 reference (`17f0b0ad`; [bench/vs-bf16-heldout.json](bench/vs-bf16-heldout.json)) using the same `Clef-Flash-Q8_0.gguf` checkpoint at `--ubatch-size 8192` with 8 blocks on CPU (`11.54 GiB` peak; not rerun on the 4k full-GPU default or the published 12-block 8k companion):

| Suite | Questions | Same top | Agreement (95% Wilson) | Mean KL | Mean TV | Max TV |
|---|---:|---:|---:|---:|---:|---:|
| AG News | 500 | 499 | 99.800% (98.876–99.965%) | 0.000089 | 0.00192 | 0.08290 |
| BoolQ | 500 | 500 | 100.000% (99.238–100.000%) | 0.000607 | 0.00450 | 0.19131 |
| Home appliances | 1,590 | 1,589 | 99.937% (99.645–99.989%) | 0.000189 | 0.00185 | 0.14294 |
| API-Bank | 508 | 503 | 99.016% (97.717–99.579%) | 0.001728 | 0.01152 | 0.21915 |
| Typed Decisions | 2,000 | 1,976 | 98.800% (98.221–99.192%) | 0.000342 | 0.00804 | 0.07097 |
| GPQA Diamond | 196 | 188 | 95.918% (92.154–97.918%) | 0.001109 | 0.01518 | 0.10083 |
| **Overall** | **5,294** | **5,255** | **99.263% (98.995–99.461%)** | **0.000459** | **0.00587** | **0.21915** |

Low-margin flips (BF16 top-two margin ≤ 0.05): `31/164` (vs. `51/164` for SGLang FP8 and `59/164` for SGLang mixed NVFP4/FP8 on GB10). On API-Bank gold labels ([bench/api-bank-gold.json](bench/api-bank-gold.json)), `Q8_0` scores `472/508` (`92.91%`), equal to BF16's `472/508` (`470` both correct, `2` `Q8_0`-only correct, `2` BF16-only correct; `503/508` top-1 agreement).

## Notes

- **Discrete VRAM envelope (`--ubatch-size`).** `llama.cpp`'s Clef decision head allocates an `O(ubatch²)` F32 compute buffer (`19.55 GiB` / `20,018 MiB` at `16384`, `5.17 GiB` at `8192`, `1.52 GiB` at `4096`; [ubatch-vram-probe.json](../../comparisons/clef-flash-llamacpp-small-cards/bench/ubatch-vram-probe.json)). `deployment.yaml` defaults to `--ubatch-size 4096` so all 33/33 layers stay GPU-resident at **9.83 GiB** (`2.4×` faster than GB10 on short prompts, `+57%` higher C8 throughput). Use [deployment-8k.yaml](deployment-8k.yaml) when prompts exceed 4,096 tokens.
- **No parking.** Decision models start and stop (`residency: restart_only`); warm restart takes 3.30 s (4.93 s on `deployment-8k.yaml`).
- **Unauthenticated loopback surfaces.** As for every llama.cpp deployment, `keystone status deployment` notes that `llama-server`'s own routes answer without a key on its loopback listener; Keystone's endpoint still requires one.
