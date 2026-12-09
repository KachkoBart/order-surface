# Boundary testing at a fixed query budget

![With 16 of 64 draws reserved for boundaries, 100% of suites caught the exact-zero defect and 65% caught the interior defect.](cover.png)

Which inputs catch seeded defects in a small analytic pricing surrogate when every test suite has the same query budget? Replacing some uniform draws with exact and near-boundary inputs should improve detection of boundary bugs and can lower detection of interior bugs.

Each paired suite uses 64 evaluations. The baseline draws uniformly from [0, 1). The boundary suites replace 4, 16 or 32 of those draws with samples from {0, 0.00001, 0.002}. A suite detects a mutation if at least one output differs from the reference by more than 0.0001.

With 16 replacement draws, the exact-zero mutation was detected in 80/80 suites versus 0/80 under uniform sampling. Interior detection fell from 61/80 to 52/80. The near-zero mutation was detected in all 80 boundary suites. [Full results](REPORT.md)

![Paired change in the detection fraction by mutation family and number of boundary draws.](study.png)

The rates describe 80 fixed-seed replicates per condition and three designed mutation families. The surrogate's defects are seeded for the experiment. Its rates do not estimate QuantLib defect prevalence.

## Reproduce

Use the [locked environment](../../docs/reproduction.md). Run [the notebook](research.ipynb) in this directory or pass [execution.json](execution.json) to [study.py](study.py) on standard input. The [full protocol](protocol.json) records the comparison and seed. All [session rows](sessions.csv) and [aggregates](summary.json) are synthetic.

## Source

Yang (2026) examined degenerate-state defects in QuantLib and motivated this benchmark's question. [What Would a Specification Have Caught?](https://arxiv.org/abs/2612.08991v1)
