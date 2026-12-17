# Clef 27B quantization ladder (measured on 1× NVIDIA GB10; projected 24–32 GiB discrete fits)

Measured through Keystone with shardiolabs-bench 0.3.1. Latency cells are the p50 or p95 of the runs at a point. The series are different models, so the tables give values only, no change against the first.

| Series | Model | Measured | Meta |
|---|---|---|---|
| clef-lc | `clef-lc` | 2026-10-18 | keystone=main-075023d7, engine=llama.cpp-0.7.0+620d222, gpu=GB10, ready_s=91 |
| Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | `clef-q4km-24gib` | 2026-12-11 | keystone=0.2.3, engine=llamacpp-1.1.0+1715275, gpu=NVIDIA GB10 128GB (sized for 24 GiB), quant=Q4_K_M, kv_cache_dtype=q8_0, ubatch=8192, revision=415c1d23f2355fb087cfd4cdb2c04ff6422f4970 |
| Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | `clef-q6k-32gib` | 2026-12-11 | keystone=0.2.3, engine=llamacpp-1.1.0+1715275, gpu=NVIDIA GB10 128GB (sized for 32 GiB), quant=Q6_K, kv_cache_dtype=q8_0, ubatch=10240, revision=9d3b28af7cfe8b3575e9f06ea42f12ed4ccf3f3c |
| clef-sgl | `clef-sgl` | 2026-10-18 | keystone=main-075023d7, engine=sglang-0.5.22, gpu=GB10, ready_s=377 |

## Scoreboard

The summary's scoreboard. Typed is Typed Decisions; ↓ marks columns where lower is better. Memory is the highest --memory-cmd sample during the run, GiB: host-wide, so it includes the OS and anything else running, not the model's own footprint.

| Series | Typed accuracy % | API-Bank score % | GPQA score % | Home score % | AG News accuracy % | BoolQ accuracy % | Typed ECE ↓ | Latency 1q 2k ms ↓ | Questions/s 1 stream 3q 2k | Memory host peak GiB ↓ |
|---|---|---|---|---|---|---|---|---|---|---|
| clef-lc | 72.1 | 91.9 | 46.4 | 81.8 | 90.0 | 92.6 | 0.020 | 2,202 | 1.28 | 39.5 |
| Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | 72.2 | 91.7 | 49.0 | 80.7 | 90.0 | 92.8 | 0.022 | 2,149 | 1.30 | 31.7 |
| Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | 72.5 | 91.5 | 48.0 | 81.8 | 90.0 | 92.6 | 0.021 | 2,578 | 1.10 | 39.0 |
| clef-sgl | 72.4 | 91.5 | 48.0 | 79.5 | 90.4 | 92.4 | 0.023 | 1,581 | 1.73 | 99.0 |

## Latency

One request at a time, client side: request sent to the whole answer read. Per question is the request's latency over the questions it answered (amortized, not the latency of one question).

### Latency p50 (ms, lower is better)

| Point | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 1 question, 200-token state | 560 | 399 | 491 | 395 |
| 1 question, 2k-token state | 2,202 | 2,149 | 2,578 | 1,581 |
| 1 question, 7k-token state | – | 10,954 | – | – |
| 1 question, 8k-token state | 12,176 | – | 12,985 | 5,731 |
| 3 questions, 200-token state | 693 | 630 | 758 | 473 |
| 3 questions, 2k-token state | 2,356 | 2,315 | 2,741 | 1,734 |
| 3 questions, 7k-token state | – | 11,156 | – | – |
| 3 questions, 8k-token state | 12,414 | – | 13,239 | 5,918 |
| 5 questions, 200-token state | 751 | 703 | 860 | 594 |
| 5 questions, 2k-token state | 2,567 | 2,493 | 2,949 | 1,904 |
| 5 questions, 7k-token state | – | 11,415 | – | – |
| 5 questions, 8k-token state | 12,672 | – | 13,543 | 5,975 |

### Latency p95 (ms, lower is better)

| Point | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 1 question, 200-token state | 567 | 459 | 560 | 403 |
| 1 question, 2k-token state | 2,233 | 2,190 | 2,611 | 1,607 |
| 1 question, 7k-token state | – | 11,143 | – | – |
| 1 question, 8k-token state | 12,387 | – | 13,132 | 5,876 |
| 3 questions, 200-token state | 734 | 639 | 767 | 497 |
| 3 questions, 2k-token state | 2,387 | 2,352 | 2,778 | 1,744 |
| 3 questions, 7k-token state | – | 11,407 | – | – |
| 3 questions, 8k-token state | 12,627 | – | 13,428 | 5,964 |
| 5 questions, 200-token state | 761 | 713 | 868 | 601 |
| 5 questions, 2k-token state | 2,657 | 2,605 | 3,075 | 1,920 |
| 5 questions, 7k-token state | – | 11,589 | – | – |
| 5 questions, 8k-token state | 12,926 | – | 13,627 | 6,029 |

