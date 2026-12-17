# Qwen4-35B-A3B · weight and KV choices · RTX 4090 Laptop

Measured through Keystone with shardiolabs-bench 0.3.1. Each cell is the median of the runs at that point; percentages compare with IQ1_S / F16.

| Series | Model | Measured | Meta |
|---|---|---|---|
| IQ1_S / F16 | `q4-grid-z3ztotrc-12-4-f16` | 2026-12-08 | kv_cache_dtype=f16, keystone=0.2.3, engine=llamacpp-8b8662c, gpu=RTX 4090 Laptop 16 GB, context_per_slot=32768 |
| IQ2_S / F16 | `q4-grid-z3ztotrc-16-2-f16` | 2026-12-08 | kv_cache_dtype=f16, keystone=0.2.3, engine=llamacpp-8b8662c, gpu=RTX 4090 Laptop 16 GB, context_per_slot=32768 |
| IQ2_S / Q8 KV | `q4-grid-z3ztotrc-16-4-q8-0` | 2026-12-08 | kv_cache_dtype=q8_0, keystone=0.2.3, engine=llamacpp-8b8662c, gpu=RTX 4090 Laptop 16 GB, context_per_slot=32768 |

## Concurrency

### Aggregate (tok/s)

| Streams | IQ1_S / F16 | IQ2_S / F16 | IQ2_S / Q8 KV |
|---|---|---|---|
| 1 | 110 | 102 (-6.6%) | 100 (-8.7%) |
| 2 | 177 | 168 (-5.4%) | 166 (-6.2%) |
| 4 | 248 | – | 232 (-6.3%) |

### Per stream (tok/s)

| Streams | IQ1_S / F16 | IQ2_S / F16 | IQ2_S / Q8 KV |
|---|---|---|---|
| 1 | 113 | 105 (-6.9%) | 103 (-9.3%) |
| 2 | 92.9 | 87.4 (-5.9%) | 86.6 (-6.7%) |
| 4 | 66.0 | – | 61.1 (-7.4%) |

### TTFT p50 (s)

| Streams | IQ1_S / F16 | IQ2_S / F16 | IQ2_S / Q8 KV |
|---|---|---|---|
| 1 | 0.156 | 0.151 (-2.9%) | 0.142 (-9.0%) |
| 2 | 0.269 | 0.250 (-6.9%) | 0.258 (-4.0%) |
| 4 | 0.534 | – | 0.504 (-5.6%) |

### TTFT p95 (s)

| Streams | IQ1_S / F16 | IQ2_S / F16 | IQ2_S / Q8 KV |
|---|---|---|---|
| 1 | 0.159 | 0.157 (-1.0%) | 0.146 (-8.2%) |
| 2 | 0.303 | 0.294 (-3.0%) | 0.293 (-3.0%) |
| 4 | 0.552 | – | 0.510 (-7.6%) |

### TPOT (ms)

| Streams | IQ1_S / F16 | IQ2_S / F16 | IQ2_S / Q8 KV |
|---|---|---|---|
| 1 | 8.83 | 9.48 (+7.4%) | 9.73 (+10.2%) |
| 2 | 10.8 | 11.4 (+6.3%) | 11.5 (+7.2%) |
| 4 | 15.2 | – | 16.4 (+7.9%) |

### Peak memory (GiB)

| Streams | IQ1_S / F16 | IQ2_S / F16 | IQ2_S / Q8 KV |
|---|---|---|---|
| 1 | 9.77 | 13.7 (+40.7%) | 13.4 (+37.3%) |
| 2 | 10.6 | 14.6 (+37.4%) | 14.0 (+31.6%) |
| 4 | 12.3 | – | 15.1 (+22.5%) |

Produced by `shardiolabs-bench report`; settings and per-run spread are in report.html.
