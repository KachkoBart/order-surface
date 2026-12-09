# Clock aggregation and circular-shift calibration

How does binning affect timestamp coincidences, and when does a circular shift give a misleading reference distribution? The common-shock framework motivating this independent simulation is described by Deschatre, Gruet and Hoffmann. [Preprint](https://arxiv.org/abs/2612.11615v1)

## Results

At 25 ms resolution with no added clock jitter, the naive 20% coincidence cutoff fired in all 80 independent stationary sessions. The circular-shift test rejected in 5/80 of those sessions (95% Wilson interval 2.7%–13.8%) and in 76/80 sessions with independent streams sharing a fixed activity burst. See the [full base results](summary.json) and the [separate count-preserving comparison](REVIEW.md).

![Timestamp coincidence and circular-shift rejection by clock-bin width.](clock-study.png)

## Method

We sampled independent sessions, reused each session across bin widths of 1, 5, 10, 25 and 50 ms, and compared zero added jitter to uniform timestamp perturbations of up to ±4 ms. The coincidence fraction counts how many events in A share a bin with at least one event in B. The reference distribution uses 39 circular shifts of B and the plus-one p-value correction. Nominal alpha is 0.05. The fixed seed is 20261208.

## Limits

The independent session is the unit of uncertainty. Reusing an event path across widths and jitter settings makes those comparisons dependent. Intervals are pointwise. A global rotation breaks a common burst schedule and changes the reference distribution even when the two streams were generated independently. The measured rates depend on the generator and parameter grid.

See the [recorded protocol](protocol.json), [session rows](sessions.csv), and [reproduction commands](README.md#reproduce).