### Per answered question, p50 (ms, lower is better)

| Point | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 1 question, 200-token state | 560 | 399 | 491 | 395 |
| 1 question, 2k-token state | 2,202 | 2,149 | 2,578 | 1,581 |
| 1 question, 7k-token state | – | 10,954 | – | – |
| 1 question, 8k-token state | 12,176 | – | 12,985 | 5,731 |
| 3 questions, 200-token state | 231 | 210 | 253 | 158 |
| 3 questions, 2k-token state | 785 | 772 | 914 | 578 |
| 3 questions, 7k-token state | – | 3,719 | – | – |
| 3 questions, 8k-token state | 4,138 | – | 4,413 | 1,973 |
| 5 questions, 200-token state | 150 | 141 | 172 | 119 |
| 5 questions, 2k-token state | 513 | 499 | 590 | 381 |
| 5 questions, 7k-token state | – | 2,283 | – | – |
| 5 questions, 8k-token state | 2,534 | – | 2,709 | 1,195 |

### Input tokens (tok)

| Point | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 1 question, 200-token state | 389 | 384 | 384 | 389 |
| 1 question, 2k-token state | 2,201 | 2,208 | 2,208 | 2,201 |
| 1 question, 7k-token state | – | 7,243 | – | – |
| 1 question, 8k-token state | 8,250 | – | 8,260 | 8,250 |
| 3 questions, 200-token state | 560 | 564 | 564 | 560 |
| 3 questions, 2k-token state | 2,383 | 2,379 | 2,379 | 2,383 |
| 3 questions, 7k-token state | – | 7,444 | – | – |
| 3 questions, 8k-token state | 8,428 | – | 8,442 | 8,428 |
| 5 questions, 200-token state | 732 | 733 | 733 | 732 |
| 5 questions, 2k-token state | 2,554 | 2,538 | 2,538 | 2,554 |
| 5 questions, 7k-token state | – | 7,602 | – | – |
| 5 questions, 8k-token state | 8,604 | – | 8,613 | 8,604 |

### Peak memory (GiB, lower is better)

| Point | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 1 question, 200-token state | 39.0 | 30.2 | 36.9 | 90.7 |
| 1 question, 2k-token state | 39.0 | 30.2 | 36.9 | 90.8 |
| 1 question, 7k-token state | – | 31.1 | – | – |
| 1 question, 8k-token state | 39.2 | – | 38.0 | 93.6 |
| 3 questions, 200-token state | 39.3 | 31.1 | 37.4 | 93.1 |
| 3 questions, 2k-token state | 39.3 | 30.5 | 37.2 | 93.1 |
| 3 questions, 7k-token state | – | 31.1 | – | – |
| 3 questions, 8k-token state | 39.3 | – | 38.3 | 94.5 |
| 5 questions, 200-token state | 39.3 | 31.0 | 38.4 | 95.3 |
| 5 questions, 2k-token state | 39.3 | 30.5 | 37.4 | 95.3 |
| 5 questions, 7k-token state | – | 31.1 | – | – |
| 5 questions, 8k-token state | 39.3 | – | 38.4 | 97.0 |

## Cache

100 requests with a new state each (cold prefix), then 100 repeats of one state after its first sight; 3 questions, 2k-token state.

| ms, lower is better | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| Cold p50 | 2,353 | 2,316 | 2,744 | 1,733 |
| Cold p95 | 2,399 | 2,380 | 2,777 | 1,745 |
| Repeated p50 | 2,322 | 2,428 | 2,866 | 1,719 |
| Repeated p95 | 2,330 | 2,430 | 2,878 | 1,724 |
| Repeated p50 / cold p50 | 0.987 | 1.05 | 1.04 | 0.992 |

## Throughput

Closed loop: N streams, each sending its next request when its last one returns, 200 requests per level; 3 questions and a 2k-token state each, every request its own state.

### Requests per second (requests/s, higher is better)

