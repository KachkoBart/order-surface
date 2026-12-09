"""Render Order Surface figures using aggregate CSVs only."""

import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter, LogLocator, PercentFormatter
import numpy as np


HERE = Path(__file__).resolve().parent
BRAND, COPPER = "#13292b", "#da956d"
INK, PAPER, CLOUD, GRID = "#172725", "#f5f7f2", "#e2ebe2", "#ccd8cd"
TEAL, WARM, MUTED = "#366858", "#a15438", "#425f55"
ASSETS = ("BTC", "ETH", "XRP")
VENUES = ("Bequant", "Binance", "Bitstamp", "CEXIO", "Huobi", "Kraken")
SIZES = (1000, 10000, 25000, 50000, 100000)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "axes.facecolor": PAPER,
    "axes.labelcolor": INK, "axes.edgecolor": GRID, "xtick.color": MUTED,
    "ytick.color": MUTED, "text.color": INK, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "svg.hashsalt": "order-surface-visible-depth-v1",
})


def load_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def one(rows, **scope):
    return next(row for row in rows if all(row[name] == str(value) for name, value in scope.items()))


def value(row, key):
    return float(row[key]) if row[key] else np.nan


def sheet(title, subtitle, footer, height=7.8):
    fig = plt.figure(figsize=(13.1, height), facecolor=PAPER)
    fig.patches.append(Rectangle((0, 0.938), 1, 0.062, transform=fig.transFigure, color=BRAND))
    fig.patches.append(Rectangle((0.043, 0.963), 0.017, 0.008, transform=fig.transFigure, color=COPPER))
    fig.text(0.072, 0.968, "ORDER SURFACE", color="#e8f2e5", fontweight="bold", fontsize=11, va="center")
    fig.text(0.956, 0.968, "ATHENA  /  MATCHED HOURLY SNAPSHOTS  /  2022", color="#e8f2e5",
             ha="right", fontsize=9.4, va="center")
    fig.text(0.047, 0.882, title, fontfamily="DejaVu Serif", fontsize=26, va="center")
    fig.text(0.048, 0.823, subtitle, fontsize=11.3, color=MUTED, va="center", linespacing=1.45)
    fig.add_artist(plt.Line2D([0.048, 0.952], [0.089, 0.089], color=GRID, lw=1.1, transform=fig.transFigure))
    foot = footer + "\nSource Henker et al., Zenodo 10.5281/zenodo.10600374."
    fig.text(0.048, 0.055, foot, fontsize=9.6, color=MUTED, va="center", linespacing=1.44)
    return fig


def key(fig, x, y, color, style, marker, label):
    positions = [x + 0.0115] if style == "none" else [x, x + 0.023]
    fig.add_artist(plt.Line2D(positions, [y] * len(positions), marker=marker, color=color,
                             linestyle=style, lw=1.8, markersize=5, transform=fig.transFigure))
    fig.text(x + 0.031, y, label, color=INK, fontsize=10.1, va="center")


def save(fig, out, name):
    fig.savefig(out / f"{name}.png", dpi=170, facecolor=PAPER)
    fig.savefig(out / f"{name}.svg", facecolor=PAPER, metadata={"Date": None})
    plt.close(fig)


