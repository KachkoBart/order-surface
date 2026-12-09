# How stale quote timestamps distort RFQ inventory benchmarks

How much does a stale inventory snapshot obscure a contemporaneous breach in a clustered RFQ stream?

[Originating preprint](https://arxiv.org/abs/2612.10372).

Paired independent simulated sessions over RFQ event count; use the same random stream across delays, retain clustered and unclustered scenarios. Initial observations based on first available sample are retained.

Outcome: Fraction of snapshots with |inventory| ≥ 6 and stale |inventory| < 6.

| Condition | Paired sessions | Metric | Baseline | Difference | Pointwise 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| lag 0, persistence 0 | 80 | 0.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] |
| lag 0, persistence 0.75 | 80 | 0.0000 | 0.0000 | 0.0000 | [0.0000, 0.0000] |
| lag 1, persistence 0 | 80 | 0.0215 | 0.0000 | 0.0215 | [0.0187, 0.0247] |
| lag 1, persistence 0.75 | 80 | 0.0113 | 0.0000 | 0.0113 | [0.0095, 0.0130] |
| lag 4, persistence 0 | 80 | 0.0331 | 0.0000 | 0.0331 | [0.0289, 0.0375] |
| lag 4, persistence 0.75 | 80 | 0.0308 | 0.0000 | 0.0308 | [0.0266, 0.0349] |
| lag 12, persistence 0 | 80 | 0.0626 | 0.0000 | 0.0626 | [0.0556, 0.0703] |
| lag 12, persistence 0.75 | 80 | 0.0659 | 0.0000 | 0.0659 | [0.0572, 0.0747] |
| lag 30, persistence 0 | 80 | 0.1028 | 0.0000 | 0.1028 | [0.0917, 0.1143] |
| lag 30, persistence 0.75 | 80 | 0.0964 | 0.0000 | 0.0964 | [0.0866, 0.1076] |

Prespecified paired difference by simulation replicate. Report pointwise seeded paired-bootstrap 95% intervals; exploratory sweep, without simultaneous coverage or claims of real-world causation.

Stylized signed arrivals and inventory innovations. A diagnostic of observations, without interventions, quote responses, prices, or trading outcomes.

See the [reproduction instructions](README.md#reproduce) and the [session values](sessions.csv).