| Streams | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 1 | 0.425 | 0.434 | 0.365 | 0.577 |
| 2 | 0.430 | 0.434 | 0.365 | 0.588 |
| 4 | 0.430 | 0.432 | 0.360 | 0.602 |
| 8 | 0.430 | 0.431 | 0.363 | 0.620 |

### Answered questions per second (questions/s, higher is better)

| Streams | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 1 | 1.28 | 1.30 | 1.10 | 1.73 |
| 2 | 1.29 | 1.30 | 1.10 | 1.77 |
| 4 | 1.29 | 1.30 | 1.08 | 1.81 |
| 8 | 1.29 | 1.29 | 1.09 | 1.86 |

### Latency p50 (ms, lower is better)

| Streams | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 1 | 2,348 | 2,310 | 2,741 | 1,734 |
| 2 | 4,640 | 4,616 | 5,481 | 3,400 |
| 4 | 4,649 | 9,242 | 11,116 | 6,690 |
| 8 | 11,618 | 18,544 | 21,978 | 11,363 |

### Latency p95 (ms, lower is better)

| Streams | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 1 | 2,392 | 2,340 | 2,766 | 1,746 |
| 2 | 4,786 | 4,647 | 5,513 | 3,422 |
| 4 | 4,769 | 9,387 | 11,373 | 6,749 |
| 8 | 11,788 | 18,610 | 22,109 | 21,583 |

### Error rate (%, lower is better)

| Streams | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 1 | 0.0% | 0.0% | 0.0% | 0.0% |
| 2 | 0.0% | 0.0% | 0.0% | 0.0% |
| 4 | 0.0% | 0.0% | 0.0% | 0.0% |
| 8 | 0.0% | 0.0% | 0.0% | 0.0% |

### Peak memory (GiB, lower is better)

| Streams | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 1 | 39.3 | 30.4 | 37.1 | 97.1 |
| 2 | 39.3 | 30.4 | 37.1 | 97.1 |
| 4 | 39.4 | 30.4 | 37.3 | 97.1 |
| 8 | 39.3 | 30.4 | 37.1 | 98.8 |

## Typed Decisions

Every test case in one request (state and its five questions). Accuracy: the argmax of the answer's distribution against the gold's hard label; gold ties: right when tied for the gold's top. KL from gold and Brier against the soft gold distribution, Brier also against the one-hot hard label; Brier sums over the options. ECE: top label, 10 equal-width bins. Score MAE: |expected score − gold expected score| in rubric levels.

| Metric | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| Accuracy (%, higher is better) | 72.1% | 72.2% | 72.5% | 72.4% |
| Accuracy, gold ties (%, higher is better) | 72.7% | 72.8% | 73.0% | 72.9% |
| Accuracy, noul (%, higher is better) | 84.5% | 84.3% | 84.2% | 84.3% |
| Accuracy, choice (%, higher is better) | 63.8% | 64.3% | 65.2% | 64.7% |
| Accuracy, score (%, higher is better) | 69.0% | 68.9% | 69.1% | 69.1% |
| KL from gold (lower is better) | 0.191 | 0.193 | 0.190 | 0.191 |
| Brier, soft gold (lower is better) | 0.103 | 0.105 | 0.103 | 0.103 |
| Brier, hard label (lower is better) | 0.370 | 0.374 | 0.369 | 0.370 |
| ECE (lower is better) | 0.020 | 0.022 | 0.021 | 0.023 |
| ECE, gold ties (lower is better) | 0.024 | 0.028 | 0.027 | 0.026 |
| Score MAE (levels, lower is better) | 0.269 | 0.271 | 0.267 | 0.270 |
| Coverage (%, higher is better) | 100.0% | 100.0% | 100.0% | 100.0% |

### Typed Decisions accuracy by workflow (%, higher is better)

| Workflow | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| agent_trace_observability | 62.6% | 63.6% | 62.8% | 62.8% |
| customer_service | 74.2% | 73.4% | 74.2% | 74.2% |
| invoice_processing | 77.2% | 77.4% | 78.0% | 78.4% |
| security_incidents | 74.4% | 74.2% | 74.8% | 74.0% |

