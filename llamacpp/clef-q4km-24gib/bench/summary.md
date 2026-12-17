# Clef Q4_K_M (measured on 1× NVIDIA GB10 at ubatch=8192; projected 24 GiB discrete fit at ubatch=4096) · llama.cpp 1.1.0

Measured through Keystone with shardiolabs-bench 0.3.1. Latency cells are the p50 or p95 of the runs at a point; percentages compare with Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10), differences of shares are percentage points.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | `clef-q4km-24gib` | 2026-12-11 | keystone=0.2.3, engine=llamacpp-1.1.0+1715275, gpu=NVIDIA GB10 128GB (sized for 24 GiB), quant=Q4_K_M, kv_cache_dtype=q8_0, ubatch=8192, revision=415c1d23f2355fb087cfd4cdb2c04ff6422f4970 |

## Latency

One request at a time, client side: request sent to the whole answer read. Per question is the request's latency over the questions it answered (amortized, not the latency of one question).

### Latency p50 (ms, lower is better)

| Point | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 question, 200-token state | 399 |
| 1 question, 2k-token state | 2,149 |
| 1 question, 7k-token state | 10,954 |
| 3 questions, 200-token state | 630 |
| 3 questions, 2k-token state | 2,315 |
| 3 questions, 7k-token state | 11,156 |
| 5 questions, 200-token state | 703 |
| 5 questions, 2k-token state | 2,493 |
| 5 questions, 7k-token state | 11,415 |

### Latency p95 (ms, lower is better)

| Point | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 question, 200-token state | 459 |
| 1 question, 2k-token state | 2,190 |
| 1 question, 7k-token state | 11,143 |
| 3 questions, 200-token state | 639 |
| 3 questions, 2k-token state | 2,352 |
| 3 questions, 7k-token state | 11,407 |
| 5 questions, 200-token state | 713 |
| 5 questions, 2k-token state | 2,605 |
| 5 questions, 7k-token state | 11,589 |

### Per answered question, p50 (ms, lower is better)

| Point | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 question, 200-token state | 399 |
| 1 question, 2k-token state | 2,149 |
| 1 question, 7k-token state | 10,954 |
| 3 questions, 200-token state | 210 |
| 3 questions, 2k-token state | 772 |
| 3 questions, 7k-token state | 3,719 |
| 5 questions, 200-token state | 141 |
| 5 questions, 2k-token state | 499 |
| 5 questions, 7k-token state | 2,283 |

### Input tokens (tok)

| Point | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 question, 200-token state | 384 |
| 1 question, 2k-token state | 2,208 |
| 1 question, 7k-token state | 7,243 |
| 3 questions, 200-token state | 564 |
| 3 questions, 2k-token state | 2,379 |
| 3 questions, 7k-token state | 7,444 |
| 5 questions, 200-token state | 733 |
| 5 questions, 2k-token state | 2,538 |
| 5 questions, 7k-token state | 7,602 |

### Peak memory (GiB, lower is better)

| Point | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 question, 200-token state | 30.2 |
| 1 question, 2k-token state | 30.2 |
| 1 question, 7k-token state | 31.1 |
| 3 questions, 200-token state | 31.1 |
| 3 questions, 2k-token state | 30.5 |
| 3 questions, 7k-token state | 31.1 |
| 5 questions, 200-token state | 31.0 |
| 5 questions, 2k-token state | 30.5 |
| 5 questions, 7k-token state | 31.1 |

## Cache

20 requests with a new state each (cold prefix), then 20 repeats of one state after its first sight; 3 questions, 2k-token state.

| ms, lower is better | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| Cold p50 | 2,316 |
| Cold p95 | 2,380 |
| Repeated p50 | 2,428 |
| Repeated p95 | 2,430 |
| Repeated p50 / cold p50 | 1.05 |

## Throughput

Closed loop: N streams, each sending its next request when its last one returns, 40 requests per level; 3 questions and a 2k-token state each, every request its own state.

### Requests per second (requests/s, higher is better)

| Streams | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 0.434 |
| 2 | 0.434 |
| 4 | 0.432 |
| 8 | 0.431 |

### Answered questions per second (questions/s, higher is better)

| Streams | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 1.30 |
| 2 | 1.30 |
| 4 | 1.30 |
| 8 | 1.29 |

### Latency p50 (ms, lower is better)

| Streams | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 2,310 |
| 2 | 4,616 |
| 4 | 9,242 |
| 8 | 18,544 |

### Latency p95 (ms, lower is better)

| Streams | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 2,340 |
| 2 | 4,647 |
| 4 | 9,387 |
| 8 | 18,610 |

### Error rate (%, lower is better)

| Streams | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 0.0% |
| 2 | 0.0% |
| 4 | 0.0% |
| 8 | 0.0% |

### Peak memory (GiB, lower is better)

| Streams | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 30.4 |
| 2 | 30.4 |
| 4 | 30.4 |
| 8 | 30.4 |

## Typed Decisions

Every test case in one request (state and its five questions). Accuracy: the argmax of the answer's distribution against the gold's hard label; gold ties: right when tied for the gold's top. KL from gold and Brier against the soft gold distribution, Brier also against the one-hot hard label; Brier sums over the options. ECE: top label, 10 equal-width bins. Score MAE: |expected score − gold expected score| in rubric levels.

| Metric | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| Accuracy (%, higher is better) | 72.2% |
| Accuracy, gold ties (%, higher is better) | 72.8% |
| Accuracy, noul (%, higher is better) | 84.3% |
| Accuracy, choice (%, higher is better) | 64.3% |
| Accuracy, score (%, higher is better) | 68.9% |
| KL from gold (lower is better) | 0.193 |
| Brier, soft gold (lower is better) | 0.105 |
| Brier, hard label (lower is better) | 0.374 |
| ECE (lower is better) | 0.022 |
| ECE, gold ties (lower is better) | 0.028 |
| Score MAE (levels, lower is better) | 0.271 |
| Coverage (%, higher is better) | 100.0% |

