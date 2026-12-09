# Stale RFQ inventory snapshots

![At a 30-event lag, missed breaches account for 10.3% of all snapshots at zero persistence and 9.6% at persistence 0.75.](cover.png)

How much does a stale request-for-quote (RFQ) inventory snapshot obscure a contemporaneous threshold breach? Longer delays should hide more breaches. More persistent arrival signs could change that relationship.

Each of 80 paired replicates contains 900 signed inventory increments. The signs come from an AR(1) latent process at persistence 0 or 0.75. The contemporaneous comparator uses the current simulated inventory. The delayed observer uses an inventory value lagged by 0, 1, 4, 12 or 30 events and uses the first sample where there is insufficient history. The denominator is all snapshots.

At lag 30 and zero persistence, 10.28% of all snapshots missed a contemporaneous breach of |inventory| ≥ 6 (pointwise 95% paired-bootstrap interval 9.17%–11.43%). At persistence 0.75 the estimate was 9.64%. The same-time control is a structural zero. [Full results](REPORT.md)

![Paired difference in the share of all snapshots missing a breach, by observation lag and persistence.](study.png)

The sweep covers these two persistence settings and five event lags. Pointwise intervals use the session as the resampling unit. The generator omits RFQ quotes, prices, intervention rules and trading outcomes.

## Reproduce

Use the [locked environment](../../docs/reproduction.md). Run [the notebook](research.ipynb) in this directory or pass [execution.json](execution.json) to [study.py](study.py) on standard input. The [full protocol](protocol.json) records the comparison and seed. All [session rows](sessions.csv) and [aggregates](summary.json) are synthetic.

## Source

RFQ inventory control provides the motivating context through Dhiman and Thakur (2026). [Cost-aware inventory control in RFQ markets](https://arxiv.org/abs/2612.10372v1)
