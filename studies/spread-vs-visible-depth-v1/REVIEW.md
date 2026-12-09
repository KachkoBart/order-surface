# Independent review summary

PASS for the descriptive spread-versus-depth comparison on the 2022 Athena snapshots. Independent code streamed the original ZIP, checked all 216 members and 18 hourly series, verified archive and protocol hashes, and reproduced every exported policy × pair × side × size row. It checked 1,550 raw sequential sweeps against cumulative book walks and reproduced the pooled 1-, 7-, and 14-day block intervals.

The review confirms 24,872 of 52,554 disagreements at 10,000 USDT-equivalent under the broad rule and 15,768 of 33,036 under the all-18-both-sides-20-level rule. The paired seven-day interval for the difference runs from −0.49 to +1.31 percentage points. The tie tolerance, unit convention, depth cap, side, pair and eligibility make material differences to interpretation. Hour labels lack offsets and the archive omits actual executions, unseen deeper liquidity, fees and changes between snapshots.

[Methods and limits](REPORT.md) · [Aggregate intervals](outputs/block_uncertainty.csv) · [Source](https://doi.org/10.5281/zenodo.10600374).
