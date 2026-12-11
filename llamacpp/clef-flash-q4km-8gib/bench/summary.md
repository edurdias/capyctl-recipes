# Clef-Flash Q4_K_M on llama.cpp (8 GiB discrete)

Measured through CapyCTL with capyctl-bench 0.3.1. Latency cells are the p50 or p95 of the runs at a point; percentages compare with Clef-Flash Q4_K_M 8 GiB (4k, full GPU), differences of shares are percentage points.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Clef-Flash Q4_K_M 8 GiB (4k, full GPU) | `clef-flash-q4km-8gib` | 2026-12-11 | capyctl=0.2.1, engine=llamacpp-1.1.1-dev+8b8662c, gpu=RTX-4090-Laptop-16GB, model_revision=c3d925454595d792d5333da8b35f3c09911f7568, gguf_sha256=eef2968c238a80d49d340430f22410ea3db9934ad1c6fdb233a503cbf9a9b54e |

## Latency

One request at a time, client side: request sent to the whole answer read. Per question is the request's latency over the questions it answered (amortized, not the latency of one question).

### Latency p50 (ms, lower is better)

| Point | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 1 question, 200-token state | 87.4 |
| 1 question, 2k-token state | 455 |
| 1 question, 3.2k-token state | 760 |
| 3 questions, 200-token state | 119 |
| 3 questions, 2k-token state | 482 |
| 3 questions, 3.2k-token state | 831 |
| 5 questions, 200-token state | 147 |
| 5 questions, 2k-token state | 524 |
| 5 questions, 3.2k-token state | 876 |

### Latency p95 (ms, lower is better)

| Point | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 1 question, 200-token state | 90.3 |
| 1 question, 2k-token state | 461 |
| 1 question, 3.2k-token state | 815 |
| 3 questions, 200-token state | 125 |
| 3 questions, 2k-token state | 490 |
| 3 questions, 3.2k-token state | 860 |
| 5 questions, 200-token state | 150 |
| 5 questions, 2k-token state | 542 |
| 5 questions, 3.2k-token state | 887 |

### Per answered question, p50 (ms, lower is better)

| Point | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 1 question, 200-token state | 87.4 |
| 1 question, 2k-token state | 455 |
| 1 question, 3.2k-token state | 760 |
| 3 questions, 200-token state | 39.7 |
| 3 questions, 2k-token state | 161 |
| 3 questions, 3.2k-token state | 277 |
| 5 questions, 200-token state | 29.4 |
| 5 questions, 2k-token state | 105 |
| 5 questions, 3.2k-token state | 175 |

### Input tokens (tok)

| Point | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 1 question, 200-token state | 388 |
| 1 question, 2k-token state | 2,210 |
| 1 question, 3.2k-token state | 3,415 |
| 3 questions, 200-token state | 562 |
| 3 questions, 2k-token state | 2,362 |
| 3 questions, 3.2k-token state | 3,586 |
| 5 questions, 200-token state | 734 |
| 5 questions, 2k-token state | 2,554 |
| 5 questions, 3.2k-token state | 3,764 |

### Peak memory (GiB, lower is better)

| Point | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 1 question, 200-token state | 7.57 |
| 1 question, 2k-token state | 7.57 |
| 1 question, 3.2k-token state | 7.58 |
| 3 questions, 200-token state | 7.58 |
| 3 questions, 2k-token state | 7.58 |
| 3 questions, 3.2k-token state | 7.58 |
| 5 questions, 200-token state | 7.58 |
| 5 questions, 2k-token state | 7.58 |
| 5 questions, 3.2k-token state | 7.58 |

## Cache

50 requests with a new state each (cold prefix), then 50 repeats of one state after its first sight; 3 questions, 2k-token state.

| ms, lower is better | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| Cold p50 | 485 |
| Cold p95 | 541 |
| Repeated p50 | 484 |
| Repeated p95 | 489 |
| Repeated p50 / cold p50 | 0.997 |

## Throughput

Closed loop: N streams, each sending its next request when its last one returns, 100 requests per level; 3 questions and a 2k-token state each, every request its own state.

### Requests per second (requests/s, higher is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 1 | 1.90 |
| 2 | 2.06 |
| 4 | 2.07 |
| 8 | 2.08 |

### Answered questions per second (questions/s, higher is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 1 | 5.70 |
| 2 | 6.17 |
| 4 | 6.22 |
| 8 | 6.23 |

### Latency p50 (ms, lower is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 1 | 503 |
| 2 | 969 |
| 4 | 1,925 |
| 8 | 3,851 |

### Latency p95 (ms, lower is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 1 | 625 |
| 2 | 1,004 |
| 4 | 1,964 |
| 8 | 3,892 |

### Error rate (%, lower is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 1 | 0.0% |
| 2 | 0.0% |
| 4 | 0.0% |
| 8 | 0.0% |

### Peak memory (GiB, lower is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 1 | 7.58 |
| 2 | 7.58 |
| 4 | 7.58 |
| 8 | 7.58 |

## Typed Decisions

Every test case in one request (state and its five questions). Accuracy: the argmax of the answer's distribution against the gold's hard label; gold ties: right when tied for the gold's top. KL from gold and Brier against the soft gold distribution, Brier also against the one-hot hard label; Brier sums over the options. ECE: top label, 10 equal-width bins. Score MAE: |expected score − gold expected score| in rubric levels.

