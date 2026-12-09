# Can the Tightest Spread Quote the Cheapest Fixed-Size Sweep?

Order Surface · Statistical report · 2022 Athena snapshots

At a 10,000 USDT-equivalent size, the tightest-spread and cheapest modeled sweep winner sets shared no venue in **24,872 of 52,554 eligible comparisons (47.33%)**. The pointwise 95% seven-day block interval was 45.89%–48.78%. Requiring 20 distinct positive prices on both sides of every one of the 18 books removed 37.15% of hourly labels and moved the pooled result to **47.73%**. Pair-level results ranged from **16.64% for ETH to 79.96% for XRP**. The screen and size determine what can be compared. In particular, at 100,000 equivalent, almost half the comparisons with usable books had no fully covering member of the original narrowest-spread set.

## Market and observation unit

The Athena archive covers spot snapshots for Bequant, Binance, Bitstamp, CEXIO, Huobi and Kraken. All 18 venue-pair series contain every hour label of 2022, for 157,680 rows. BTC, ETH and XRP files all say USDT, while the paper describes USD. This report follows the archive's pair labels. Section 5 of the paper multiplies level prices by volumes to obtain quote notional, which supports using the stored sizes as base units. Exchange-level collection schemas and lot sizes were unavailable. Absolute UTC offsets, source and receive clocks, and freshness of individual books are also unknown. The analysis matches the exact naive labels and performs no time interpolation, quote-currency conversion or trade replay. [Dataset and CC BY 4.0](https://zenodo.org/records/10600374), [Athena methods](https://onlinelibrary.wiley.com/doi/full/10.1002/nem.2266).

We keep positive prices with positive amounts, combine equal-price rows by summing their quantities, and check for a positive spread. A book can have fewer than 20 distinct active prices. There are 156,582 usable two-sided books. Two asset-hour labels have no venue with usable quotes and thus no reference mid. Missing and incomplete books remain in the potential denominator. The audit found all archived prices and volumes compatible with binary32, which can collapse neighboring prices. This numerically limits exact-dollar comparisons at fine scales. Archival spacing can also reflect skipped levels. We use a tolerance sweep in bps and leave original tick size unestimated.

## Estimands and screens

Let `m` be a venue's own top-of-book mid. Relative spread equals `10,000 × (ask − bid) / m`. For each asset and label, reference `r` is the median of all usable venue mids. The same order quantity `Q = N / r` in base units is used on every venue for the quoted size `N`. On the ask or bid ladder, fill the last used level only for the quantity remaining in the hypothetical sweep. The resulting price is modeled VWAP. Score buys by `10,000 × (VWAP − r) / r` and sells by its negative. A lower score is preferable on both sides. Venue fees and other implementation costs are outside the model.

Compute both winner sets on a single set of eligible venues. The set requires a positive spread and enough displayed quantity for `Q` on the relevant side. Comparisons require at least two such venues. Places within 0.01 bps of the minimum score are tied. The primary outcome counts comparisons where the minimum-spread set and the minimum-sweep set are disjoint. A partial overlap means at least one minimum-spread choice is also a sweep winner and at least one choice is outside the sweep-winner tolerance. For regret use the score of the least costly sweep within the spread winner set minus the exact minimum sweep score. The aggregate table also records the more costly choice among near-tied spread winners. Every eligible asset-hour-side counts once.

The strict panel keeps only hourly labels where every book has 20 distinct positive prices on both sides. A pair-specific screen requires that depth only for the six venues of that asset. An all-six-cover screen instead requires enough displayed size on every venue for the relevant side. These are nested screens relative to the two-sided book baseline. They need not have the same asset balance. The rank comparison censors books that do not have enough displayed depth. Before censoring, a separate diagnostic asks whether none of the original narrowest-spread venues could cover the size. Its denominator is every retained observation with at least two usable books.

## Primary result and filter comparison

| Screen at 10,000 equivalent | Eligible | Disjoint | Rate | Mean best-tie regret |
| --- | ---: | ---: | ---: | ---: |
| Two-sided books | 52,554 | 24,872 | 47.33% | 3.70 bps |
| 20 distinct prices each side, all 18 books | 33,036 | 15,768 | 47.73% | 3.38 bps |
| 20 distinct prices each side, six books of this pair | 44,378 | 19,191 | 43.24% | 2.70 bps |
| Six venues cover the size | 48,735 | 23,121 | 47.44% | 3.71 bps |

The paired strict-minus-baseline estimate was +0.40 percentage points, 95% seven-day block interval −0.49 to +1.31 points. On the same strict 5,506 labels, the ETH rate increased from 16.64% to 19.70%, while the XRP rate fell from 79.96% to 78.02%. Those changes can partially offset in the pooled number. The pair-specific screen retains more BTC and ETH labels than XRP and changes the pooled mix. This was a comparison of filters on observed books and leaves outcomes on unavailable books unidentified. The 20-level global rule substantially reduced the sample without materially changing the pooled estimate at the primary size. Its effects differed by asset, by side and across the regret distribution.

| Pair | Buy, disjoint / eligible | Sell, disjoint / eligible | Pooled mismatch rate | Mean best-tie regret |
| --- | ---: | ---: | ---: | ---: |
| BTC/USDT | 3,293 / 8,759 | 4,657 / 8,759 | 45.38% | 0.67 bps |
| ETH/USDT | 1,436 / 8,759 | 1,479 / 8,759 | 16.64% | 0.33 bps |
| XRP/USDT | 6,735 / 8,759 | 7,272 / 8,759 | 79.96% | 10.09 bps |

