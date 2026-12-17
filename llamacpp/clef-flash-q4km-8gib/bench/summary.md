# Clef-Flash Q4_K_M on llama.cpp (8 GiB discrete)

Measured through Keystone with shardiolabs-bench 0.3.1. Latency cells are the p50 or p95 of the runs at a point; percentages compare with Clef-Flash Q4_K_M 8 GiB (4k), differences of shares are percentage points.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Clef-Flash Q4_K_M 8 GiB (4k) | `clef-flash-q4km-8gib` | 2026-12-11 | keystone=0.2.1, engine=llamacpp-1.1.1-dev+8b8662c, gpu=RTX-4090-Laptop-16GB, model_revision=c3d925454595d792d5333da8b35f3c09911f7568, gguf_sha256=eef2968c238a80d49d340430f22410ea3db9934ad1c6fdb233a503cbf9a9b54e |

## Latency

One request at a time, client side: request sent to the whole answer read. Per question is the request's latency over the questions it answered (amortized, not the latency of one question).

### Latency p50 (ms, lower is better)

| Point | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 1 question, 200-token state | 171 |
| 1 question, 2k-token state | 537 |
| 1 question, 3.2k-token state | 840 |
| 3 questions, 200-token state | 204 |
| 3 questions, 2k-token state | 565 |
| 3 questions, 3.2k-token state | 911 |
| 5 questions, 200-token state | 233 |
| 5 questions, 2k-token state | 609 |
| 5 questions, 3.2k-token state | 963 |

### Latency p95 (ms, lower is better)

| Point | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 1 question, 200-token state | 176 |
| 1 question, 2k-token state | 546 |
| 1 question, 3.2k-token state | 860 |
| 3 questions, 200-token state | 216 |
| 3 questions, 2k-token state | 586 |
| 3 questions, 3.2k-token state | 938 |
| 5 questions, 200-token state | 243 |
| 5 questions, 2k-token state | 630 |
| 5 questions, 3.2k-token state | 977 |

### Per answered question, p50 (ms, lower is better)

| Point | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 1 question, 200-token state | 171 |
| 1 question, 2k-token state | 537 |
| 1 question, 3.2k-token state | 840 |
| 3 questions, 200-token state | 67.9 |
| 3 questions, 2k-token state | 188 |
| 3 questions, 3.2k-token state | 304 |
| 5 questions, 200-token state | 46.6 |
| 5 questions, 2k-token state | 122 |
| 5 questions, 3.2k-token state | 193 |

### Input tokens (tok)

| Point | Clef-Flash Q4_K_M 8 GiB (4k) |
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

| Point | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 1 question, 200-token state | 6.77 |
| 1 question, 2k-token state | 6.77 |
| 1 question, 3.2k-token state | 6.78 |
| 3 questions, 200-token state | 6.78 |
| 3 questions, 2k-token state | 6.78 |
| 3 questions, 3.2k-token state | 6.78 |
| 5 questions, 200-token state | 6.78 |
| 5 questions, 2k-token state | 6.78 |
| 5 questions, 3.2k-token state | 6.78 |

## Cache

50 requests with a new state each (cold prefix), then 50 repeats of one state after its first sight; 3 questions, 2k-token state.

| ms, lower is better | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| Cold p50 | 565 |
| Cold p95 | 577 |
| Repeated p50 | 568 |
| Repeated p95 | 572 |
| Repeated p50 / cold p50 | 1.01 |

## Throughput

Closed loop: N streams, each sending its next request when its last one returns, 100 requests per level; 3 questions and a 2k-token state each, every request its own state.

### Requests per second (requests/s, higher is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 1 | 1.76 |
| 2 | 1.76 |
| 4 | 1.78 |
| 8 | 1.77 |

### Answered questions per second (questions/s, higher is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 1 | 5.28 |
| 2 | 5.29 |
| 4 | 5.33 |
| 8 | 5.32 |

### Latency p50 (ms, lower is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 1 | 565 |
| 2 | 1,131 |
| 4 | 2,249 |
| 8 | 4,504 |

### Latency p95 (ms, lower is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 1 | 597 |
| 2 | 1,164 |
| 4 | 2,285 |
| 8 | 4,542 |

### Error rate (%, lower is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 1 | 0.0% |
| 2 | 0.0% |
| 4 | 0.0% |
| 8 | 0.0% |

### Peak memory (GiB, lower is better)

| Streams | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 1 | 6.78 |
| 2 | 6.78 |
| 4 | 6.78 |
| 8 | 6.78 |

## Typed Decisions

Every test case in one request (state and its five questions). Accuracy: the argmax of the answer's distribution against the gold's hard label; gold ties: right when tied for the gold's top. KL from gold and Brier against the soft gold distribution, Brier also against the one-hot hard label; Brier sums over the options. ECE: top label, 10 equal-width bins. Score MAE: |expected score − gold expected score| in rubric levels.

| Metric | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| Accuracy (%, higher is better) | 70.7% |
| Accuracy, gold ties (%, higher is better) | 71.2% |
| Accuracy, noul (%, higher is better) | 80.8% |
| Accuracy, choice (%, higher is better) | 70.7% |
| Accuracy, score (%, higher is better) | 63.0% |
| KL from gold (lower is better) | 0.208 |
| Brier, soft gold (lower is better) | 0.109 |
| Brier, hard label (lower is better) | 0.391 |
| ECE (lower is better) | 0.013 |
| ECE, gold ties (lower is better) | 0.015 |
| Score MAE (levels, lower is better) | 0.291 |
| Coverage (%, higher is better) | 100.0% |

