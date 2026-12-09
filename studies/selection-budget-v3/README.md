# How search budget inflates in-sample correlation

![Selecting from 128 noise features yields a mean train-to-holdout absolute IC gap of 0.1203 with independent features and 0.0280 with correlation 0.95.](cover.png)

Under a known null, how does the number of candidate features change the measured difference between training and holdout information coefficients (IC)? A larger search should enlarge the gap. Highly correlated candidates should reduce the incremental effect of searching more features.

Each paired replicate has Gaussian noise candidates with a common factor and an independent target. We select the feature with the largest absolute Pearson correlation across 256 training observations and evaluate that same feature across 256 untouched observations. Search budgets are 1, 8, 32 or 128. The first prespecified candidate acts as the comparator.

Among 128 independent candidates, the average |training IC| minus |holdout IC| was 0.1203. With candidate correlation 0.95 it was 0.0280. The single-feature baselines at those two settings were −0.0033 and −0.0117. [Full results](REPORT.md)

![Change from the prespecified first feature in the selected absolute IC gap, by trial count and feature correlation.](study.png)

These are descriptive paired means for a synthetic null with independent observations. The experiment does not test an alpha-mining workflow or measure out-of-sample portfolio performance.

## Reproduce

Use the [locked environment](../../docs/reproduction.md). Run [the notebook](research.ipynb) in this directory or pass [execution.json](execution.json) to [study.py](study.py) on standard input. The [full protocol](protocol.json) records the comparison and seed. All [session rows](sessions.csv) and [aggregates](summary.json) are synthetic.

## Source

Bai, Wang, Xing and Mao (2026) motivate recording the search process alongside the final IC. [Beyond the Final IC](https://arxiv.org/abs/2612.10760v1)
