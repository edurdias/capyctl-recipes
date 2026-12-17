# Clef-Flash Q8_0 on llama.cpp (12 GiB discrete)

Measured through Keystone with shardiolabs-bench 0.3.1. Latency cells are the p50 or p95 of the runs at a point. The series are different models, so the tables give values only, no change against the first.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Clef-Flash Q8_0 12 GiB (4k, full GPU) | `clef-flash-q8-12gib` | 2026-12-11 | keystone=0.2.1, engine=llamacpp-1.1.1-dev+8b8662c, gpu=RTX-4090-Laptop-16GB, model_revision=c3d925454595d792d5333da8b35f3c09911f7568, gguf_sha256=25f801e2a27610b0ccc0cb1558d7eda3d7a304e34e2c4a04e3079357ff7d906e |
| Clef-Flash Q8_0 12 GiB (8k) | `clef-flash-q8-12gib-8k` | 2026-12-11 | keystone=0.2.1, engine=llamacpp-1.1.1-dev+8b8662c, gpu=RTX-4090-Laptop-16GB, model_revision=c3d925454595d792d5333da8b35f3c09911f7568, gguf_sha256=25f801e2a27610b0ccc0cb1558d7eda3d7a304e34e2c4a04e3079357ff7d906e |

## Scoreboard

The summary's scoreboard. Typed is Typed Decisions; ↓ marks columns where lower is better. Memory is the highest `--memory-cmd` sample during the run, GiB: here sampled directly on the `llama-server` engine process via `nvidia-smi` (process GPU VRAM, not host-wide memory).

| Series | Typed accuracy % | GPQA score % | Home score % | AG News accuracy % | BoolQ accuracy % | Typed ECE ↓ | Latency 1q 2k ms ↓ | Questions/s 1 stream 3q 2k | Memory process peak GiB ↓ |
|---|---|---|---|---|---|---|---|---|---|
| Clef-Flash Q8_0 12 GiB (4k, full GPU) | 70.6 | 52.0 | 95.5 | 89.6 | 89.6 | 0.012 | 437 | 6.46 | 9.83 |
| Clef-Flash Q8_0 12 GiB (8k) | – | – | – | – | – | – | 709 | 3.98 | 10.8 |

## Latency

One request at a time, client side: request sent to the whole answer read. Per question is the request's latency over the questions it answered (amortized, not the latency of one question).

### Latency p50 (ms, lower is better)

| Point | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 1 question, 200-token state | 84.7 | 361 |
| 1 question, 2k-token state | 437 | 709 |
| 1 question, 3.2k-token state | 735 | – |
| 1 question, 7.2k-token state | – | 2,344 |
| 3 questions, 200-token state | 115 | 392 |
| 3 questions, 2k-token state | 464 | 734 |
| 3 questions, 3.2k-token state | 804 | – |
| 3 questions, 7.2k-token state | – | 2,420 |
| 5 questions, 200-token state | 144 | 422 |
| 5 questions, 2k-token state | 506 | 783 |
| 5 questions, 3.2k-token state | 845 | – |
| 5 questions, 7.2k-token state | – | 2,447 |

### Latency p95 (ms, lower is better)

| Point | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 1 question, 200-token state | 87.6 | 379 |
| 1 question, 2k-token state | 450 | 721 |
| 1 question, 3.2k-token state | 786 | – |
| 1 question, 7.2k-token state | – | 2,400 |
| 3 questions, 200-token state | 120 | 399 |
| 3 questions, 2k-token state | 519 | 754 |
| 3 questions, 3.2k-token state | 828 | – |
| 3 questions, 7.2k-token state | – | 2,462 |
| 5 questions, 200-token state | 149 | 682 |
| 5 questions, 2k-token state | 525 | 806 |
| 5 questions, 3.2k-token state | 856 | – |
| 5 questions, 7.2k-token state | – | 2,567 |

### Per answered question, p50 (ms, lower is better)

| Point | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 1 question, 200-token state | 84.7 | 361 |
| 1 question, 2k-token state | 437 | 709 |
| 1 question, 3.2k-token state | 735 | – |
| 1 question, 7.2k-token state | – | 2,344 |
| 3 questions, 200-token state | 38.3 | 131 |
| 3 questions, 2k-token state | 155 | 245 |
| 3 questions, 3.2k-token state | 268 | – |
| 3 questions, 7.2k-token state | – | 807 |
| 5 questions, 200-token state | 28.9 | 84.4 |
| 5 questions, 2k-token state | 101 | 157 |
| 5 questions, 3.2k-token state | 169 | – |
| 5 questions, 7.2k-token state | – | 489 |

### Input tokens (tok)

