# Clef Q6_K (measured on 1× NVIDIA GB10; projected 32 GiB discrete fit) · llama.cpp 1.1.0

Measured through Keystone with shardiolabs-bench 0.3.1. Latency cells are the p50 or p95 of the runs at a point; percentages compare with Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10), differences of shares are percentage points.

| Series | Model | Measured | Meta |
|---|---|---|---|
| Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | `clef-q6k-32gib` | 2026-12-11 | keystone=0.2.3, engine=llamacpp-1.1.0+1715275, gpu=NVIDIA GB10 128GB (sized for 32 GiB), quant=Q6_K, kv_cache_dtype=q8_0, ubatch=10240, revision=9d3b28af7cfe8b3575e9f06ea42f12ed4ccf3f3c |

## Latency

One request at a time, client side: request sent to the whole answer read. Per question is the request's latency over the questions it answered (amortized, not the latency of one question).

### Latency p50 (ms, lower is better)

| Point | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 question, 200-token state | 491 |
| 1 question, 2k-token state | 2,578 |
| 1 question, 8k-token state | 12,985 |
| 3 questions, 200-token state | 758 |
| 3 questions, 2k-token state | 2,741 |
| 3 questions, 8k-token state | 13,239 |
| 5 questions, 200-token state | 860 |
| 5 questions, 2k-token state | 2,949 |
| 5 questions, 8k-token state | 13,543 |

### Latency p95 (ms, lower is better)

| Point | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 question, 200-token state | 560 |
| 1 question, 2k-token state | 2,611 |
| 1 question, 8k-token state | 13,132 |
| 3 questions, 200-token state | 767 |
| 3 questions, 2k-token state | 2,778 |
| 3 questions, 8k-token state | 13,428 |
| 5 questions, 200-token state | 868 |
| 5 questions, 2k-token state | 3,075 |
| 5 questions, 8k-token state | 13,627 |

### Per answered question, p50 (ms, lower is better)

| Point | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 question, 200-token state | 491 |
| 1 question, 2k-token state | 2,578 |
| 1 question, 8k-token state | 12,985 |
| 3 questions, 200-token state | 253 |
| 3 questions, 2k-token state | 914 |
| 3 questions, 8k-token state | 4,413 |
| 5 questions, 200-token state | 172 |
| 5 questions, 2k-token state | 590 |
| 5 questions, 8k-token state | 2,709 |

### Input tokens (tok)

| Point | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 question, 200-token state | 384 |
| 1 question, 2k-token state | 2,208 |
| 1 question, 8k-token state | 8,260 |
| 3 questions, 200-token state | 564 |
| 3 questions, 2k-token state | 2,379 |
| 3 questions, 8k-token state | 8,442 |
| 5 questions, 200-token state | 733 |
| 5 questions, 2k-token state | 2,538 |
| 5 questions, 8k-token state | 8,613 |

### Peak memory (GiB, lower is better)

| Point | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 question, 200-token state | 36.9 |
| 1 question, 2k-token state | 36.9 |
| 1 question, 8k-token state | 38.0 |
| 3 questions, 200-token state | 37.4 |
| 3 questions, 2k-token state | 37.2 |
| 3 questions, 8k-token state | 38.3 |
| 5 questions, 200-token state | 38.4 |
| 5 questions, 2k-token state | 37.4 |
| 5 questions, 8k-token state | 38.4 |

## Cache

20 requests with a new state each (cold prefix), then 20 repeats of one state after its first sight; 3 questions, 2k-token state.

| ms, lower is better | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| Cold p50 | 2,744 |
| Cold p95 | 2,777 |
| Repeated p50 | 2,866 |
| Repeated p95 | 2,878 |
| Repeated p50 / cold p50 | 1.04 |

## Throughput

Closed loop: N streams, each sending its next request when its last one returns, 40 requests per level; 3 questions and a 2k-token state each, every request its own state.

### Requests per second (requests/s, higher is better)

| Streams | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 0.365 |
| 2 | 0.365 |
| 4 | 0.360 |
| 8 | 0.363 |

### Answered questions per second (questions/s, higher is better)

| Streams | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 1.10 |
| 2 | 1.10 |
| 4 | 1.08 |
| 8 | 1.09 |

### Latency p50 (ms, lower is better)

| Streams | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 2,741 |
| 2 | 5,481 |
| 4 | 11,116 |
| 8 | 21,978 |

### Latency p95 (ms, lower is better)

| Streams | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 2,766 |
| 2 | 5,513 |
| 4 | 11,373 |
| 8 | 22,109 |

### Error rate (%, lower is better)

| Streams | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 0.0% |
| 2 | 0.0% |
| 4 | 0.0% |
| 8 | 0.0% |

### Peak memory (GiB, lower is better)

| Streams | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 1 | 37.1 |
| 2 | 37.1 |
| 4 | 37.3 |
| 8 | 37.1 |

## Typed Decisions

Every test case in one request (state and its five questions). Accuracy: the argmax of the answer's distribution against the gold's hard label; gold ties: right when tied for the gold's top. KL from gold and Brier against the soft gold distribution, Brier also against the one-hot hard label; Brier sums over the options. ECE: top label, 10 equal-width bins. Score MAE: |expected score − gold expected score| in rubric levels.

| Metric | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| Accuracy (%, higher is better) | 72.5% |
| Accuracy, gold ties (%, higher is better) | 73.0% |
| Accuracy, noul (%, higher is better) | 84.2% |
| Accuracy, choice (%, higher is better) | 65.2% |
| Accuracy, score (%, higher is better) | 69.1% |
| KL from gold (lower is better) | 0.190 |
| Brier, soft gold (lower is better) | 0.103 |
| Brier, hard label (lower is better) | 0.369 |
| ECE (lower is better) | 0.021 |
| ECE, gold ties (lower is better) | 0.027 |
| Score MAE (levels, lower is better) | 0.267 |
| Coverage (%, higher is better) | 100.0% |

