# A mutation benchmark for financial formula boundary tests

Which equal-budget input grids catch seeded degeneracy defects in a small analytic pricing surrogate?

[Originating preprint](https://arxiv.org/abs/2612.08991).

Paired 64-query suites. Replace the first x uniform draws with independent draws from the fixed set 0, 0.00001, and 0.002. Mutation families are exact zero, a near-zero neighborhood, and a narrow interior interval.

Outcome: Fraction of replicate test suites detecting at least one wrong value.

| Condition | Paired sessions | Metric | Baseline | Difference | Pointwise 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| endpoint / 4 | 80 | 0.7875 | 0.0000 | 0.7875 | — |
| near zero / 4 | 80 | 1.0000 | 0.2875 | 0.7125 | — |
| interior / 4 | 80 | 0.7500 | 0.7625 | -0.0125 | — |
| endpoint / 16 | 80 | 1.0000 | 0.0000 | 1.0000 | — |
| near zero / 16 | 80 | 1.0000 | 0.2875 | 0.7125 | — |
| interior / 16 | 80 | 0.6500 | 0.7625 | -0.1125 | — |
| endpoint / 32 | 80 | 1.0000 | 0.0000 | 1.0000 | — |
| near zero / 32 | 80 | 1.0000 | 0.2875 | 0.7125 | — |
| interior / 32 | 80 | 0.5375 | 0.7625 | -0.2250 | — |

Descriptive observed detection fractions and paired differences. Both are confined to the reproduced seeds and seeded mutation families; no confidence intervals or hypothesis tests are reported.

Three deliberately constructed mutation families. The reference is an analytic surrogate, not QuantLib. Test reduction is illustrative, without estimates of defect prevalence.

See the [reproduction instructions](README.md#reproduce) and the [session values](sessions.csv).