| Point | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 1 question, 200-token state | 388 | 388 |
| 1 question, 2k-token state | 2,210 | 2,210 |
| 1 question, 3.2k-token state | 3,415 | – |
| 1 question, 7.2k-token state | – | 7,454 |
| 3 questions, 200-token state | 562 | 562 |
| 3 questions, 2k-token state | 2,362 | 2,362 |
| 3 questions, 3.2k-token state | 3,586 | – |
| 3 questions, 7.2k-token state | – | 7,632 |
| 5 questions, 200-token state | 734 | 734 |
| 5 questions, 2k-token state | 2,554 | 2,554 |
| 5 questions, 3.2k-token state | 3,764 | – |
| 5 questions, 7.2k-token state | – | 7,796 |

### Peak memory (GiB, lower is better)

| Point | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 1 question, 200-token state | 9.82 | 10.6 |
| 1 question, 2k-token state | 9.82 | 10.6 |
| 1 question, 3.2k-token state | 9.83 | – |
| 1 question, 7.2k-token state | – | 10.7 |
| 3 questions, 200-token state | 9.83 | 10.7 |
| 3 questions, 2k-token state | 9.83 | 10.7 |
| 3 questions, 3.2k-token state | 9.83 | – |
| 3 questions, 7.2k-token state | – | 10.7 |
| 5 questions, 200-token state | 9.83 | 10.7 |
| 5 questions, 2k-token state | 9.83 | 10.7 |
| 5 questions, 3.2k-token state | 9.83 | – |
| 5 questions, 7.2k-token state | – | 10.8 |

## Cache

50 requests with a new state each (cold prefix), then 50 repeats of one state after its first sight; 3 questions, 2k-token state.

| ms, lower is better | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| Cold p50 | 463 | 741 |
| Cold p95 | 476 | 765 |
| Repeated p50 | 466 | 745 |
| Repeated p95 | 474 | 761 |
| Repeated p50 / cold p50 | 1.01 | 1.00 |

## Throughput

Closed loop: N streams, each sending its next request when its last one returns, 100 requests per level; 3 questions and a 2k-token state each, every request its own state.

### Requests per second (requests/s, higher is better)

| Streams | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 1 | 2.15 | 1.33 |
| 2 | 2.16 | 1.34 |
| 4 | 2.14 | 1.34 |
| 8 | 2.14 | 1.35 |

### Answered questions per second (questions/s, higher is better)

| Streams | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 1 | 6.46 | 3.98 |
| 2 | 6.47 | 4.02 |
| 4 | 6.41 | 4.01 |
| 8 | 6.41 | 4.05 |

### Latency p50 (ms, lower is better)

| Streams | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 1 | 463 | 747 |
| 2 | 926 | 1,486 |
| 4 | 1,864 | 2,961 |
| 8 | 3,708 | 5,902 |

### Latency p95 (ms, lower is better)

| Streams | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 1 | 489 | 789 |
| 2 | 952 | 1,536 |
| 4 | 1,931 | 3,171 |
| 8 | 3,968 | 6,274 |

### Error rate (%, lower is better)

| Streams | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 1 | 0.0% | 0.0% |
| 2 | 0.0% | 0.0% |
| 4 | 0.0% | 0.0% |
| 8 | 0.0% | 0.0% |

### Peak memory (GiB, lower is better)

| Streams | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 1 | 9.83 | 10.8 |
| 2 | 9.83 | 10.8 |
| 4 | 9.83 | 10.8 |
| 8 | 9.83 | 10.8 |

## Typed Decisions

Every test case in one request (state and its five questions). Accuracy: the argmax of the answer's distribution against the gold's hard label; gold ties: right when tied for the gold's top. KL from gold and Brier against the soft gold distribution, Brier also against the one-hot hard label; Brier sums over the options. ECE: top label, 10 equal-width bins. Score MAE: |expected score − gold expected score| in rubric levels.

| Metric | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| Accuracy (%, higher is better) | 70.6% | – |
| Accuracy, gold ties (%, higher is better) | 71.2% | – |
| Accuracy, noul (%, higher is better) | 81.5% | – |
| Accuracy, choice (%, higher is better) | 71.2% | – |
| Accuracy, score (%, higher is better) | 62.0% | – |
| KL from gold (lower is better) | 0.209 | – |
| Brier, soft gold (lower is better) | 0.110 | – |
| Brier, hard label (lower is better) | 0.391 | – |
| ECE (lower is better) | 0.012 | – |
| ECE, gold ties (lower is better) | 0.013 | – |
| Score MAE (levels, lower is better) | 0.296 | – |
| Coverage (%, higher is better) | 100.0% | – |

### Typed Decisions accuracy by workflow (%, higher is better)

| Workflow | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| agent_trace_observability | 61.8% | – |
| customer_service | 76.2% | – |
| invoice_processing | 75.2% | – |
| security_incidents | 69.2% | – |

#### Reliability, Typed Decisions

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 0.0–0.1 | – | – |
| 0.1–0.2 | – | – |
| 0.2–0.3 | – | – |
| 0.3–0.4 | 37.1% at 36.8% (n 70) | – |
| 0.4–0.5 | 48.5% at 45.9% (n 262) | – |
| 0.5–0.6 | 52.9% at 54.9% (n 348) | – |
| 0.6–0.7 | 64.3% at 64.8% (n 314) | – |
| 0.7–0.8 | 76.5% at 75.0% (n 272) | – |
| 0.8–0.9 | 86.0% at 85.1% (n 364) | – |
| 0.9–1.0 | 95.1% at 94.8% (n 370) | – |

