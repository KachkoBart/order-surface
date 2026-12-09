# Order Surface

![Order Surface banner. Two independent synthetic event streams share a fixed burst from three to five seconds.](assets/order-surface-banner.png)

*Exploring the mechanics of financial markets.*

Order Surface is an independent research project on market microstructure, quantitative methods, and trading systems engineering. Five synthetic studies isolate event clocks, RFQ inventory, pricing-library tests, feature selection, and execution-cost aggregation. The empirical study applies a fixed spread-and-depth protocol to openly deposited hourly books.

## Studies

| Study | What the study found | Reproduce |
| --- | --- | --- |
| [Spread versus visible depth](studies/spread-vs-visible-depth-v1/README.md) | In 24,872 of 52,554 eligible comparisons at 10,000 USDT-equivalent, the narrowest spread and cheapest visible sweep had disjoint winner sets. | [Notebook](studies/spread-vs-visible-depth-v1/study.ipynb) · [Results](studies/spread-vs-visible-depth-v1/REPORT.md) |
| [A common burst can look like a common shock](studies/clock-aggregation-v1/README.md) | With independent streams sharing a fixed activity burst, circular shifts rejected in 79/80 sessions. Resampling within 250 ms windows rejected in 4/80. | [Notebook](studies/clock-aggregation-v1/clock-research.ipynb) · [Substack](https://viktor429457.substack.com/p/a-common-burst-can-look-like-a-common) |
| [Stale RFQ inventory snapshots](studies/stale-rfq-v2/README.md) | With a 30-event lag and zero persistence, 10.3% of all snapshots missed a contemporaneous inventory breach on average. | [Notebook](studies/stale-rfq-v2/research.ipynb) · [Results](studies/stale-rfq-v2/REPORT.md) |
| [Boundary testing at a fixed query budget](studies/metamorphic-boundaries-v3/README.md) | Replacing 16 of 64 uniform draws with boundary draws raised detection of the exact-zero defect from 0/80 to 80/80 and lowered detection of an interior defect from 61/80 to 52/80. | [Notebook](studies/metamorphic-boundaries-v3/research.ipynb) · [Results](studies/metamorphic-boundaries-v3/REPORT.md) |
| [How search budget inflates in-sample correlation](studies/selection-budget-v3/README.md) | Selecting the best of 128 independent noise features produced an average absolute train-to-holdout correlation gap of 0.1203. At feature correlation 0.95, the gap was 0.0280. | [Notebook](studies/selection-budget-v3/research.ipynb) · [Results](studies/selection-budget-v3/REPORT.md) |
| [When order sizes reverse an execution-cost comparison](studies/normalization-sensitivity-v3/README.md) | Size weighting and equal weighting picked opposite winners in 30/80 simulations at log-size dispersion 0.9 and coupling 0.25. Equal order sizes gave 0/80 disagreements. | [Notebook](studies/normalization-sensitivity-v3/research.ipynb) · [Results](studies/normalization-sensitivity-v3/REPORT.md) |

![Rejection rates for global rotation and count-preserving resampling in four synthetic regimes.](studies/clock-aggregation-v1/clock-conditional.png)

0.05 is the nominal rejection rate. Conditioning on local counts cut false rejections under the shared burst and also reduced sensitivity to the delayed dependence, from 57/80 to 32/80. The study includes a [two-second event raster](studies/clock-aggregation-v1/clock-raster.gif), the [full sensitivity grid](studies/clock-aggregation-v1/conditional-sessions.csv), and pointwise [Wilson intervals](studies/clock-aggregation-v1/REVIEW.md).

## Run the experiments

Use Python 3.11 and [uv](https://docs.astral.sh/uv/getting-started/installation/). From the repository root, run:

```sh
uv sync --locked --group notebooks
uv run --locked --no-sync python -m unittest discover -s tests -v
```

The tests regenerate all five synthetic studies from their recorded seeds, compare numeric results with the checked-in files, execute the five notebooks, and verify file checksums and local documentation links. A separate step runs the empirical study’s regression checks without the upstream archive. Set ATHENA_BOOK_ZIP to the original ZIP to execute the empirical notebook in the packaging tests. See [reproduction and data provenance](docs/reproduction.md) for individual runs, numeric tolerances, and the figure inputs.

## Sources and limitations

Each study cites its motivating literature and defines the statistic, sample, and limits. Synthetic packages include their generators and session data. The empirical package includes aggregate results and a checksum-verified recipe for the source archive. See the [research index](docs/research-index.md) for scientific references and published articles. Synthetic effects describe the respective generators. The empirical rates describe visible book snapshots from 2022 and the stated venue and size filters.

[Substack](https://viktor429457.substack.com/) · [X](https://x.com/ViktorShvetsHFT) · [Citation](CITATION.cff) · [Contributing](CONTRIBUTING.md) · [Licensing](LICENSES.md)


## Follow the research

- [Order Surface on Substack](https://viktor429457.substack.com/) for articles and research notes.
- [Viktor Shvets on GitHub](https://github.com/KachkoBart) for public code.
- [@ViktorShvetsHFT on X](https://x.com/ViktorShvetsHFT) for short research updates.
- [Viktor Shvetc on LinkedIn](https://www.linkedin.com/in/viktor-shvetc-ai/) for my professional profile.
