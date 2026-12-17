# Clef-Flash (Q4_K_M GGUF) on llama.cpp, 8 GiB discrete GPU

Measured through Keystone `0.2.1` on an RTX 4090 Laptop 16 GB discrete GPU. Sized to admit and run inside Keystone standalone's managed GPU limit on an 8 GiB discrete card (`total - max(1 GiB, 8%)`, ~`7,164 MiB` on an `8,188 MiB` driver-reported card; `resources: {gpu: 7100MiB, ram: 4GiB}`). Offloads 5 of 32 backbone blocks to host RAM (`--override-tensor "blk\\.[0-4]\\..*=CPU"`) so [`ggml-org/Clef-Flash-GGUF`](https://huggingface.co/ggml-org/Clef-Flash-GGUF) (`Clef-Flash-Q4_K_M.gguf`, 6.27 GiB) plus the `1.52 GiB` `--ubatch-size 4096` decision-head compute buffer peaks at **6.79 GiB** (`6,948 MiB`, measured on the engine process with `nvidia-smi` across the entire benchmark). Answers one question about a 200-token state in **171 ms** p50 (**176 ms** p95) and sustains **1.76–1.78 requests/s** (**5.28–5.33 questions/s**) across C1–C8 with zero errors.

For **12 GiB** cards (`Q8_0` at 9.83 GiB full-GPU with **99.263%** held-out BF16 agreement on the 8k cohort, plus an 8,192-token companion at 10.78 GiB), see [12 GiB Q8_0](../clef-flash-q8-12gib/) and the [Clef-Flash small-card comparison](../../comparisons/clef-flash-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB discrete (Ada SM89), 61 GiB RAM, x86_64 (another workload's engine, 2.5 GiB, was resident; engine-process peak measured directly at **6.79 GiB** / `6,948 MiB`, under the 7.0 GiB standalone managed limit of an 8 GiB card) |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`ggml-org/Clef-Flash-GGUF`](https://huggingface.co/ggml-org/Clef-Flash-GGUF) at `c3d925454595d792d5333da8b35f3c09911f7568`, `Clef-Flash-Q4_K_M.gguf` (6.27 GiB, SHA-256 `eef2968c238a80d49d340430f22410ea3db9934ad1c6fdb233a503cbf9a9b54e`) |
| Keystone | `0.2.1` (`keystone start standalone`; manifest also validated with `0.2.0-rc.2`) |
| Measured | 2026-12-11 |

## Run it

Decision models need Keystone 0.1.5 or later (`api: decisions`). The manifest pins the GGUF at the commit above, so the host downloads and verifies it into its model store on the first start:

```bash
keystone engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
keystone deploy model --file deployment.yaml
keystone start deployment clef-flash-q4km-8gib --wait
```

Ask it something:

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/keystone/identity/credentials)
curl -s http://127.0.0.1:8443/v1/systemone \
  -H @- -H 'Content-Type: application/json' \
  -d '{"model": "clef-flash-q4km-8gib", "state": "The ticket says: my card was charged twice for one order.", "questions": {"team": {"type": "choice", "instructions": "Which team should handle this ticket?", "criteria": {"billing": "charges, refunds, invoices", "shipping": "deliveries and tracking", "technical": "bugs and errors"}}, "urgent": {"type": "noul", "instructions": "Is the customer losing money right now?"}}}' \
  <<< "Authorization: Bearer $KEY" | python3 -m json.tool
```

Chat completions are refused with HTTP 400:

```text
{"code":"api_mismatch","message":"model clef-flash-q4km-8gib serves the decisions API, which /v1/chat/completions does not answer; send its requests to POST /v1/systemone"}
HTTP 400
```

## Measured through Keystone 0.2.1

| Number | Value |
|---|---|
| Warm start (CLI wall clock, off-record) | 2.79 s (`keystone start deployment clef-flash-q4km-8gib --wait`) |
| Peak GPU memory (`llama-server`) | **6.79 GiB** (`6,904 MiB` idle → `6,948 MiB` / `6.785 GiB` peak under load; 28/33 layers on GPU, 5 blocks on CPU) against `7100MiB` GPU and `4GiB` RAM reserved |
| Decisions/s, 1 / 2 / 4 / 8 users (3q, 2k state) | **1.76 / 1.76 / 1.78 / 1.77** (0.0% error rate) |
| Questions/s, 1 / 2 / 4 / 8 users (3q, 2k state) | **5.28 / 5.29 / 5.33 / 5.32** |
| Repeated text (3q, 2k state) | 568 ms p50 against 565 ms cold (prompt cache off for decision models) |
| AG News (500 test rows) | 89.4% accuracy, Brier 0.164, ECE 0.036 |
| BoolQ (500 validation rows) | 90.2% accuracy, Brier 0.075, ECE 0.025 |
| Typed Decisions (400 cases, 2,000 decisions) | 70.7% accuracy, KL from gold 0.208, ECE 0.013 |
| Decision Index components | GPQA Diamond 46.9%, Home appliances 97.7%; API-Bank 92.52% (`470/508`, evaluated in separate 8k run; [bench/api-bank-gold.json](bench/api-bank-gold.json)) |
| Held-out BF16 top-1 agreement (5,294 questions; 8k eval) | **97.677%** (`5,171/5,294`; 95% Wilson `97.235%–98.049%`), mean TV `0.01806`, max TV `0.53787`, mean KL `0.00409`, max probability-sum error `1.11e-15` ([bench/vs-bf16-heldout.json](bench/vs-bf16-heldout.json)) |

> [!NOTE]
> `Q4_K_M` held-out BF16 top-1 agreement (**97.677%**) is below the 99% target, matching the published SGLang NVFP4 build (**97.696%**, `5,172/5,294`) within one question across the same 2,192-request / 5,294-question cohort. Because API-Bank requests reach up to 7,389 tokens, the full held-out BF16 agreement and API-Bank gold evaluation ran the exact same `Clef-Flash-Q4_K_M.gguf` checkpoint through Keystone with `--ubatch-size 8192` (`11.28 GiB` full-GPU) against the pinned `Cloudflare/clef-flash` BF16 reference (`17f0b0ad`). Most flips occur on low-margin Typed Decisions and GPQA Diamond items (`ag_news` 99.40%, `home_appliances` 99.94%, `boolq` 98.80%, `api_bank` 97.64%, `typed_decisions` 96.10%, `gpqa_diamond` 88.27%). If your workload requires **≥99%** BF16 agreement, use the [12 GiB Q8_0 recipe](../clef-flash-q8-12gib/) (**99.263%**).

Latency, one request at a time, request sent to the whole answer read, p50 / p95 in ms (50 timed runs after 5 warm-ups, zero errors):

| Questions | 200-token state | 2k-token state | 3.2k-token state |
|---|---:|---:|---:|
| 1 | 171 / 176 | 537 / 546 | 840 / 860 |
| 3 | 204 / 216 | 565 / 586 | 911 / 938 |
| 5 | 233 / 243 | 609 / 630 | 963 / 977 |

Full `shardiolabs-bench 0.3.1` output: [bench/report.html](bench/report.html) · [bench/summary.md](bench/summary.md) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json) · [bench/vs-bf16-heldout.json](bench/vs-bf16-heldout.json) · [bench/api-bank-gold.json](bench/api-bank-gold.json).

![Concurrency throughput](bench/charts/concurrency-requests_per_s.png)

## Notes

- **Discrete VRAM envelope (`--ubatch-size`).** `llama.cpp` evaluates a decision request in one physical batch and reserves an `O(ubatch²)` F32 attention compute buffer inside the Clef decision head (`19.55 GiB` / `20,018 MiB` at `16384`, `5.17 GiB` at `8192`, `1.52 GiB` at `4096`, `0.89 GiB` at `3072`; full probe table in [ubatch-vram-probe.json](../../comparisons/clef-flash-llamacpp-small-cards/bench/ubatch-vram-probe.json)). On a unified-memory GB10, `ubatch=16384` reserves 19.55 GiB virtually and demand-pages only touched memory; on a discrete 8–16 GiB GPU, `cudaMalloc` fails immediately at `ubatch=16384`. Offloading 5 blocks (`blk\.[0-4]\..*=CPU`) at `--ubatch-size 4096` keeps peak VRAM at **6.79 GiB** (strictly under standalone's 7.0 GiB managed limit) while preserving full 4,096-token coverage (including all 88 Home appliances cases). If your prompts stay ≤3,072 tokens, removing `--override-tensor` and setting `--batch-size 3072 --ubatch-size 3072` runs 100% on GPU at **6.93 GiB** (`7,100 MiB`, also under 7.0 GiB) with ~42 ms direct / ~85 ms Keystone short latency.
- **No parking.** Decision models start and stop (`residency: restart_only`); warm restart takes ~2.8 s.
- **Unauthenticated loopback surfaces.** As for every llama.cpp deployment, `keystone status deployment` notes that `llama-server`'s own routes answer without a key on its loopback listener; Keystone's endpoint still requires one.
