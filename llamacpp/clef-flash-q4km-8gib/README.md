# Clef-Flash (Q4_K_M GGUF) on llama.cpp, 8 GiB discrete GPU

Measured through CapyCTL `0.2.1` on an RTX 4090 Laptop 16 GB discrete GPU. Serves all 33/33 layers of [`ggml-org/Clef-Flash-GGUF`](https://huggingface.co/ggml-org/Clef-Flash-GGUF) (`Clef-Flash-Q4_K_M.gguf`, 6.27 GiB) entirely on the GPU at **7.59 GiB** peak VRAM (measured on the engine process with `nvidia-smi` across the entire benchmark), answering one question about a 200-token text in **87.4 ms** p50 (**90.3 ms** p95) and sustaining **2.08 requests/s** (**6.23 questions/s**) at 8 concurrent clients with zero errors.

For **12 GiB** cards (`Q8_0` at 9.83 GiB full-GPU with **99.263%** held-out BF16 agreement, plus an 8,192-token companion at 11.54 GiB), see [12 GiB Q8_0](../clef-flash-q8-12gib/) and the [Clef-Flash small-card comparison](../../comparisons/clef-flash-llamacpp-small-cards/).

| | |
|---|---|
| Hardware | NVIDIA GeForce RTX 4090 Laptop GPU, 16 GB discrete (Ada SM89), 61 GiB RAM, x86_64 (another workload's engine, 2.5 GiB, was resident; engine-process peak measured directly at **7.59 GiB**) |
| System | Ubuntu 26.04.1, NVIDIA driver 620.70.10, CUDA 13.5 |
| Engine | llama.cpp `llama-server` `1.1.1-dev`, commit `8b8662c`, `-DGGML_CUDA=ON` |
| Model | [`ggml-org/Clef-Flash-GGUF`](https://huggingface.co/ggml-org/Clef-Flash-GGUF) at `c3d925454595d792d5333da8b35f3c09911f7568`, `Clef-Flash-Q4_K_M.gguf` (6.27 GiB, SHA-256 `eef2968c238a80d49d340430f22410ea3db9934ad1c6fdb233a503cbf9a9b54e`) |
| CapyCTL | `0.2.1` (`capyctl start standalone`; manifest also validated with `0.2.0-rc.2`) |
| Measured | 2026-12-11 |

## Run it

Decision models need CapyCTL 0.1.5 or later (`api: decisions`). The manifest pins the GGUF at the commit above, so the host downloads and verifies it into its model store on the first start:

```bash
capyctl engine add /home/me/llama.cpp/build/bin/llama-server --name llamacpp
capyctl deploy model --file deployment.yaml
capyctl start deployment clef-flash-q4km-8gib --wait
```

Ask it something:

```bash
KEY=$(sed -n 's/^api_key: //p' ~/.local/state/capyctl/identity/credentials)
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

## Measured through CapyCTL 0.2.1

| Number | Value |
|---|---|
| Ready time, cold / warm | 6.52 s / 2.80 s |
| Peak GPU memory (`llama-server`) | **7.59 GiB** (`7,724 MiB` idle → `7.586 GiB` peak under load; all 33/33 layers on GPU) against 8 GiB GPU and 2 GiB RAM reserved |
| Decisions/s, 1 / 2 / 4 / 8 users (3q, 2k state) | **1.90 / 2.06 / 2.07 / 2.08** (0.0% error rate) |
| Questions/s, 1 / 2 / 4 / 8 users (3q, 2k state) | **5.70 / 6.17 / 6.22 / 6.23** |
| Repeated text (3q, 2k state) | 484 ms p50 against 485 ms cold (prompt cache off for decision models) |
| AG News (500 test rows) | 89.6% accuracy, Brier 0.164, ECE 0.034 |
| BoolQ (500 validation rows) | 90.0% accuracy, Brier 0.076, ECE 0.027 |
| Typed Decisions (400 cases, 2,000 decisions) | 70.8% accuracy, KL from gold 0.208, ECE 0.010 |
| Decision Index components | GPQA Diamond 47.4%, Home appliances 97.7%; API-Bank 92.52% (470/508, measured separately at `--ubatch-size 8192`) |
| Held-out BF16 top-1 agreement (5,294 questions) | **97.677%** (`5,171/5,294`; 95% Wilson `97.235%–98.049%`), mean TV `0.01806`, max TV `0.53787`, mean KL `0.00409`, max probability-sum error `1.11e-15` |

> [!NOTE]
> `Q4_K_M` held-out BF16 top-1 agreement (**97.677%**) is below the 99% target, matching the published SGLang NVFP4 build (**97.696%**, `5,172/5,294`) within one question across the same 2,192-request / 5,294-question cohort ([raw summary](bench/vs-bf16-heldout.json)). Most flips occur on low-margin Typed Decisions and GPQA Diamond items (`ag_news` 99.40%, `home_appliances` 99.94%, `boolq` 98.80%, `api_bank` 97.64%, `typed_decisions` 96.10%, `gpqa_diamond` 88.27%). If your workload requires **≥99%** BF16 agreement, use the [12 GiB Q8_0 recipe](../clef-flash-q8-12gib/) (**99.263%**).

Latency, one request at a time, request sent to the whole answer read, p50 / p95 in ms (50 timed runs after 5 warm-ups, zero errors):

| Questions | 200-token state | 2k-token state | 3.2k-token state |
|---|---:|---:|---:|
| 1 | 87.4 / 90.3 | 455 / 461 | 760 / 815 |
| 3 | 119 / 125 | 482 / 490 | 831 / 860 |
| 5 | 147 / 150 | 524 / 542 | 876 / 887 |

Full `capyctl-bench 0.3.1` output: [bench/report.html](bench/report.html) · [bench/summary.md](bench/summary.md) · [bench/data.csv](bench/data.csv) · [bench/results.json](bench/results.json) · [bench/vs-bf16-heldout.json](bench/vs-bf16-heldout.json).

![Concurrency throughput](bench/charts/concurrency-requests_per_s.png)

## Notes

- **Discrete VRAM envelope (`--ubatch-size`).** `llama.cpp` evaluates a decision request in one physical batch and reserves an `O(ubatch²)` F32 attention compute buffer inside the Clef decision head (`~20.0 GiB` at `16384`, `~5.17 GiB` at `8192`, `~1.52 GiB` at `4096`, `~0.89 GiB` at `3072`). On a unified-memory GB10, `ubatch=16384` can reserve 20 GiB virtually and demand-page only what a request touches; on a discrete 8–16 GiB GPU, `cudaMalloc` fails immediately at `ubatch=16384`. Setting `--batch-size 4096 --ubatch-size 4096` keeps `Q4_K_M` 100% GPU-resident at **7.59 GiB** peak VRAM for inputs up to 4,096 tokens. On an 8 GiB desktop GPU with active display memory, lowering `--batch-size` and `--ubatch-size` to `3072` drops peak VRAM to **6.89 GiB** (`7,054 MiB`).
- **Held-out BF16 agreement method.** Because API-Bank requests reach up to 7,389 tokens, the full 2,192-request / 5,294-question BF16 agreement evaluation ran the exact same `Clef-Flash-Q4_K_M.gguf` checkpoint through CapyCTL with `--ubatch-size 8192` (`11.28 GiB` VRAM, 100% GPU-resident) against the pinned `Cloudflare/clef-flash` BF16 reference (`17f0b0ad`).
- **No parking.** Decision models start and stop (`residency: restart_only`); warm restart takes 2.80 s.
- **Unauthenticated loopback surfaces.** As for every llama.cpp deployment, `capyctl status deployment` notes that `llama-server`'s own routes answer without a key on its loopback listener; CapyCTL's endpoint still requires one.
