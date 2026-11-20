# Benchmark 20261120T052105-704a30

200 labeled messages. Accuracy in %. Flip rate: share of reworded twins answered differently. Cost per 1M decisions in USD: LLMs at OpenRouter list prices read today; Laya at $0.10/hour divided by its throughput (one request at a time, so 1 / mean latency). Router rows are worked out from the Laya and LLM runs; an escalated message counts Laya's latency plus the LLM's.

| Classifier | Intent | Category | Period | All correct | Flip rate | p50 ms | p95 ms | Tokens in/out | Cost per 1M |
|---|---|---|---|---|---|---|---|---|---|
| laya | 72.0 | 69.8 | 93.9 | 55.0 | 36.7 | 787 | 914 | 270/0 | 22.23 |
| sonnet | 100.0 | 98.8 | 100.0 | 99.0 | 0.0 | 1,981 | 2,441 | 352/23 | 1,401.27 |
| haiku | 99.5 | 98.2 | 98.8 | 98.0 | 0.0 | 2,008 | 2,155 | 462/27 | 59.84 |
| llama | 38.5 | 95.9 | 98.8 | 37.0 | 23.3 | 2,002 | 2,190 | 330/28 | 7.71 |
| router@0.5 | 93.5 | 91.7 | 97.6 | 86.5 | 6.7 | 2,741 | 2,954 | 400/18 | 62.63 |
| router@0.6 | 99.0 | 96.4 | 100.0 | 96.5 | 6.7 | 2,785 | 2,973 | 435/24 | 73.70 |
| router@0.7 | 99.0 | 97.6 | 100.0 | 97.5 | 3.3 | 2,796 | 3,006 | 450/26 | 78.48 |
| router@0.8 | 99.5 | 98.2 | 98.8 | 98.0 | 0.0 | 2,802 | 3,006 | 461/27 | 81.78 |
| router@0.9 | 99.5 | 98.2 | 98.8 | 98.0 | 0.0 | 2,805 | 3,006 | 462/27 | 82.08 |
| router@0.95 | 99.5 | 98.2 | 98.8 | 98.0 | 0.0 | 2,805 | 3,006 | 462/27 | 82.08 |

Laya: about 4,498 decisions per hour on one CPU container; keeping one machine up costs about $73 per month.

- Break-even against sonnet: about 52,096 decisions per month.
- Break-even against haiku: about 1,219,889 decisions per month.
- Break-even against llama: about 9,462,945 decisions per month.

## Router: Laya first, haiku when Laya is below the threshold

| Threshold | Escalated to LLM % | All correct % | p50 ms | Cost per 1M |
|---|---|---|---|---|
| 0.5 | 67.5 | 86.5 | 2,741 | 62.63 |
| 0.6 | 86.0 | 96.5 | 2,785 | 73.70 |
| 0.7 | 94.0 | 97.5 | 2,796 | 78.48 |
| 0.8 | 99.5 | 98.0 | 2,802 | 81.78 |
| 0.9 | 100.0 | 98.0 | 2,805 | 82.08 |
| 0.95 | 100.0 | 98.0 | 2,805 | 82.08 |

Prices: anthropic/claude-sonnet-4.6: $3.00 / $15.00 per 1M tokens in / out; anthropic/claude-haiku-5.5: $0.10 / $0.50 per 1M tokens in / out; meta-llama/llama-3.1-8b-instruct: $0.02 / $0.04 per 1M tokens in / out.