| Metric | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| Accuracy (%, higher is better) | 70.8% |
| Accuracy, gold ties (%, higher is better) | 71.5% |
| Accuracy, noul (%, higher is better) | 81.2% |
| Accuracy, choice (%, higher is better) | 70.7% |
| Accuracy, score (%, higher is better) | 63.1% |
| KL from gold (lower is better) | 0.208 |
| Brier, soft gold (lower is better) | 0.109 |
| Brier, hard label (lower is better) | 0.391 |
| ECE (lower is better) | 0.010 |
| ECE, gold ties (lower is better) | 0.015 |
| Score MAE (levels, lower is better) | 0.291 |
| Coverage (%, higher is better) | 100.0% |

### Typed Decisions accuracy by workflow (%, higher is better)

| Workflow | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| agent_trace_observability | 64.4% |
| customer_service | 74.8% |
| invoice_processing | 74.4% |
| security_incidents | 69.6% |

#### Reliability, Typed Decisions

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | 0.0% at 29.5% (n 1) |
| 0.3–0.4 | 36.9% at 37.0% (n 65) |
| 0.4–0.5 | 48.0% at 45.6% (n 269) |
| 0.5–0.6 | 55.6% at 54.8% (n 356) |
| 0.6–0.7 | 65.2% at 64.8% (n 322) |
| 0.7–0.8 | 76.7% at 75.3% (n 266) |
| 0.8–0.9 | 85.1% at 85.4% (n 368) |
| 0.9–1.0 | 95.8% at 94.7% (n 353) |

## Decision Index components

Each component scored as the decision-index kit scores it: accuracy of the answer's `choice` (API-Bank, GPQA Diamond) or case exact accuracy, every field of a request right (Home appliances), over the answered rows. Raw is the score times coverage (unanswered counts as wrong); skill is raw chance-corrected, (raw − chance) / (1 − chance), as on the board. These are single components, not a Decision Index.

### Score (%, higher is better)

| Component | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| GPQA Diamond | 47.4% |
| Home appliances | 97.7% |

### Coverage (%, higher is better)

| Component | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| GPQA Diamond | 100.0% |
| Home appliances | 100.0% |

### Skill, chance-corrected (%, higher is better)

| Component | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| GPQA Diamond | 29.9% |
| Home appliances | 97.7% |

## AG News and BoolQ

One question per request on a fixed sample. Brier, vector: mean over rows of the sum over classes of (p − y)²; Brier, binary (BoolQ): mean of (p(yes) − y)², half the two-class vector value. NLL: mean −ln p(true class), p clipped at 1e-09. ECE: top label, 10 equal-width bins.

### AG News

| Metric | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| Accuracy (%, higher is better) | 89.6% |
| Macro-F1 (%, higher is better) | 89.7% |
| Brier, vector (lower is better) | 0.164 |
| NLL (lower is better) | 0.339 |
| ECE (lower is better) | 0.034 |

#### Reliability, AG News

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | – |
| 0.3–0.4 | – |
| 0.4–0.5 | 16.7% at 47.6% (n 6) |
| 0.5–0.6 | 42.9% at 53.9% (n 7) |
| 0.6–0.7 | 40.0% at 64.1% (n 10) |
| 0.7–0.8 | 72.7% at 75.3% (n 11) |
| 0.8–0.9 | 79.2% at 86.3% (n 48) |
| 0.9–1.0 | 94.3% at 96.3% (n 418) |

### BoolQ

| Metric | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| Accuracy (%, higher is better) | 90.0% |
| Macro-F1 (%, higher is better) | 89.6% |
| Brier, vector (lower is better) | 0.152 |
| Brier, binary (lower is better) | 0.076 |
| NLL (lower is better) | 0.269 |
| ECE (lower is better) | 0.027 |

#### Reliability, BoolQ

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef-Flash Q4_K_M 8 GiB (4k, full GPU) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | – |
| 0.3–0.4 | – |
| 0.4–0.5 | – |
| 0.5–0.6 | 44.4% at 54.9% (n 9) |
| 0.6–0.7 | 53.8% at 65.2% (n 13) |
| 0.7–0.8 | 35.7% at 74.2% (n 14) |
| 0.8–0.9 | 83.3% at 85.7% (n 54) |
| 0.9–1.0 | 94.9% at 96.0% (n 410) |

Pinned sets:

- AG News: `fancyzhx/ag_news` test at revision `eb185aade064a813bc0b7f42de02595523103ca4` (rows sha256 `edaf2c78a140e852…`), 500 of 7600 rows, seed 0; licence: see the dataset card
- BoolQ: `google/boolq` validation at revision `35b264d03638db9f4ce671b711558bf7ff0f80d5` (rows sha256 `c81b6520f1a51a8b…`), 500 of 3270 rows, seed 0; licence: CC BY-SA 3.0
- Typed Decisions: `LocalLLaMA/typed-decisions` test at revision `7189f46b02248bd2569df7325c9df8e3b24e90a7` (rows sha256 `ec99662b8129a775…`), 400 of 400 cases; licence: Apache-2.0
- GPQA Diamond: Decision Index catalog 25 (GPQA-Diamond), built from https://github.com/idavidrein/gpqa/raw/main/dataset.zip (sha256 `461ae7329f15a3e3…`) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `96e00f1248b6af1d…`), 196 of 196 scored rows; licence: CC BY 4.0; the authors ask that the questions not be published in plain text
- Home appliances: Decision Index catalog 9 (Home-Appliance), built from di_home_appliance.py (the kit's decision_index/suite/build/home_appliance.py) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `13862aa65d24c0ad…`), 88 of 88 scored rows; licence: MIT (generated by the kit's own code)

Produced by `capyctl-bench report`; settings and per-run spread are in report.html.
