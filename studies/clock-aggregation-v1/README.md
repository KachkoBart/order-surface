# A common burst can look like a common shock

![Counts from two independent synthetic event streams increase during the same fixed interval from 3 to 5 seconds.](cover.png)

When two feeds get busy at the same time, can time-bin coincidences tell a shared schedule apart from event-level dependence? The hypothesis is that circularly shifting one stream breaks a fixed burst schedule and produces false rejections of independence. Holding local event counts fixed should recover calibration in the matching synthetic null, with a possible loss of sensitivity to delayed dependence.

We generated 80 independent eight-second sessions per regime. Two Poisson streams were independent and homogeneous, independent with a common deterministic burst from 3 to 5 seconds, synchronous through a shared component, or linked by a 12 ms delay in the shared component. The statistic is the fraction of stream A's events in bins that contain an event from B. The supplemental run compares 79 circular-rotation surrogates to 79 draws that keep B's observed event counts within fixed windows.

At 25 ms bins and 250 ms windows, with no added timestamp jitter, circular rotations rejected in 79/80 sessions with a shared fixed burst. Conditional resampling rejected in 4/80. For delayed dependence, the corresponding counts were 57/80 and 32/80. [Full comparison and intervals](REVIEW.md)

![Rejection rates and pointwise Wilson intervals for four synthetic regimes.](clock-conditional.png)

The session is the unit of uncertainty. Width, jitter and window sweeps are descriptive. The conditional null assumes that events are uniform within the conditioning window given its count. The test can behave differently if intensity changes inside the window or recent events affect later arrivals.

## Reproduce

Use the [locked environment](../../docs/reproduction.md). Run [the notebook](clock-research.ipynb) from this directory or run the following from the repository root:

```sh
uv run --locked --no-sync python -m unittest discover -s tests -p test_reproduction.py -k clock -v
uv run --locked --no-sync python studies/clock-aggregation-v1/clock_extension.py --output .replay
```

[Base protocol](protocol.json) · [Base code](study.py) · [Supplemental code](clock_extension.py) · [Base rows](sessions.csv) · [Supplemental rows](conditional-sessions.csv) · [Event sample](event-sample.csv) · [Event raster GIF](clock-raster.gif) · [Base results](REPORT.md) · [Substack article](https://viktor429457.substack.com/p/a-common-burst-can-look-like-a-common)

## Sources

The market-microstructure question was motivated by Deschatre, Gruet and Hoffmann's work on common-shock Hawkes processes. [arXiv preprint](https://arxiv.org/abs/2612.11615v1)

The count-preserving surrogate follows the interval-jitter idea described by Amarasingham, Harrison, Hatsopoulos and Geman. [Journal article](https://pubmed.ncbi.nlm.nih.gov/22031767/)