### Typed Decisions accuracy by workflow (%, higher is better)

| Workflow | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| agent_trace_observability | 62.8% |
| customer_service | 74.2% |
| invoice_processing | 78.0% |
| security_incidents | 74.8% |

#### Reliability, Typed Decisions

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | – |
| 0.3–0.4 | 37.5% at 36.6% (n 48) |
| 0.4–0.5 | 50.5% at 46.0% (n 281) |
| 0.5–0.6 | 56.8% at 55.0% (n 377) |
| 0.6–0.7 | 70.2% at 65.0% (n 285) |
| 0.7–0.8 | 75.2% at 75.0% (n 307) |
| 0.8–0.9 | 85.8% at 84.9% (n 295) |
| 0.9–1.0 | 96.1% at 94.9% (n 407) |

## Decision Index components

Each component scored as the decision-index kit scores it: accuracy of the answer's `choice` (API-Bank, GPQA Diamond) or case exact accuracy, every field of a request right (Home appliances), over the answered rows. Raw is the score times coverage (unanswered counts as wrong); skill is raw chance-corrected, (raw − chance) / (1 − chance), as on the board. These are single components, not a Decision Index.

### Score (%, higher is better)

| Component | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| API-Bank | 91.5% |
| GPQA Diamond | 48.0% |
| Home appliances | 81.8% |

### Coverage (%, higher is better)

| Component | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| API-Bank | 100.0% |
| GPQA Diamond | 100.0% |
| Home appliances | 100.0% |

### Skill, chance-corrected (%, higher is better)

| Component | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| API-Bank | 91.4% |
| GPQA Diamond | 30.6% |
| Home appliances | 81.8% |

## AG News and BoolQ

One question per request on a fixed sample. Brier, vector: mean over rows of the sum over classes of (p − y)²; Brier, binary (BoolQ): mean of (p(yes) − y)², half the two-class vector value. NLL: mean −ln p(true class), p clipped at 1e-09. ECE: top label, 10 equal-width bins.

### AG News

| Metric | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| Accuracy (%, higher is better) | 90.0% |
| Macro-F1 (%, higher is better) | 90.1% |
| Brier, vector (lower is better) | 0.167 |
| NLL (lower is better) | 0.339 |
| ECE (lower is better) | 0.039 |

#### Reliability, AG News

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | – |
| 0.3–0.4 | 0.0% at 34.5% (n 1) |
| 0.4–0.5 | 60.0% at 48.2% (n 5) |
| 0.5–0.6 | 61.5% at 55.2% (n 13) |
| 0.6–0.7 | 70.0% at 65.0% (n 20) |
| 0.7–0.8 | 87.5% at 75.7% (n 24) |
| 0.8–0.9 | 75.0% at 86.0% (n 56) |
| 0.9–1.0 | 95.0% at 97.0% (n 381) |

### BoolQ

| Metric | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| Accuracy (%, higher is better) | 92.6% |
| Macro-F1 (%, higher is better) | 92.2% |
| Brier, vector (lower is better) | 0.123 |
| Brier, binary (lower is better) | 0.062 |
| NLL (lower is better) | 0.222 |
| ECE (lower is better) | 0.021 |

#### Reliability, BoolQ

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) |
|---|---|
| 0.0–0.1 | – |
| 0.1–0.2 | – |
| 0.2–0.3 | – |
| 0.3–0.4 | – |
| 0.4–0.5 | – |
| 0.5–0.6 | 66.7% at 55.1% (n 9) |
| 0.6–0.7 | 73.3% at 65.6% (n 15) |
| 0.7–0.8 | 66.7% at 74.7% (n 21) |
| 0.8–0.9 | 76.7% at 85.9% (n 30) |
| 0.9–1.0 | 96.2% at 97.2% (n 425) |

Pinned sets:

- AG News: `fancyzhx/ag_news` test at revision `eb185aade064a813bc0b7f42de02595523103ca4` (rows sha256 `edaf2c78a140e852…`), 500 of 7600 rows, seed 0; licence: see the dataset card
- BoolQ: `google/boolq` validation at revision `35b264d03638db9f4ce671b711558bf7ff0f80d5` (rows sha256 `c81b6520f1a51a8b…`), 500 of 3270 rows, seed 0; licence: CC BY-SA 3.0
- Typed Decisions: `LocalLLaMA/typed-decisions` test at revision `7189f46b02248bd2569df7325c9df8e3b24e90a7` (rows sha256 `ec99662b8129a775…`), 400 of 400 cases; licence: Apache-2.0
- API-Bank: Decision Index catalog 3 (API-Bank-tool-selection), built from `AlibabaResearch/DAMO-ConvAI` at `188835d4f9948563a6b9c8ac50cd0f3ae4021ed6` as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `33d2cdbe003f271f…`), 508 of 508 scored rows; licence: see api-bank/LICENSE in DAMO-ConvAI
- GPQA Diamond: Decision Index catalog 25 (GPQA-Diamond), built from https://github.com/idavidrein/gpqa/raw/main/dataset.zip (sha256 `461ae7329f15a3e3…`) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `96e00f1248b6af1d…`), 196 of 196 scored rows; licence: CC BY 4.0; the authors ask that the questions not be published in plain text
- Home appliances: Decision Index catalog 9 (Home-Appliance), built from di_home_appliance.py (the kit's decision_index/suite/build/home_appliance.py) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `13862aa65d24c0ad…`), 88 of 88 scored rows; licence: MIT (generated by the kit's own code)

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