## Decision Index components

Each component scored as the decision-index kit scores it: accuracy of the answer's `choice` (API-Bank, GPQA Diamond) or case exact accuracy, every field of a request right (Home appliances), over the answered rows. Raw is the score times coverage (unanswered counts as wrong); skill is raw chance-corrected, (raw − chance) / (1 − chance), as on the board. These are single components, not a Decision Index.

### Score (%, higher is better)

| Component | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| GPQA Diamond | 52.0% | – |
| Home appliances | 95.5% | – |

### Coverage (%, higher is better)

| Component | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| GPQA Diamond | 100.0% | – |
| Home appliances | 100.0% | – |

### Skill, chance-corrected (%, higher is better)

| Component | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| GPQA Diamond | 36.1% | – |
| Home appliances | 95.5% | – |

## AG News and BoolQ

One question per request on a fixed sample. Brier, vector: mean over rows of the sum over classes of (p − y)²; Brier, binary (BoolQ): mean of (p(yes) − y)², half the two-class vector value. NLL: mean −ln p(true class), p clipped at 1e-09. ECE: top label, 10 equal-width bins.

### AG News

| Metric | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| Accuracy (%, higher is better) | 89.6% | – |
| Macro-F1 (%, higher is better) | 89.7% | – |
| Brier, vector (lower is better) | 0.166 | – |
| NLL (lower is better) | 0.344 | – |
| ECE (lower is better) | 0.039 | – |

#### Reliability, AG News

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 0.0–0.1 | – | – |
| 0.1–0.2 | – | – |
| 0.2–0.3 | – | – |
| 0.3–0.4 | – | – |
| 0.4–0.5 | 42.9% at 47.0% (n 7) | – |
| 0.5–0.6 | 14.3% at 54.5% (n 7) | – |
| 0.6–0.7 | 20.0% at 62.2% (n 5) | – |
| 0.7–0.8 | 81.2% at 75.3% (n 16) | – |
| 0.8–0.9 | 78.7% at 86.5% (n 47) | – |
| 0.9–1.0 | 94.0% at 96.4% (n 418) | – |

### BoolQ

| Metric | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| Accuracy (%, higher is better) | 89.6% | – |
| Macro-F1 (%, higher is better) | 89.2% | – |
| Brier, vector (lower is better) | 0.151 | – |
| Brier, binary (lower is better) | 0.075 | – |
| NLL (lower is better) | 0.266 | – |
| ECE (lower is better) | 0.032 | – |

#### Reliability, BoolQ

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef-Flash Q8_0 12 GiB (4k, full GPU) | Clef-Flash Q8_0 12 GiB (8k) |
|---|---|---|
| 0.0–0.1 | – | – |
| 0.1–0.2 | – | – |
| 0.2–0.3 | – | – |
| 0.3–0.4 | – | – |
| 0.4–0.5 | – | – |
| 0.5–0.6 | 22.2% at 56.5% (n 9) | – |
| 0.6–0.7 | 41.7% at 64.9% (n 12) | – |
| 0.7–0.8 | 45.0% at 75.1% (n 20) | – |
| 0.8–0.9 | 82.2% at 85.8% (n 45) | – |
| 0.9–1.0 | 95.4% at 96.0% (n 414) | – |

Pinned sets:

- AG News: `fancyzhx/ag_news` test at revision `eb185aade064a813bc0b7f42de02595523103ca4` (rows sha256 `edaf2c78a140e852…`), 500 of 7600 rows, seed 0; licence: see the dataset card
- BoolQ: `google/boolq` validation at revision `35b264d03638db9f4ce671b711558bf7ff0f80d5` (rows sha256 `c81b6520f1a51a8b…`), 500 of 3270 rows, seed 0; licence: CC BY-SA 3.0
- Typed Decisions: `LocalLLaMA/typed-decisions` test at revision `7189f46b02248bd2569df7325c9df8e3b24e90a7` (rows sha256 `ec99662b8129a775…`), 400 of 400 cases; licence: Apache-2.0
- GPQA Diamond: Decision Index catalog 25 (GPQA-Diamond), built from https://github.com/idavidrein/gpqa/raw/main/dataset.zip (sha256 `461ae7329f15a3e3…`) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `96e00f1248b6af1d…`), 196 of 196 scored rows; licence: CC BY 4.0; the authors ask that the questions not be published in plain text
- Home appliances: Decision Index catalog 9 (Home-Appliance), built from di_home_appliance.py (the kit's decision_index/suite/build/home_appliance.py) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `13862aa65d24c0ad…`), 88 of 88 scored rows; licence: MIT (generated by the kit's own code)

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
