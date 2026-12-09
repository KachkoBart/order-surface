"""Compare global rotation with count-preserving conditional interval jitter."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from random import Random

from study import coincidence, events, jittered, wilson

REFERENCE = "https://pubmed.ncbi.nlm.nih.gov/22031767/"
PAPER = "https://arxiv.org/abs/2612.11615v1"


def resample_counts(counts, block, rng):
    return [index * block + rng.randrange(block) for index, count in sorted(counts.items()) for _ in range(count)]


def compare(cfg):
    rows = []
    horizon = 1000 * cfg["seconds"]
    samples = 79
    for regime_index, regime in enumerate(cfg["regimes"]):
        for rep in range(cfg["sessions"]):
            factory = Random(cfg["seed"] + rep * 20 + regime_index)
            a, b = events(factory, regime, cfg)
            for jitter in cfg["jitter_ms"]:
                perturb = Random(82000 + rep * 25 + regime_index + jitter * 2)
                left, right = [jittered(s, jitter, perturb, horizon) for s in (a, b)]
                for block in (250, 1000):
                    counts = Counter(v // block for v in right)
                    reference = Random(663000 + rep * 400 + regime_index * 10 + jitter + block)
                    null = [resample_counts(counts, block, reference) for _ in range(samples)]
                    offsets = reference.sample(range(1, horizon // max(cfg["bin_ms"])), samples)
                    for width in (1, 10, 25, 50):
                        n = horizon // width
                        left_bins, observed_bins = [v // width for v in left], {v // width for v in right}
                        observed = coincidence(left_bins, observed_bins, 0, n)
                        shift = sum(coincidence(left_bins, observed_bins, o * (max(cfg["bin_ms"]) // width), n) >= observed
                                    for o in offsets)
                        conditional = sum(coincidence(left_bins, {v // width for v in draw}, 0, n) >= observed for draw in null)
                        rows.append({"regime": regime, "replicate": rep, "jitter_ms": jitter, "width_ms": width, "block_ms": block,
                                     "rotation_p": (1 + shift) / (samples + 1), "conditional_p": (1 + conditional) / (samples + 1)})
    return rows


def display(rows, output):
    from matplotlib.figure import Figure

    order = ["independent", "shared-intensity", "synchronous", "delayed"]
    main = [row for row in rows if row["width_ms"] == 25 and row["jitter_ms"] == 0 and row["block_ms"] == 250]
    lines = []
    fig = Figure(figsize=(8, 4.1), layout="constrained", facecolor="#f5f9f9")
    axis = fig.subplots()
    for config, column, offset, color, marker in (("Global rotation", "rotation_p", -.13, "#824b39", "o"),
                                                  ("Condition on 250 ms counts", "conditional_p", .13, "#19675c", "s")):
        xs, bounds = [], [[], []]
        for regime in order:
            group = [row for row in main if row["regime"] == regime]
            count = sum(row[column] <= .05 for row in group)
            rate = count / len(group)
            low, high = wilson(count, len(group))
            xs.append(rate * 100)
            bounds[0].append((rate - low) * 100)
            bounds[1].append((high - rate) * 100)
            lines.append({"regime": regime, "method": config, "rejections": count, "n": len(group), "low": low, "high": high})
        axis.errorbar(xs, [i + offset for i in range(len(order))], xerr=bounds, fmt=marker, capsize=4, color=color, label=config)
    axis.set(yticks=range(len(order)), yticklabels=order, xlabel="Sessions rejecting at α = 0.05 (%)", xlim=(-1, 105))
    axis.invert_yaxis()
    axis.axvline(5, color="#748990", linestyle="--", linewidth=1)
    axis.set_title("A null that preserves local event counts · 25 ms bins", loc="left")
    axis.grid(axis="x", alpha=.18)
    axis.legend(loc="center", bbox_to_anchor=(.49, .5), frameon=False)
    fig.savefig(output / "clock-conditional.png", dpi=170)
    return lines


def execute(original, output):
    cfg = json.loads((original / "protocol.json").read_text(encoding="utf-8"))
    output.mkdir(exist_ok=True)
    rows = compare(cfg)
    assert len(rows) == len({tuple(row[k] for k in ("regime", "replicate", "jitter_ms", "width_ms", "block_ms")) for row in rows})
    with (output / "sessions.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    table = display(rows, output)
    (output / "primary.json").write_text(json.dumps(table, ensure_ascii=False, sort_keys=True, allow_nan=False), encoding="utf-8")
    initial = json.loads((original / "summary.json").read_text(encoding="utf-8"))
    counts = {(r["regime"], r["width_ms"], r["jitter_ms"]): round(r["shift_rate"] * r["sessions"]) for r in initial}
    assert [counts[(kind, 25, 0)] for kind in ("independent", "shared-intensity")] == [5, 76]
    main = "\n".join(f"| {r['regime']} | {r['method']} | {r['rejections']}/{r['n']} | "
                     f"{100*r['low']:.1f}–{100*r['high']:.1f}% |" for r in table)
    report = (
        "# Which null for timestamp coincidences?\n\n"
        "The base study rejected at the naive threshold in 80/80 independent stationary sessions. "
        "Global rotation rejected in 5/80 of these sessions and 76/80 sessions with a shared fixed burst. "
        "The two streams have independent realizations because their shared intensity schedule is fixed. "
        "If that schedule were random, conditional independence would not imply marginal independence. "
        f"The motivating common-shock model is described by [Deschatre, Gruet and Hoffmann]({PAPER}).\n\n"
        "Global rotation assumes that the phase of B relative to A is invariant on the circle. "
        "The conditional null instead treats B's positions as uniform within fixed windows given their counts. "
        "That conditional generator matches the synthetic null for Poisson streams with intensity constant "
        f"inside each window. [Interval jitter]({REFERENCE})\n\n"
        "This supplemental run uses 79 surrogates and the plus-one p-value correction. Rotations are "
        "sampled on a common 50 ms grid. The primary slice uses 25 ms bins and 250 ms windows, with no added "
        "timestamp jitter. The pointwise Wilson intervals describe rejection rates across independent sessions.\n\n"
        "| Regime | Test | Rejections | 95% CI |\n| --- | --- | ---: | ---: |\n" + main +
        "\n\nThe sensitivity sweep uses 1, 10, 25 and 50 ms bins, 250 and 1,000 ms windows, and optional "
        "timestamp jitter of ±4 ms. These comparisons are descriptive and the intervals are pointwise. "
        "Intensity changes within a window, event history, or a latent shared rate can invalidate the conditional "
        "null. The reported rates characterize the synthetic processes.\n"
    )
    (output / "REVIEW.md").write_text(report, encoding="utf-8")
    names = ("sessions.csv", "primary.json", "clock-conditional.png", "REVIEW.md")
    hashes = {name: hashlib.sha256((output / name).read_bytes()).hexdigest() for name in names}
    manifest = {"source": PAPER, "protocol": cfg, "rows": len(rows), "sha256": hashes}
    (output / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    return {"rows": len(rows), "primary": table}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    original = Path(__file__).resolve().parent
    print(json.dumps(execute(original, args.output or original / 'conditional-replay'), ensure_ascii=True))
