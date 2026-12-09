# Which null for timestamp coincidences?

The base study rejected at the naive threshold in 80/80 independent stationary sessions. Global rotation rejected in 5/80 of these sessions and 76/80 sessions with a shared fixed burst. The two streams have independent realizations because their shared intensity schedule is fixed. If that schedule were random, conditional independence would not imply marginal independence. The motivating common-shock model is described by [Deschatre, Gruet and Hoffmann](https://arxiv.org/abs/2612.11615v1).

Global rotation assumes that the phase of B relative to A is invariant on the circle. The conditional null instead treats B's positions as uniform within fixed windows given their counts. That conditional generator matches the synthetic null for Poisson streams with intensity constant inside each window. [Interval jitter](https://pubmed.ncbi.nlm.nih.gov/22031767/)

This supplemental run uses 79 surrogates and the plus-one p-value correction. Rotations are sampled on a common 50 ms grid. The primary slice uses 25 ms bins and 250 ms windows, with no added timestamp jitter. The pointwise Wilson intervals describe rejection rates across independent sessions.

| Regime | Test | Rejections | 95% CI |
| --- | --- | ---: | ---: |
| independent | Global rotation | 6/80 | 3.5–15.4% |
| shared-intensity | Global rotation | 79/80 | 93.3–99.8% |
| synchronous | Global rotation | 80/80 | 95.4–100.0% |
| delayed | Global rotation | 57/80 | 60.5–80.0% |
| independent | Condition on 250 ms counts | 5/80 | 2.7–13.8% |
| shared-intensity | Condition on 250 ms counts | 4/80 | 2.0–12.2% |
| synchronous | Condition on 250 ms counts | 78/80 | 91.3–99.3% |
| delayed | Condition on 250 ms counts | 32/80 | 30.0–51.0% |

The sensitivity sweep uses 1, 10, 25 and 50 ms bins, 250 and 1,000 ms windows, and optional timestamp jitter of ±4 ms. These comparisons are descriptive and the intervals are pointwise. Intensity changes within a window, event history, or a latent shared rate can invalidate the conditional null. The reported rates characterize the synthetic processes.