Across the baseline, best-tie regret had median 0, mean 3.70 bps (block interval 2.89–4.69) and a 95th percentile of 12.45 bps. In the strict panel the 95th percentile was 10.17 bps and the mean change was −0.32 bps (paired seven-day interval −0.81 to +0.13). Selecting the highest cost among near-tied spread winners instead gives mean regret of 5.08 bps in the baseline. Partial overlap accounted for 18,076 eligible baseline comparisons (34.40%). The remaining 18.28% had every spread winner inside the sweep winner set.

## Size, visible depth and missingness

| Size, USDT-equivalent | Comparisons with ≥2 covering venues | Disjoint winners, conditional | All original spread winners too shallow |
| ---: | ---: | ---: | ---: |
| 1,000 | 52,554 | 49.34% | 0.01% |
| 10,000 | 52,554 | 47.33% | 0.44% |
| 25,000 | 52,554 | 42.15% | 8.22% |
| 50,000 | 51,609 | 19.16% | 28.28% |
| 100,000 | 44,532 | 9.68% | 45.56% |

There were 2,196 missing venue-sides (0.70% of the 315,360 possible) and another 1,749 visible venue-sides without enough size at the primary 10,000 target. At 100,000, XRP contributed 10,128 of its 17,520 potential comparisons (57.81%), and just 1.22% of those had disjoint winners. Survivorship under the coverage rule and narrowing of candidate sets are part of that result. A fall in conditional mismatch does not show that the original spread-selected venue covers the larger size or that a larger order has better execution.

For depth in 5, 10, 25 and 50 bps bands around the venue mid, we sum displayed `price × quantity` separately on each side. The profiles show USDT and multiples of 10,000 USDT. An outer price beyond the band is recorded as evidence that the visible ladder spans it. Where the ladder ends inside the band, the displayed notional is a lower bound. For BTC asks within 10 bps, Binance shows median 88,075 USDT and Kraken 209,884 USDT across usable books. The archive demonstrably spans the entire band for only 8 of 8,755 Binance hours and 6,199 of 8,750 Kraken hours. Those two medians describe visible depth under different truncation rates. They do not compare full market depth. [Liquidity profile table](outputs/liquidity_profiles.csv).

## Sensitivity and time dependence

- Using exact equality, 0.01, 0.1 and 0.25 bps ties gives baseline rates of 65.10%, 47.33%, 43.35% and 38.18%. The choice of price tolerance materially changes the headline. None of these thresholds estimates the historical tick sizes.
- Removing one venue at a time gives baseline mismatch rates from 38.19% (Bequant removed) to 46.84% (Bitstamp removed). Mean regret ranges from 1.26 bps (CEXIO removed) to 6.31 bps (Huobi removed). The reference quantity is held fixed. These are sensitivity checks on candidate composition, not estimates of each venue's independent contribution.
- Dropping the seven books with repeated positive prices changes 24,872 disjoint outcomes to 24,871 with the same eligible-cell count. Treating the stored volume as quote notional leaves no eligible BTC or ETH comparisons at the primary size and gives 75.63% among 17,518 XRP comparisons. That stress case changes support and illustrates the stakes of getting units right. It cannot select the correct unit.
- Restricting to venues where one level covers the 10,000 target yields 16,608 comparable cells, with identical scores at the top-1 and top-20 caps up to arithmetic tolerance. Disagreement still occurs in 13.99% of cells. On the analogous top-5 support, both caps give 25.09% among 51,946 cells. Own-mid spread rankings can disagree with common-reference best prices even when the entire amount fits at the best quote. The gap between capped and full samples is not a decomposition of the effect of depth.
- Pooled disagreement was 43.88% for January–June and 50.72% for July–December. Empirical daily lag-1 and lag-7 correlations were 0.686 and 0.538. Across 2,000 joint circular replicates, the one-day, seven-day and fourteen-day intervals for the baseline rate were 46.65%–47.99%, 45.89%–48.78% and 45.34%–49.32%. Each replicate samples day blocks with wraparound, then uses the ratio of resampled disagreements to resampled eligible cells. The strict difference uses the same draws. These pointwise checks preserve within-day and within-block dependence but do not capture all possible year-scale regimes. They are conditional descriptions for a single archival year. [Block table](outputs/block_uncertainty.csv), [Sensitivity table](outputs/sensitivity.csv).

## What the study can establish

The archived price spread and the price of a specified visible sweep answer different questions. The comparison combines spread, relative venue mid, and available price levels, so it cannot assign the disagreement to depth alone. The 2022 panel supports empirical comparisons of archived snapshots under stated rules. It omits the intrahour event stream, deeper prices, historical fees, order priority, queue changes, response latency and order arrival states. The results support neither a claim of executable arbitrage nor a prediction of fills. They also cannot establish causality or millisecond lead–lag.

## Reproduction and attribution

The signed-off direction was implemented in a protocol frozen before market outcomes. SHA-256 `367f97c0bb72a210153cd501530dd7b43daf1505f27b72bdb25c086adab61f96`. The same data hash is checked in the CLI and notebook. Original output files contain aggregate counts, quantiles and winner frequencies, with no snapshot-level records. Transformations include removing zero amounts, combining equal stored prices, matching archive labels and calculating aggregates. [Reproduce the study](README.md), [Notebook](study.ipynb), [Figure captions](FIGURES.md).

Robert Henker, Daniel Atzberger, Jan Ole Vollmer, Willy Scheibel, Jürgen Döllner and Markus Bick (2024), *Order Book Data from Six Crypto-Exchanges*, version 1. [Zenodo DOI 10.5281/zenodo.10600374](https://zenodo.org/records/10600374), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