### Typed Decisions accuracy by workflow (%, higher is better)

| Workflow | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| agent_trace_observability | 63.6% |
| customer_service | 73.4% |
| invoice_processing | 77.4% |
| security_incidents | 74.2% |

#### Reliability, Typed Decisions

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | 0.0% at 28.8% (n 3) |
| 0.3–0.4 | 39.6% at 37.1% (n 48) |
| 0.4–0.5 | 50.0% at 46.1% (n 252) |
| 0.5–0.6 | 56.6% at 54.9% (n 380) |
| 0.6–0.7 | 66.9% at 64.8% (n 317) |
| 0.7–0.8 | 78.7% at 75.0% (n 310) |
| 0.8–0.9 | 83.9% at 85.0% (n 286) |
| 0.9–1.0 | 95.8% at 94.8% (n 404) |

## Decision Index components

Each component scored as the decision-index kit scores it: accuracy of the answer's `choice` (API-Bank, GPQA Diamond) or case exact accuracy, every field of a request right (Home appliances), over the answered rows. Raw is the score times coverage (unanswered counts as wrong); skill is raw chance-corrected, (raw − chance) / (1 − chance), as on the board. These are single components, not a Decision Index.

### Score (%, higher is better)

| Component | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| API-Bank | 91.7% |
| GPQA Diamond | 49.0% |
| Home appliances | 80.7% |

### Coverage (%, higher is better)

| Component | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| API-Bank | 100.0% |
| GPQA Diamond | 100.0% |
| Home appliances | 100.0% |

### Skill, chance-corrected (%, higher is better)

| Component | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| API-Bank | 91.6% |
| GPQA Diamond | 32.0% |
| Home appliances | 80.7% |

## AG News and BoolQ

One question per request on a fixed sample. Brier, vector: mean over rows of the sum over classes of (p − y)²; Brier, binary (BoolQ): mean of (p(yes) − y)², half the two-class vector value. NLL: mean −ln p(true class), p clipped at 1e-09. ECE: top label, 10 equal-width bins.

### AG News

| Metric | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| Accuracy (%, higher is better) | 90.0% |
| Macro-F1 (%, higher is better) | 90.1% |
| Brier, vector (lower is better) | 0.168 |
| NLL (lower is better) | 0.340 |
| ECE (lower is better) | 0.036 |

#### Reliability, AG News

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | – |
| 0.3–0.4 | 0.0% at 38.7% (n 1) |
| 0.4–0.5 | 80.0% at 47.1% (n 5) |
| 0.5–0.6 | 50.0% at 56.4% (n 14) |
| 0.6–0.7 | 78.9% at 64.9% (n 19) |
| 0.7–0.8 | 77.8% at 76.3% (n 27) |
| 0.8–0.9 | 77.2% at 86.2% (n 57) |
| 0.9–1.0 | 95.2% at 97.1% (n 377) |

### BoolQ

| Metric | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| Accuracy (%, higher is better) | 92.8% |
| Macro-F1 (%, higher is better) | 92.4% |
| Brier, vector (lower is better) | 0.119 |
| Brier, binary (lower is better) | 0.059 |
| NLL (lower is better) | 0.218 |
| ECE (lower is better) | 0.019 |

#### Reliability, BoolQ

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | – |
| 0.3–0.4 | – |
| 0.4–0.5 | – |
| 0.5–0.6 | 50.0% at 56.1% (n 6) |
| 0.6–0.7 | 77.8% at 66.6% (n 9) |
| 0.7–0.8 | 75.0% at 74.8% (n 28) |
| 0.8–0.9 | 79.4% at 86.2% (n 34) |
| 0.9–1.0 | 96.0% at 97.3% (n 423) |

Pinned sets:

- AG News: `fancyzhx/ag_news` test at revision `eb185aade064a813bc0b7f42de02595523103ca4` (rows sha256 `edaf2c78a140e852…`), 500 of 7600 rows, seed 0; licence: see the dataset card
- BoolQ: `google/boolq` validation at revision `35b264d03638db9f4ce671b711558bf7ff0f80d5` (rows sha256 `c81b6520f1a51a8b…`), 500 of 3270 rows, seed 0; licence: CC BY-SA 3.0
- Typed Decisions: `LocalLLaMA/typed-decisions` test at revision `7189f46b02248bd2569df7325c9df8e3b24e90a7` (rows sha256 `ec99662b8129a775…`), 400 of 400 cases; licence: Apache-2.0
- API-Bank: Decision Index catalog 3 (API-Bank-tool-selection), built from `AlibabaResearch/DAMO-ConvAI` at `188835d4f9948563a6b9c8ac50cd0f3ae4021ed6` as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `33d2cdbe003f271f…`), 508 of 508 scored rows; licence: see api-bank/LICENSE in DAMO-ConvAI
- GPQA Diamond: Decision Index catalog 25 (GPQA-Diamond), built from https://github.com/idavidrein/gpqa/raw/main/dataset.zip (sha256 `461ae7329f15a3e3…`) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `96e00f1248b6af1d…`), 196 of 196 scored rows; licence: CC BY 4.0; the authors ask that the questions not be published in plain text
- Home appliances: Decision Index catalog 9 (Home-Appliance), built from di_home_appliance.py (the kit's decision_index/suite/build/home_appliance.py) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `13862aa65d24c0ad…`), 88 of 88 scored rows; licence: MIT (generated by the kit's own code)

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
