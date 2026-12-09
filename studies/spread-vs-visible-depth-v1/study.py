"""Reproduce aggregate Order Surface results directly from the Athena snapshot ZIP."""

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np


HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "protocol.json"
PROTOCOL_SHA256 = "367f97c0bb72a210153cd501530dd7b43daf1505f27b72bdb25c086adab61f96"
ASSETS = ("BTC", "ETH", "XRP")
VENUES = ("Bequant", "Binance", "Bitstamp", "CEXIO", "Huobi", "Kraken")
SIDES = ("buy", "sell")
SIGN = np.array([1.0, -1.0])
BOOK_LIMIT = 20
BP = 10_000.0
MEMBER = re.compile(r"([A-Za-z]+)-(BTC|ETH|XRP)-USDT-(2022(?:0[1-9]|1[0-2])01)-000000\.ndjson")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def frozen_protocol():
    if digest(PROTOCOL) != PROTOCOL_SHA256:
        raise ValueError("Study protocol differs from the frozen specification")
    return json.loads(PROTOCOL.read_text(encoding="utf-8"))


def clean_side(entries, direction):
    quantity_at_price = {}
    duplicate = False
    for entry in entries:
        price, quantity = float(entry["price"]), float(entry["volume"])
        if not np.isfinite(price) or price <= 0 or not np.isfinite(quantity) or quantity < 0:
            raise ValueError(f"Invalid archive price or volume: {entry}")
        if quantity > 0:
            duplicate |= price in quantity_at_price
            quantity_at_price[price] = quantity_at_price.get(price, 0.0) + quantity
    return sorted(quantity_at_price.items(), reverse=direction == "sell"), duplicate


@dataclass
class Books:
    # Arrays use hour, asset, venue, side, level. Cells without depth are zero padded.
    prices: np.ndarray
    amounts: np.ndarray
    counts: np.ndarray
    duplicates: np.ndarray
    mid: np.ndarray
    usable: np.ndarray
    reference: np.ndarray
    spread: np.ndarray


