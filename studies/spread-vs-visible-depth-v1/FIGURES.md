# Figure captions and accessibility text

All figures use 2022 hourly Athena snapshots. [Versioned Zenodo deposit](https://zenodo.org/records/10600374).

## Size and coverage

![Six panels show mismatch and eligibility by size. At 10,000, XRP has about 80% mismatch, BTC 45%, and ETH 17%. At 100,000, eligibility falls most for XRP.](figures/size-and-coverage.png)

The upper panels show the share of eligible comparisons in which the sets of tightest-spread and cheapest modelled sweep venues do not intersect. The lower panels show eligibility as a share of all 17,520 potential asset-hour-sides per pair. The solid line keeps two-sided books and compares at least two venues with enough displayed size. The dashed line also requires 20 distinct positive prices on both sides of all 18 books. Shading gives pointwise 95% circular seven-day block intervals for the solid line. [Accessible data table](outputs/fixed_size_sweeps.csv).

## Spread and nearby depth

![For six venues and three assets, the left panels show spread distributions and the right panels show median bid and ask notional within 10 bps. The tightest median spread and largest nearby visible size can occur at different venues.](figures/spread-depth-profiles.png)

Each row uses an individual venue's usable two-sided books across 2022. Spread markers show the median and the middle 50%. Depth markers show median displayed notional within 10 bps of the venue’s own mid, scaled by 10,000 USDT. The left-edge open markers denote zero, shown apart from the positive logarithmic scale. If the top-20 book ends inside the band, the displayed amount is a lower bound. [Spreads and per-venue support](outputs/venues.csv), [Depth and band coverage](outputs/liquidity_profiles.csv).

## Complete-book filter

![Seven rows compare disagreement rates before and after filtering. Overall disagreement shifts by plus 0.40 percentage points. ETH sell shifts up by 3.73 points and XRP sell down by 2.37.](figures/filter-sensitivity.png)

At 10,000 equivalent, the 20-level screen retains 5,506 of 8,760 labels. A circle marks the baseline and a square marks the subset. The right-hand panel shows strict minus baseline percentage-point differences and pointwise paired 95% seven-day circular block intervals. [Accessible data table](outputs/block_uncertainty.csv).
