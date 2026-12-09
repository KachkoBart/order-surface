# A robustness test for order-weighted reward comparisons

How often do order-weighted and order-count evaluation disagree when synthetic sizes become heavier tailed?

[Originating preprint](https://arxiv.org/abs/2612.09851).

Generate paired cost differences and a common synthetic order-size distribution. Take signs of the weighted and unweighted averages, vary log-size dispersion and size–cost association.

Outcome: Fraction of sessions in which size-weighted and count-weighted evaluation disagree.

| Condition | Paired sessions | Metric | Baseline | Difference | Pointwise 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| dispersion 0, coupling 0 | 80 | 0.0000 | 0.0000 | 0.0000 | — |
| dispersion 0, coupling 0.25 | 80 | 0.0000 | 0.0000 | 0.0000 | — |
| dispersion 0.4, coupling 0 | 80 | 0.1500 | 0.0000 | 0.1500 | — |
| dispersion 0.4, coupling 0.25 | 80 | 0.3375 | 0.0000 | 0.3375 | — |
| dispersion 0.9, coupling 0 | 80 | 0.2125 | 0.0000 | 0.2125 | — |
| dispersion 0.9, coupling 0.25 | 80 | 0.3750 | 0.0000 | 0.3750 | — |
| dispersion 1.4, coupling 0 | 80 | 0.3125 | 0.0000 | 0.3125 | — |
| dispersion 1.4, coupling 0.25 | 80 | 0.3750 | 0.0000 | 0.3750 | — |

Descriptive fraction of sessions with disagreement. The structural zero is a control, and comparisons across conditions are descriptive. No confidence intervals or hypothesis tests are reported.

This is an aggregation robustness check, not GRPO training or an estimate of a trading desk's cost. Simulated ensembles do not identify real size effects.

See the [reproduction instructions](README.md#reproduce) and the [session values](sessions.csv).