#### Reliability, Typed Decisions

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 0.0–0.1 | – | – | – | – |
| 0.1–0.2 | – | – | – | – |
| 0.2–0.3 | 0.0% at 28.8% (n 1) | 0.0% at 28.8% (n 3) | – | – |
| 0.3–0.4 | 36.2% at 37.2% (n 47) | 39.6% at 37.1% (n 48) | 37.5% at 36.6% (n 48) | 33.3% at 36.9% (n 45) |
| 0.4–0.5 | 47.7% at 45.9% (n 277) | 50.0% at 46.1% (n 252) | 50.5% at 46.0% (n 281) | 50.7% at 45.8% (n 270) |
| 0.5–0.6 | 57.4% at 55.0% (n 373) | 56.6% at 54.9% (n 380) | 56.8% at 55.0% (n 377) | 55.9% at 54.9% (n 383) |
| 0.6–0.7 | 69.0% at 65.1% (n 300) | 66.9% at 64.8% (n 317) | 70.2% at 65.0% (n 285) | 71.9% at 64.9% (n 292) |
| 0.7–0.8 | 77.0% at 75.0% (n 305) | 78.7% at 75.0% (n 310) | 75.2% at 75.0% (n 307) | 74.5% at 74.9% (n 306) |
| 0.8–0.9 | 84.7% at 85.0% (n 294) | 83.9% at 85.0% (n 286) | 85.8% at 84.9% (n 295) | 84.6% at 84.8% (n 299) |
| 0.9–1.0 | 96.3% at 94.9% (n 403) | 95.8% at 94.8% (n 404) | 96.1% at 94.9% (n 407) | 96.3% at 94.9% (n 405) |

## Decision Index components

Each component scored as the decision-index kit scores it: accuracy of the answer's `choice` (API-Bank, GPQA Diamond) or case exact accuracy, every field of a request right (Home appliances), over the answered rows. Raw is the score times coverage (unanswered counts as wrong); skill is raw chance-corrected, (raw − chance) / (1 − chance), as on the board. These are single components, not a Decision Index.

### Score (%, higher is better)

| Component | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| API-Bank | 91.9% | 91.7% | 91.5% | 91.5% |
| GPQA Diamond | 46.4% | 49.0% | 48.0% | 48.0% |
| Home appliances | 81.8% | 80.7% | 81.8% | 79.5% |

### Coverage (%, higher is better)

| Component | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| API-Bank | 100.0% | 100.0% | 100.0% | 100.0% |
| GPQA Diamond | 100.0% | 100.0% | 100.0% | 100.0% |
| Home appliances | 100.0% | 100.0% | 100.0% | 100.0% |

### Skill, chance-corrected (%, higher is better)

| Component | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| API-Bank | 91.8% | 91.6% | 91.4% | 91.4% |
| GPQA Diamond | 28.6% | 32.0% | 30.6% | 30.6% |
| Home appliances | 81.8% | 80.7% | 81.8% | 79.5% |

## AG News and BoolQ

One question per request on a fixed sample. Brier, vector: mean over rows of the sum over classes of (p − y)²; Brier, binary (BoolQ): mean of (p(yes) − y)², half the two-class vector value. NLL: mean −ln p(true class), p clipped at 1e-09. ECE: top label, 10 equal-width bins.

### AG News

| Metric | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| Accuracy (%, higher is better) | 90.0% | 90.0% | 90.0% | 90.4% |
| Macro-F1 (%, higher is better) | 90.1% | 90.1% | 90.1% | 90.5% |
| Brier, vector (lower is better) | 0.168 | 0.168 | 0.167 | 0.168 |
| NLL (lower is better) | 0.340 | 0.340 | 0.339 | 0.340 |
| ECE (lower is better) | 0.041 | 0.036 | 0.039 | 0.040 |

#### Reliability, AG News

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 0.0–0.1 | – | – | – | – |
| 0.1–0.2 | – | – | – | – |
| 0.2–0.3 | – | – | – | – |
| 0.3–0.4 | 0.0% at 32.8% (n 1) | 0.0% at 38.7% (n 1) | 0.0% at 34.5% (n 1) | 0.0% at 35.6% (n 1) |
| 0.4–0.5 | 50.0% at 47.0% (n 4) | 80.0% at 47.1% (n 5) | 60.0% at 48.2% (n 5) | 66.7% at 46.1% (n 3) |
| 0.5–0.6 | 73.3% at 55.2% (n 15) | 50.0% at 56.4% (n 14) | 61.5% at 55.2% (n 13) | 68.8% at 54.9% (n 16) |
| 0.6–0.7 | 68.2% at 65.2% (n 22) | 78.9% at 64.9% (n 19) | 70.0% at 65.0% (n 20) | 72.7% at 65.2% (n 22) |
| 0.7–0.8 | 89.5% at 76.1% (n 19) | 77.8% at 76.3% (n 27) | 87.5% at 75.7% (n 24) | 85.7% at 76.2% (n 21) |
| 0.8–0.9 | 74.2% at 86.0% (n 62) | 77.2% at 86.2% (n 57) | 75.0% at 86.0% (n 56) | 77.4% at 86.2% (n 62) |
| 0.9–1.0 | 95.2% at 97.0% (n 377) | 95.2% at 97.1% (n 377) | 95.0% at 97.0% (n 381) | 94.9% at 97.0% (n 375) |

