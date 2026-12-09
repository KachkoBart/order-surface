# When order sizes reverse an execution-cost comparison

![At size dispersion 0.9, equal and size-weighted averages disagree in 21.2% of sessions without coupling and 37.5% with coupling 0.25.](cover.png)

How often does weighting by order size change the winner of a synthetic execution-cost comparison? Heavier size tails can make rankings more sensitive to weights, particularly when costs and sizes are related.

Generate synthetic order sizes and paired cost differences. Compare the sign of the average difference across orders with the sign of the size-weighted average. Vary log-size dispersion and the association between cost difference and log size. Zero dispersion reduces the weighted average to the unweighted average.

At log-size dispersion 0.9 and coupling 0.25, the two averages chose opposite winners in 30/80 sessions. At dispersion zero there were no disagreements. [Full results](REPORT.md)

![Fraction of sessions where order-size weighting flips the ranking relative to equal weighting across the synthetic conditions.](study.png)

The observed fractions are descriptive. The setup does not train a reinforcement-learning policy or estimate an execution desk's costs.

## Reproduce

Use the [locked environment](../../docs/reproduction.md). Run [the notebook](research.ipynb) in this directory or pass [execution.json](execution.json) to [study.py](study.py) on standard input. The [full protocol](protocol.json) records the comparison and seed. All [session rows](sessions.csv) and [aggregates](summary.json) are synthetic.

## Source

Tiwari (2026) examines how reward normalization changes the weighting of orders in an execution model. [One Order, One Vote](https://arxiv.org/abs/2612.09851v1)
