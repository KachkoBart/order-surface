# Order Surface · Spread versus visible depth

2022 hourly books for six exchanges and three USDT pairs. Start with the [statistical report](REPORT.md) or the [executed notebook](study.ipynb). [Figure captions and accessible tables](FIGURES.md). [Independent review summary](REVIEW.md).

## Reproduce

Use Python 3.11 and install the research dependencies in an isolated environment. Project workspaces can use the existing locked research environment.

```console
python -m pip install -r requirements.txt
python -m unittest -v test_study
python study.py order-book-data.zip
python figures.py
```

Download the original `order-book-data.zip` to this directory from the [versioned source](https://zenodo.org/records/10600374), or substitute its local path in the command. From the notebook, use the same directory or set `ATHENA_BOOK_ZIP` to the local archive. The scripts verify both archive and protocol hashes. The notebook can execute via Jupyter or with `nbclient` and `ipykernel` using the notebook directory as kernel working directory.

- `outputs/fixed_size_sweeps.csv` has main outcomes and denominators for each policy, size, pair and side, including the candidate venue-count histogram.
- `outputs/liquidity_profiles.csv` gives spread-distance band notional by venue, pair and side, with visible-band span counts.
- `outputs/venues.csv` gives spread quantiles, two-sided and complete depth counts, and membership in winner sets and candidate sets.
- `outputs/block_uncertainty.csv` gives seven-day intervals and the 1- and 14-day dependence checks.
- `outputs/sensitivity.csv` gives the tolerance, venue, unit, depth-cap, time-split and duplicate-price checks.

The generated CSVs contain only aggregates. Use the dataset's source citation independently of the repository's code license. [Zenodo DOI 10.5281/zenodo.10600374](https://zenodo.org/records/10600374), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