def read_archive(archive_path, config):
    if digest(archive_path) != config["sha256"]:
        raise ValueError("Source ZIP does not match the recorded SHA-256")

    n_hours = config["hours"]
    origin = datetime.fromisoformat(config["start_hour_label"])
    shape = (n_hours, len(ASSETS), len(VENUES))
    prices = np.zeros((*shape, 2, BOOK_LIMIT))
    amounts = np.zeros_like(prices)
    counts = np.zeros((*shape, 2), dtype=np.uint8)
    duplicates = np.zeros(shape, dtype=bool)
    seen = np.zeros(shape, dtype=bool)
    target_members = {
        f"{venue}-{asset}-USDT-2022{month:02}01-000000.ndjson"
        for venue in VENUES for asset in ASSETS for month in range(1, 13)
    }
    with ZipFile(archive_path) as archive:
        if len(archive.namelist()) != len(target_members) or set(archive.namelist()) != target_members:
            raise ValueError("Unexpected archive file inventory")
        for member in archive.namelist():
            venue_name, asset_name, month = MEMBER.fullmatch(member).groups()
            venue, asset = VENUES.index(venue_name), ASSETS.index(asset_name)
            with archive.open(member) as stream:
                for line in stream:
                    row = json.loads(line)
                    label = datetime.fromisoformat(row["timestamp"])
                    elapsed = (label - origin).total_seconds()
                    hour = int(elapsed // 3600)
                    if not (0 <= hour < n_hours and elapsed % 3600 == 0 and label.strftime("%Y%m") == month[:6]):
                        raise ValueError(f"Timestamp outside its expected slot: {row['timestamp']}")
                    if seen[hour, asset, venue]:
                        raise ValueError(f"Duplicate hour label in {member}: {row['timestamp']}")
                    seen[hour, asset, venue] = True
                    for side, key in enumerate(("ask", "bid")):
                        if len(row[key]) > BOOK_LIMIT:
                            raise ValueError(f"Unexpected row depth in {member}")
                        levels, duplicate = clean_side(row[key], SIDES[side])
                        duplicates[hour, asset, venue] |= duplicate
                        counts[hour, asset, venue, side] = len(levels)
                        for level, (price, amount) in enumerate(levels):
                            prices[hour, asset, venue, side, level] = price
                            amounts[hour, asset, venue, side, level] = amount
    if not seen.all():
        raise ValueError("Missing timestamp rows in the version-pinned archive")

    ask, bid = prices[..., 0, 0], prices[..., 1, 0]
    usable = (ask > bid) & (bid > 0)
    mid = np.where(usable, (ask + bid) / 2, np.nan)
    has_quote = usable.any(axis=-1)
    reference = np.full(has_quote.shape, np.nan)
    reference[has_quote] = np.nanmedian(mid[has_quote], axis=-1)
    spread = BP * (ask - bid) / mid
    return Books(prices, amounts, counts, duplicates, mid, usable, reference, spread)


def sweep_vwap(prices, amounts, quantity):
    """Weighted average on the displayed side, NaN when the full quantity is censored."""
    cumulative = np.cumsum(amounts, axis=-1)
    before = cumulative - amounts
    fills = np.clip(quantity[..., None] - before, 0, amounts)
    available = cumulative[..., -1]
    covers = (available > 0) & (available >= quantity * (1 - 1e-12))
    return np.where(covers, np.sum(fills * prices, axis=-1) / quantity, np.nan)


def sweep_scores(books, size, cap=BOOK_LIMIT, quote_volume=False):
    prices = books.prices[..., :cap]
    amounts = books.amounts[..., :cap]
    if quote_volume:
        amounts = np.divide(amounts, prices, out=np.zeros_like(amounts), where=prices > 0)
    ref = books.reference[..., None, None]
    vwap = sweep_vwap(prices, amounts, size / ref)
    score = BP * SIGN * (vwap - ref) / ref
    # All downstream comparison arrays use hour, asset, side, venue.
    return score.swapaxes(-1, -2)


def winner_set(scores, candidates, tolerance):
    best = np.where(candidates, scores, np.inf).min(axis=-1)
    winners = candidates & (scores <= best[..., None] + tolerance)
    return winners, best


@dataclass
class Comparison:
    count_usable: np.ndarray
    count_cover: np.ndarray
    adequate: np.ndarray
    candidates: np.ndarray
    spread_winners: np.ndarray
    sweep_winners: np.ndarray
    disjoint: np.ndarray
    ambiguous: np.ndarray
    no_covered_spread_winner: np.ndarray
    best_regret: np.ndarray
    worst_regret: np.ndarray


def compare(spread_scores, sweep, usable, tolerance, covering_mask=None):
    usable = np.broadcast_to(usable[..., None, :], sweep.shape)
    candidates = usable & np.isfinite(sweep)
    if covering_mask is not None:
        candidates &= covering_mask
    count_cover = candidates.sum(axis=-1)
    count_usable = usable.sum(axis=-1)
    adequate = count_cover >= 2
    spread = spread_scores[..., None, :]
    spread_winners, _ = winner_set(spread, candidates, tolerance)
    sweep_winners, best_sweep = winner_set(sweep, candidates, tolerance)
    surviving = spread_winners & sweep_winners
    disagreement = adequate & ~surviving.any(axis=-1)
    ambiguous = adequate & surviving.any(axis=-1) & (spread_winners & ~sweep_winners).any(axis=-1)
    original_spread_winners, _ = winner_set(spread, usable, tolerance)
    empty_top_spread = (count_usable >= 2) & ~(original_spread_winners & candidates).any(axis=-1)
    lowest = np.where(spread_winners, sweep, np.inf).min(axis=-1)
    highest = np.where(spread_winners, sweep, -np.inf).max(axis=-1)
    safe_best = np.where(adequate, best_sweep, 0)
    low_regret = np.maximum(0, np.where(adequate, lowest, 0) - safe_best)
    high_regret = np.maximum(0, np.where(adequate, highest, 0) - safe_best)
    return Comparison(count_usable, count_cover, adequate, candidates, spread_winners, sweep_winners,
                      disagreement, ambiguous, empty_top_spread, low_regret, high_regret)


def policy_masks(books, outcome):
    lenient = np.ones(outcome.adequate.shape, dtype=bool)
    strict_pair = (books.counts == BOOK_LIMIT).all(axis=(-1, -2)) & books.usable.all(axis=-1)
    strict_global = strict_pair.all(axis=-1)
    return {
        "lenient": lenient,
        "strict_all18": np.broadcast_to(strict_global[:, None, None], lenient.shape),
        "strict_pair6": np.broadcast_to(strict_pair[..., None], lenient.shape),
        "all_six_cover": outcome.count_cover == len(VENUES),
    }


def day_values(values):
    return values.reshape((values.shape[0] // 24, 24, *values.shape[1:])).sum(axis=tuple(range(1, values.ndim + 1)))


def circular_weights(n_days, block_days, replicates, seed):
    rng = np.random.default_rng(seed + block_days)
    starts = rng.integers(0, n_days, size=(replicates, (n_days + block_days - 1) // block_days))
    days = ((starts[..., None] + np.arange(block_days)) % n_days).reshape(replicates, -1)[:, :n_days]
    return np.stack([np.bincount(sample, minlength=n_days) for sample in days]).astype(float)


def resampled_ratios(weights, numerators, denominators):
    sample_den = weights @ denominators
    return np.divide(weights @ numerators, sample_den, out=np.full(len(weights), np.nan), where=sample_den > 0)


def quantile_or_none(values, q):
    values = values[np.isfinite(values)]
    return float(np.quantile(values, q)) if values.size else None


def rate(number, denominator):
    return number / denominator if denominator else None


def slice_cells(mask, asset_index, side_index):
    subset = np.zeros_like(mask)
    subset[:, slice(None) if asset_index is None else asset_index,
           slice(None) if side_index is None else side_index] = True
    return mask & subset


def summarize(outcome, retained, scope, weights=None):
    eligible = retained & outcome.adequate
    usable2 = retained & (outcome.count_usable >= 2)
    n = int(eligible.sum())
    disjoint = int((eligible & outcome.disjoint).sum())
    ambiguous = int((eligible & outcome.ambiguous).sum())
    censor = int((usable2 & outcome.no_covered_spread_winner).sum())
    best = outcome.best_regret[eligible]
    worst = outcome.worst_regret[eligible]
    row = {
        "potential_cells": int(scope.sum()), "retained_cells": int(retained.sum()),
        "two_usable_cells": int(usable2.sum()), "eligible_cells": n,
        "all_six_cover_cells": int((retained & (outcome.count_cover == len(VENUES))).sum()),
        "unusable_venue_sides": int((len(VENUES) - outcome.count_usable)[retained].sum()),
        "censored_venue_sides": int((outcome.count_usable - outcome.count_cover)[retained].sum()),
        "disjoint": disjoint, "disjoint_rate": rate(disjoint, n),
        "ambiguous": ambiguous, "ambiguous_rate": rate(ambiguous, n),
        "no_covered_spread_winner": censor, "no_covered_spread_winner_rate": rate(censor, int(usable2.sum())),
        "mean_best_regret_bps": rate(float(best.sum()), n),
        "median_best_regret_bps": quantile_or_none(best, 0.5),
        "p95_best_regret_bps": quantile_or_none(best, 0.95),
        "mean_worst_regret_bps": rate(float(worst.sum()), n),
    }
    for i in range(len(VENUES) + 1):
        row[f"cover_{i}_venues"] = int((retained & (outcome.count_cover == i)).sum())
    if weights is not None:
        denominator = day_values(eligible.astype(int))
        switch = resampled_ratios(weights, day_values(eligible & outcome.disjoint), denominator)
        regret = resampled_ratios(weights, day_values(outcome.best_regret * eligible), denominator)
        row.update({
            "disjoint_ci_low": quantile_or_none(switch, 0.025), "disjoint_ci_high": quantile_or_none(switch, 0.975),
            "mean_regret_ci_low": quantile_or_none(regret, 0.025), "mean_regret_ci_high": quantile_or_none(regret, 0.975),
        })
    return row


def band_rows(books, policies, bands, primary_size):
    rows = []
    mid = books.mid[..., None, None]
    valid_levels = books.amounts > 0
    distance = BP * np.abs(books.prices - mid) / mid
    farthest = np.where(valid_levels, distance, -np.inf).max(axis=-1)
    notional = books.prices * books.amounts
    for band in bands:
        near = np.where(valid_levels & (distance <= band), notional, 0).sum(axis=-1)
        # A strictly further observed level proves the ordered archive spans this band.
        reaches = farthest > band
        for policy in ("lenient", "strict_all18"):
            for idx_a, asset in enumerate(ASSETS):
                for idx_v, venue in enumerate(VENUES):
                    for idx_s, side in enumerate(SIDES):
                        selected = policies[policy][:, idx_a, idx_s] & books.usable[:, idx_a, idx_v]
                        depth = near[:, idx_a, idx_v, idx_s]
                        complete = selected & reaches[:, idx_a, idx_v, idx_s]
                        rows.append({
                            "policy": policy, "asset": asset, "venue": venue, "side": side, "band_bps": band,
                            "usable_hours": int(selected.sum()), "band_complete_hours": int(complete.sum()),
                            "median_visible_quote": quantile_or_none(depth[selected], 0.5),
                            "p25_visible_quote": quantile_or_none(depth[selected], 0.25),
                            "p75_visible_quote": quantile_or_none(depth[selected], 0.75),
                            "median_visible_as_primary_multiple": quantile_or_none(depth[selected] / primary_size, 0.5),
                            "median_quote_when_spans_band": quantile_or_none(depth[complete], 0.5),
                        })
    return rows


def venue_rows(books, outcome, policies):
    rows = []
    for policy in ("lenient", "strict_all18"):
        for idx_a, asset in enumerate(ASSETS):
            for idx_v, venue in enumerate(VENUES):
                for idx_s, side in enumerate(SIDES):
                    mask = policies[policy][:, idx_a, idx_s]
                    usable = books.usable[:, idx_a, idx_v] & mask
                    scores = books.spread[usable, idx_a, idx_v]
                    eligible = outcome.adequate[:, idx_a, idx_s] & mask
                    pos = (slice(None), idx_a, idx_s, idx_v)
                    rows.append({
                        "policy": policy, "asset": asset, "venue": venue, "side": side,
                        "policy_hours": int(mask.sum()), "usable_hours": int(usable.sum()),
                        "full_distinct_levels_both_hours": int((usable & (books.counts[:, idx_a, idx_v] == BOOK_LIMIT).all(axis=-1)).sum()),
                        "cover_hours": int((mask & outcome.candidates[pos]).sum()),
                        "eligible_hours": int(eligible.sum()),
                        "in_candidate_set": int((eligible & outcome.candidates[pos]).sum()),
                        "in_spread_winner_set": int((eligible & outcome.spread_winners[pos]).sum()),
                        "in_sweep_winner_set": int((eligible & outcome.sweep_winners[pos]).sum()),
                        **{f"spread_p{q}_bps": quantile_or_none(scores, q / 100) for q in (10, 25, 50, 75, 90, 95)},
                    })
    return rows


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(archive, output):
    protocol = frozen_protocol()
    books = read_archive(archive, protocol["archive"])
    config = protocol["comparison"]
    spec = protocol["uncertainty"]
    primary_size = config["primary_quote_notional"]
    primary_tolerance = 0.01
    block_weights = {length: circular_weights(len(books.prices) // 24, length, spec["replicates"], spec["seed"])
                     for length in spec["block_days"]}
    primary_weights = block_weights[spec["primary_block_days"]]
    comparisons = []
    results = {}
    for size in config["quote_notionals"]:
        scores = sweep_scores(books, size)
        expected = compare(books.spread, scores, books.usable, primary_tolerance)
        policies = policy_masks(books, expected)
        if size == primary_size:
            results["primary"] = (scores, expected, policies)
        lenient = policies["lenient"]
        for policy, chosen in policies.items():
            for asset_i, asset in [(None, "all"), *enumerate(ASSETS)]:
                for side_i, side in [(None, "both"), *enumerate(SIDES)]:
                    scope = slice_cells(lenient, asset_i, side_i)
                    retained = chosen & scope
                    comparisons.append({
                        "policy": policy, "asset": asset, "side": side, "size_quote": size,
                        **summarize(expected, retained, scope, primary_weights),
                    })

    baseline_scores, baseline, policies = results["primary"]
    scope = policies["lenient"]
    robustness = []

    def append_variation(label, outcome, parameter, selection=scope):
        # Main policy contrast is duplicated here for the frozen size, separately by asset and side.
        for policy in ("lenient", "strict_all18"):
            for asset_i, asset in [(None, "all"), *enumerate(ASSETS)]:
                for side_i, side in [(None, "both"), *enumerate(SIDES)]:
                    sliced = slice_cells(scope, asset_i, side_i)
                    filter_mask = policies[policy] & sliced & selection
                    if label.startswith("depth_cap_"):
                        coverage = label.split("_", 2)[-1]
                    else:
                        coverage = ""
                    robustness.append({
                        "variation": label, "parameter": parameter, "shared_cap_group": coverage, "policy": policy,
                        "asset": asset, "side": side, **summarize(outcome, filter_mask, sliced),
                    })

    for tolerance in (0.0, 0.01, 0.1, 0.25):
        append_variation("tie_bps", compare(books.spread, baseline_scores, books.usable, tolerance), tolerance)
    for venue_index, venue in enumerate(VENUES):
        available = books.usable.copy()
        available[..., venue_index] = False
        append_variation("leave_venue_out", compare(books.spread, baseline_scores, available, primary_tolerance), venue)
    append_variation("exclude_duplicate_positive_price",
                     compare(books.spread, baseline_scores, books.usable & ~books.duplicates, primary_tolerance), "")
    append_variation("quote_volume_stress",
                     compare(books.spread, sweep_scores(books, primary_size, quote_volume=True), books.usable, primary_tolerance), "")
    early = (np.arange(len(scope)) < 181 * 24)[:, None, None]
    append_variation("half_year", baseline, "Jan-Jun", early)
    append_variation("half_year", baseline, "Jul-Dec", ~early)
    for cap in (1, 5):
        capped = sweep_scores(books, primary_size, cap=cap)
        coverage = np.isfinite(capped) & np.isfinite(baseline_scores)
        append_variation(f"depth_cap_{cap}", compare(books.spread, capped, books.usable, primary_tolerance, coverage), cap)
        append_variation(f"depth_cap_{cap}", compare(books.spread, baseline_scores, books.usable, primary_tolerance, coverage), BOOK_LIMIT)

    dependence = []
    for asset_i, asset in [(None, "all"), *enumerate(ASSETS)]:
        for side_i, side in [(None, "both"), *enumerate(SIDES)]:
            sliced = slice_cells(scope, asset_i, side_i)
            lenient = baseline.adequate & sliced
            strict = lenient & policies["strict_all18"]
            len_num = day_values(baseline.disjoint & lenient)
            len_den = day_values(lenient)
            strict_num = day_values(baseline.disjoint & strict)
            strict_den = day_values(strict)
            len_regret = day_values(baseline.best_regret * lenient)
            strict_regret = day_values(baseline.best_regret * strict)
            daily = np.divide(len_num, len_den, out=np.full(len(len_den), np.nan), where=len_den > 0)
            for days, weights in block_weights.items():
                a = resampled_ratios(weights, len_num, len_den)
                b = resampled_ratios(weights, strict_num, strict_den)
                c = resampled_ratios(weights, len_regret, len_den)
                d = resampled_ratios(weights, strict_regret, strict_den)
                observed = b - a
                dependence.append({
                    "asset": asset, "side": side, "size_quote": primary_size, "block_days": days,
                    "lenient_rate": rate(int(len_num.sum()), int(len_den.sum())),
                    "lenient_ci_low": quantile_or_none(a, 0.025), "lenient_ci_high": quantile_or_none(a, 0.975),
                    "strict_rate": rate(int(strict_num.sum()), int(strict_den.sum())),
                    "strict_ci_low": quantile_or_none(b, 0.025), "strict_ci_high": quantile_or_none(b, 0.975),
                    "strict_minus_lenient_rate": float(strict_num.sum() / strict_den.sum() - len_num.sum() / len_den.sum()),
                    "paired_delta_low": quantile_or_none(observed, 0.025), "paired_delta_high": quantile_or_none(observed, 0.975),
                    "mean_regret_delta_low_bps": quantile_or_none(d - c, 0.025),
                    "mean_regret_delta_high_bps": quantile_or_none(d - c, 0.975),
                    "daily_lag1_corr": float(np.corrcoef(daily[:-1], daily[1:])[0, 1]),
                    "daily_lag7_corr": float(np.corrcoef(daily[:-7], daily[7:])[0, 1]),
                })

    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "fixed_size_sweeps.csv", comparisons)
    write_csv(output / "sensitivity.csv", robustness)
    write_csv(output / "block_uncertainty.csv", dependence)
    write_csv(output / "liquidity_profiles.csv", band_rows(books, policies, protocol["book"]["depth_bands_bps"], primary_size))
    write_csv(output / "venues.csv", venue_rows(books, baseline, policies))
    summary = {
        "archive_sha256": protocol["archive"]["sha256"], "protocol_sha256": PROTOCOL_SHA256,
        "labels": len(books.prices), "snapshot_rows": int(books.usable.size),
        "usable_books": int(books.usable.sum()),
        "asset_hours_without_reference": int((~np.isfinite(books.reference)).sum()),
        "strict_all18_labels": int(policies["strict_all18"][:, 0, 0].sum()),
        "primary_n": primary_size,
        "pooled": {row["policy"]: row for row in comparisons
                   if row["size_quote"] == primary_size and row["asset"] == "all" and row["side"] == "both"},
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Original order-book-data.zip downloaded from Zenodo")
    parser.add_argument("--output", type=Path, default=HERE / "outputs", help="Aggregate output directory")
    options = parser.parse_args()
    result = run(options.archive, options.output)
    print(json.dumps(result, indent=2, allow_nan=False))