### Typed Decisions accuracy by workflow (%, higher is better)

| Workflow | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| agent_trace_observability | 63.8% |
| customer_service | 74.6% |
| invoice_processing | 74.8% |
| security_incidents | 69.4% |

#### Reliability, Typed Decisions

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | 0.0% at 29.5% (n 1) |
| 0.3–0.4 | 35.5% at 36.9% (n 62) |
| 0.4–0.5 | 48.9% at 45.5% (n 266) |
| 0.5–0.6 | 53.9% at 54.7% (n 360) |
| 0.6–0.7 | 65.2% at 64.7% (n 319) |
| 0.7–0.8 | 76.8% at 75.2% (n 271) |
| 0.8–0.9 | 84.7% at 85.4% (n 365) |
| 0.9–1.0 | 96.1% at 94.7% (n 356) |

## Decision Index components

Each component scored as the decision-index kit scores it: accuracy of the answer's `choice` (API-Bank, GPQA Diamond) or case exact accuracy, every field of a request right (Home appliances), over the answered rows. Raw is the score times coverage (unanswered counts as wrong); skill is raw chance-corrected, (raw − chance) / (1 − chance), as on the board. These are single components, not a Decision Index.

### Score (%, higher is better)

| Component | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| GPQA Diamond | 46.9% |
| Home appliances | 97.7% |

### Coverage (%, higher is better)

| Component | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| GPQA Diamond | 100.0% |
| Home appliances | 100.0% |

### Skill, chance-corrected (%, higher is better)

| Component | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| GPQA Diamond | 29.3% |
| Home appliances | 97.7% |

## AG News and BoolQ

One question per request on a fixed sample. Brier, vector: mean over rows of the sum over classes of (p − y)²; Brier, binary (BoolQ): mean of (p(yes) − y)², half the two-class vector value. NLL: mean −ln p(true class), p clipped at 1e-09. ECE: top label, 10 equal-width bins.

### AG News

| Metric | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| Accuracy (%, higher is better) | 89.4% |
| Macro-F1 (%, higher is better) | 89.5% |
| Brier, vector (lower is better) | 0.164 |
| NLL (lower is better) | 0.339 |
| ECE (lower is better) | 0.036 |

#### Reliability, AG News

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | – |
| 0.3–0.4 | – |
| 0.4–0.5 | 0.0% at 46.8% (n 4) |
| 0.5–0.6 | 30.0% at 53.9% (n 10) |
| 0.6–0.7 | 37.5% at 64.0% (n 8) |
| 0.7–0.8 | 75.0% at 75.0% (n 12) |
| 0.8–0.9 | 79.2% at 86.4% (n 48) |
| 0.9–1.0 | 94.3% at 96.3% (n 418) |

### BoolQ

| Metric | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| Accuracy (%, higher is better) | 90.2% |
| Macro-F1 (%, higher is better) | 89.8% |
| Brier, vector (lower is better) | 0.151 |
| Brier, binary (lower is better) | 0.075 |
| NLL (lower is better) | 0.268 |
| ECE (lower is better) | 0.025 |

#### Reliability, BoolQ

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef-Flash Q4_K_M 8 GiB (4k) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | – |
| 0.3–0.4 | – |
| 0.4–0.5 | – |
| 0.5–0.6 | 44.4% at 54.8% (n 9) |
| 0.6–0.7 | 53.3% at 66.3% (n 15) |
| 0.7–0.8 | 46.2% at 75.0% (n 13) |
| 0.8–0.9 | 84.3% at 85.6% (n 51) |
| 0.9–1.0 | 94.7% at 96.0% (n 412) |

Pinned sets:

- AG News: `fancyzhx/ag_news` test at revision `eb185aade064a813bc0b7f42de02595523103ca4` (rows sha256 `edaf2c78a140e852…`), 500 of 7600 rows, seed 0; licence: see the dataset card
- BoolQ: `google/boolq` validation at revision `35b264d03638db9f4ce671b711558bf7ff0f80d5` (rows sha256 `c81b6520f1a51a8b…`), 500 of 3270 rows, seed 0; licence: CC BY-SA 3.0
- Typed Decisions: `LocalLLaMA/typed-decisions` test at revision `7189f46b02248bd2569df7325c9df8e3b24e90a7` (rows sha256 `ec99662b8129a775…`), 400 of 400 cases; licence: Apache-2.0
- GPQA Diamond: Decision Index catalog 25 (GPQA-Diamond), built from https://github.com/idavidrein/gpqa/raw/main/dataset.zip (sha256 `461ae7329f15a3e3…`) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `96e00f1248b6af1d…`), 196 of 196 scored rows; licence: CC BY 4.0; the authors ask that the questions not be published in plain text
- Home appliances: Decision Index catalog 9 (Home-Appliance), built from di_home_appliance.py (the kit's decision_index/suite/build/home_appliance.py) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `13862aa65d24c0ad…`), 88 of 88 scored rows; licence: MIT (generated by the kit's own code)

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