### BoolQ

| Metric | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| Accuracy (%, higher is better) | 92.6% | 92.8% | 92.6% | 92.4% |
| Macro-F1 (%, higher is better) | 92.2% | 92.4% | 92.2% | 92.0% |
| Brier, vector (lower is better) | 0.122 | 0.119 | 0.123 | 0.123 |
| Brier, binary (lower is better) | 0.061 | 0.059 | 0.062 | 0.061 |
| NLL (lower is better) | 0.221 | 0.218 | 0.222 | 0.222 |
| ECE (lower is better) | 0.018 | 0.019 | 0.021 | 0.022 |

#### Reliability, BoolQ

Per confidence bin: accuracy at the bin's mean confidence, and the bin's count.

| Confidence | clef-lc | Clef Q4_K_M 24 GiB (llama.cpp 1.1.0, GB10) | Clef Q6_K 32 GiB (llama.cpp 1.1.0, GB10) | clef-sgl |
|---|---|---|---|---|
| 0.0–0.1 | – | – | – | – |
| 0.1–0.2 | – | – | – | – |
| 0.2–0.3 | – | – | – | – |
| 0.3–0.4 | – | – | – | – |
| 0.4–0.5 | – | – | – | – |
| 0.5–0.6 | 62.5% at 55.5% (n 8) | 50.0% at 56.1% (n 6) | 66.7% at 55.1% (n 9) | 50.0% at 55.0% (n 8) |
| 0.6–0.7 | 70.6% at 66.5% (n 17) | 77.8% at 66.6% (n 9) | 73.3% at 65.6% (n 15) | 76.5% at 66.5% (n 17) |
| 0.7–0.8 | 73.7% at 75.1% (n 19) | 75.0% at 74.8% (n 28) | 66.7% at 74.7% (n 21) | 68.4% at 75.2% (n 19) |
| 0.8–0.9 | 76.7% at 85.6% (n 30) | 79.4% at 86.2% (n 34) | 76.7% at 85.9% (n 30) | 77.4% at 85.9% (n 31) |
| 0.9–1.0 | 96.0% at 97.1% (n 426) | 96.0% at 97.3% (n 423) | 96.2% at 97.2% (n 425) | 96.0% at 97.2% (n 425) |

Pinned sets:

- AG News: `fancyzhx/ag_news` test at revision `eb185aade064a813bc0b7f42de02595523103ca4` (rows sha256 `edaf2c78a140e852…`), 500 of 7600 rows, seed 0; licence: see the dataset card
- BoolQ: `google/boolq` validation at revision `35b264d03638db9f4ce671b711558bf7ff0f80d5` (rows sha256 `c81b6520f1a51a8b…`), 500 of 3270 rows, seed 0; licence: CC BY-SA 3.0
- Typed Decisions: `LocalLLaMA/typed-decisions` test at revision `7189f46b02248bd2569df7325c9df8e3b24e90a7` (rows sha256 `ec99662b8129a775…`), 400 of 400 cases; licence: Apache-2.0
- API-Bank: Decision Index catalog 3 (API-Bank-tool-selection), built from `AlibabaResearch/DAMO-ConvAI` at `188835d4f9948563a6b9c8ac50cd0f3ae4021ed6` as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `33d2cdbe003f271f…`), 508 of 508 scored rows; licence: see api-bank/LICENSE in DAMO-ConvAI
- GPQA Diamond: Decision Index catalog 25 (GPQA-Diamond), built from https://github.com/idavidrein/gpqa/raw/main/dataset.zip (sha256 `461ae7329f15a3e3…`) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `96e00f1248b6af1d…`), 196 of 196 scored rows; licence: CC BY 4.0; the authors ask that the questions not be published in plain text
- Home appliances: Decision Index catalog 9 (Home-Appliance), built from di_home_appliance.py (the kit's decision_index/suite/build/home_appliance.py) as the kit `apolinario/decision-index` at `f5a6e4fd85fe` builds it (rows sha256 `13862aa65d24c0ad…`), 88 of 88 scored rows; licence: MIT (generated by the kit's own code)

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