def size_chart(sweeps, out):
    fig = sheet(
        "The tightest spread often missed the cheapest sweep",
        "Disjoint spread and sweep winners at the same modelled size. The lower panels show the share of all\n"
        "asset-hour-sides with at least two covering venues under each filter.",
        "Buy and sell pooled per pair. Shaded bands are pointwise 95% seven-day circular block intervals for two-sided books.",
    )
    grid = fig.add_gridspec(2, 3, height_ratios=(2.0, 1.1), left=0.091, right=0.946,
                           top=0.704, bottom=0.189, wspace=0.24, hspace=0.24)
    x = np.arange(len(SIZES))
    for index, asset in enumerate(ASSETS):
        top = fig.add_subplot(grid[0, index])
        bottom = fig.add_subplot(grid[1, index], sharex=top)
        for policy, color, style, marker in (
            ("lenient", TEAL, "-", "o"), ("strict_all18", WARM, "--", "s"),
        ):
            rows = [one(sweeps, policy=policy, asset=asset, side="both", size_quote=size) for size in SIZES]
            rate = [value(row, "disjoint_rate") for row in rows]
            support = [value(row, "eligible_cells") / value(row, "potential_cells") for row in rows]
            top.plot(x, rate, color=color, linestyle=style, marker=marker, lw=2.15, markersize=5.5, zorder=3)
            bottom.plot(x, support, color=color, linestyle=style, marker=marker, lw=2, markersize=5, zorder=3)
            if policy == "lenient":
                lo = [value(row, "disjoint_ci_low") for row in rows]
                hi = [value(row, "disjoint_ci_high") for row in rows]
                top.fill_between(x, lo, hi, color=TEAL, alpha=0.17, edgecolor="none", zorder=2)
        top.set_title(f"{asset}/USDT", loc="left", pad=12)
        for ax in (top, bottom):
            ax.set_ylim(0, 1.03)
            ax.set_xlim(-0.17, 4.17)
            ax.set_yticks(np.linspace(0, 1, 5))
            ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
            ax.grid(axis="y", color=GRID, lw=0.75, zorder=1)
            ax.tick_params(axis="both", length=0, labelleft=index == 0)
            ax.axvline(1, color="#bbcdbf", linewidth=1.15, zorder=1)
        top.tick_params(labelbottom=False)
        bottom.set_xticks(x, ["1k", "10k", "25k", "50k", "100k"])
        if index == 0:
            top.set_ylabel("Disjoint winners")
            bottom.set_ylabel("Share eligible")
    fig.text(0.49, 0.125, "Quote-equivalent size (USDT)", fontsize=11.2, color=MUTED, ha="center")
    key(fig, 0.642, 0.768, TEAL, "-", "o", "Two-sided books")
    key(fig, 0.804, 0.768, WARM, "--", "s", "20 levels × 18 books")
    save(fig, out, "size-and-coverage")


def depth_chart(venues, bands, out):
    fig = sheet(
        "Spread and nearby depth tell different stories",
        "Relative spread and visible notional within 10 bps, each against the venue’s own mid. Depth is expressed\n"
        "in multiples of the 10,000 USDT reference size.",
        "Spread markers show median and middle 50%. Depth markers show medians. Open markers at left denote zero.\n"
        "The archived book can stop inside the 10 bps band.",
        height=8.6,
    )
    grid = fig.add_gridspec(3, 2, left=0.153, right=0.94, top=0.701, bottom=0.177,
                           width_ratios=(1, 1.27), wspace=0.14, hspace=0.48)
    full_spreads = [row for row in venues if row["policy"] == "lenient" and row["side"] == "sell"]
    spread_min = 10 ** np.floor(np.log10(min(value(row, "spread_p25_bps") for row in full_spreads)))
    spread_max = max(value(row, "spread_p75_bps") for row in full_spreads) * 1.4
    points = [value(row, "median_visible_as_primary_multiple") for row in bands
              if row["policy"] == "lenient" and row["band_bps"] == "10"]
    multiple_min = 10 ** np.floor(np.log10(min(n for n in points if n > 0)) - 0.25)
    multiple_max = 10 ** np.ceil(np.log10(max(points)) + 0.04)
    for index, asset in enumerate(ASSETS):
        spread_ax, depth_ax = fig.add_subplot(grid[index, 0]), fig.add_subplot(grid[index, 1])
        vertical = np.arange(len(VENUES))[::-1]
        spread_ax.text(-0.167, 1.045, f"{asset}/USDT", transform=spread_ax.transAxes, fontweight="bold",
                       fontsize=10.7, ha="right")
        for y, venue in zip(vertical, VENUES):
            row = one(venues, policy="lenient", asset=asset, venue=venue, side="sell")
            lo, mid, hi = [value(row, f"spread_p{q}_bps") for q in (25, 50, 75)]
            spread_ax.plot([lo, hi], [y, y], color=TEAL, lw=2.4, zorder=3)
            spread_ax.plot(mid, y, color=BRAND, marker="o", markersize=4.5, zorder=4)
            for side, offset, color, marker in (("sell", -0.15, TEAL, "o"), ("buy", 0.15, WARM, "D")):
                row = one(bands, policy="lenient", asset=asset, venue=venue, side=side, band_bps=10)
                med = value(row, "median_visible_as_primary_multiple")
                x = multiple_min * 1.33 if med == 0 else med
                depth_ax.plot(x, y + offset, color=color, marker=marker, lw=0, markersize=5.1,
                              markerfacecolor=PAPER if med == 0 else color, zorder=4)
        spread_ax.set_xlim(spread_min, spread_max)
        depth_ax.set_xlim(multiple_min, multiple_max)
        depth_ax.axvline(1, linestyle="--", color=MUTED, alpha=0.72, lw=1.1)
        spread_ax.set_yticks(vertical, VENUES)
        depth_ax.set_yticks(vertical, [""] * len(VENUES))
        for ax in (spread_ax, depth_ax):
            ax.set_ylim(-0.57, len(VENUES) - 0.43)
            ax.set_xscale("log")
            ax.xaxis.set_major_locator(LogLocator(base=10, numticks=9))
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}"))
            ax.grid(axis="x", color=GRID, lw=0.75, zorder=0)
            ax.tick_params(axis="both", which="both", length=0, labelbottom=index == 2)
            ax.tick_params(axis="y", labelsize=9.5)
        if index == 0:
            spread_ax.set_title("Relative spread (bps)", loc="left", pad=14, fontsize=12)
            depth_ax.set_title("Visible depth (multiples of 10k USDT)", loc="left", pad=14, fontsize=12)
    key(fig, 0.766, 0.765, TEAL, "none", "o", "Bid")
    key(fig, 0.837, 0.765, WARM, "none", "D", "Ask")
    save(fig, out, "spread-depth-profiles")


