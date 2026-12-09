# How search budget inflates in-sample correlation under a synthetic null

How do search budget and feature dependence affect the selected train-to-holdout IC gap under a known null?

[Originating preprint](https://arxiv.org/abs/2612.10760).

Search first 256 observations and evaluate on untouched final 256. Features are Gaussian with a shared factor, paired search-budget subsets and a stable fixed non-selected comparator.

Outcome: Absolute training IC minus absolute holdout IC for the selected noise feature (Pearson r).

| Condition | Paired sessions | Metric | Baseline | Difference | Pointwise 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 trials / correlation 0 | 80 | -0.0033 | -0.0033 | 0.0000 | — |
| 1 trials / correlation 0.65 | 80 | -0.0128 | -0.0128 | 0.0000 | — |
| 1 trials / correlation 0.95 | 80 | -0.0117 | -0.0117 | 0.0000 | — |
| 8 trials / correlation 0 | 80 | 0.0687 | -0.0033 | 0.0720 | — |
| 8 trials / correlation 0.65 | 80 | 0.0400 | -0.0128 | 0.0528 | — |
| 8 trials / correlation 0.95 | 80 | 0.0105 | -0.0117 | 0.0222 | — |
| 32 trials / correlation 0 | 80 | 0.0895 | -0.0033 | 0.0928 | — |
| 32 trials / correlation 0.65 | 80 | 0.0639 | -0.0128 | 0.0768 | — |
| 32 trials / correlation 0.95 | 80 | 0.0200 | -0.0117 | 0.0317 | — |
| 128 trials / correlation 0 | 80 | 0.1203 | -0.0033 | 0.1236 | — |
| 128 trials / correlation 0.65 | 80 | 0.0823 | -0.0128 | 0.0951 | — |
| 128 trials / correlation 0.95 | 80 | 0.0280 | -0.0117 | 0.0397 | — |

Descriptive observed paired means, no interval or hypothesis tests. The synthetic candidate search measures selection inflation; no comparison of ledger completeness or real strategies is performed.

Independent observations in the holdout and no true signal. This illustrates multiple trials and correlated features, not real alpha, backtest returns, or LLM evaluation.

See the [reproduction instructions](README.md#reproduce) and the [session values](sessions.csv).