def filter_chart(blocks, summary, out):
    n_all, n_full = summary["labels"], summary["strict_all18_labels"]
    fig = sheet(
        "The 20-level rule drops 37% of the hours",
        f"Only {n_full:,} of {n_all:,} hour labels have 20 distinct positive price levels on both sides of every book.\n"
        "The arrows and intervals show how the disagreement rate changes on that subset.",
        "At 10,000 USDT-equivalent. The right-hand intervals are paired 95% seven-day circular block intervals.",
    )
    ax = fig.add_axes([0.165, 0.205, 0.392, 0.483])
    delta = fig.add_axes([0.638, 0.205, 0.307, 0.483], sharey=ax)
    groups = [
        ("all", "both", "All pairs / sides"),
        ("BTC", "buy", "BTC buy"), ("BTC", "sell", "BTC sell"),
        ("ETH", "buy", "ETH buy"), ("ETH", "sell", "ETH sell"),
        ("XRP", "buy", "XRP buy"), ("XRP", "sell", "XRP sell"),
    ]
    vals = []
    for y, (asset, side, _) in zip(range(len(groups))[::-1], groups):
        row = one(blocks, asset=asset, side=side, block_days=7)
        a, b = value(row, "lenient_rate"), value(row, "strict_rate")
        d = value(row, "strict_minus_lenient_rate") * 100
        lo, hi = (value(row, k) * 100 for k in ("paired_delta_low", "paired_delta_high"))
        vals.extend([abs(d), abs(lo), abs(hi)])
        ax.annotate("", xy=(b, y), xytext=(a, y), arrowprops={"arrowstyle": "->", "color": GRID, "lw": 2})
        ax.plot(a, y, color=TEAL, marker="o", ms=6.6, zorder=4)
        ax.plot(b, y, color=WARM, marker="s", ms=5.5, zorder=5)
        delta.plot([lo, hi], [y, y], color=TEAL, lw=2.2, zorder=3)
        delta.plot(d, y, color=WARM, marker="D", ms=5, zorder=4)
    for panel in (ax, delta):
        panel.set_ylim(-0.6, len(groups) - 0.38)
        panel.axhspan(5.55, 6.62, color=CLOUD, zorder=0)
        panel.grid(axis="x", color=GRID, lw=0.75, zorder=1)
        panel.tick_params(axis="both", length=0)
    ax.set_title("Disjoint spread and sweep winners", loc="left", pad=12, fontsize=12)
    ax.set_yticks(np.arange(len(groups))[::-1], [label for _, _, label in groups])
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    delta.set_title("Change under 20-level filter", loc="left", pad=12, fontsize=12)
    extent = max(2, np.ceil(max(vals) + .35))
    delta.set_xlim(-extent, extent)
    delta.axvline(0, color=MUTED, ls="--", lw=1.1)
    delta.tick_params(labelleft=False)
    delta.set_xlabel("Percentage points", labelpad=10)
    key(fig, 0.167, 0.752, TEAL, "none", "o", "Two-sided books")
    key(fig, 0.35, 0.752, WARM, "none", "s", "20 levels × 18 books")
    save(fig, out, "filter-sensitivity")


def render(output, destination):
    destination.mkdir(parents=True, exist_ok=True)
    summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
    size_chart(load_rows(output / "fixed_size_sweeps.csv"), destination)
    depth_chart(load_rows(output / "venues.csv"), load_rows(output / "liquidity_profiles.csv"), destination)
    filter_chart(load_rows(output / "block_uncertainty.csv"), summary, destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "outputs")
    parser.add_argument("--destination", type=Path, default=HERE / "figures")
    args = parser.parse_args()
    render(args.output, args.destination)
