"""Independent synthetic experiment. No connection to markets, models or trading code."""

import csv
import math
import random
from collections import defaultdict
from statistics import mean

FIELDS = ("session", "regime", "width_ms", "jitter_ms", "n_a", "n_b", "matches", "share", "p_shift",
          "naive_reject", "shift_reject")


def arrivals(rng, start, stop, rate):
    instant = start + rng.expovariate(rate)
    times = []
    while instant < stop:
        times.append(int(instant * 1000))
        instant += rng.expovariate(rate)
    return times


def events(rng, regime, cfg):
    end = cfg["seconds"]
    rate = cfg["base_rate"]
    if regime == "shared-intensity":
        # Independent paths with the same deterministic activity burst.
        intervals = ((0, 3, rate / 4), (3, 5, rate * 3), (5, end, rate / 4))
        return tuple(sum((arrivals(rng, a, b, r) for a, b, r in intervals), []) for _ in range(2))
    streams = [arrivals(rng, 0, end, rate) for _ in range(2)]
    if regime == "independent":
        return streams
    shared = arrivals(rng, 0, end, cfg["shared_rate"])
    streams[0].extend(shared)
    lag = cfg["delay_ms"] if regime == "delayed" else 0
    streams[1].extend(t + lag for t in shared if t + lag < end * 1000)
    return streams


def jittered(values, jitter, rng, end):
    if jitter:
        return [min(end - 1, max(0, x + rng.randint(-jitter, jitter))) for x in values]
    return values


def coincidence(left, right, shift, bins):
    return sum((index - shift) % bins in right for index in left)


def compute(cfg):
    rows, raster = [], []
    end = cfg["seconds"] * 1000
    for session in range(cfg["sessions"]):
        for index, regime in enumerate(cfg["regimes"]):
            rng = random.Random(cfg["seed"] + session * 20 + index)
            stream_a, stream_b = events(rng, regime, cfg)
            if session == 0:
                raster.extend((regime, label, t) for label, stream in zip("AB", (stream_a, stream_b)) for t in sorted(stream))
            for jitter in cfg["jitter_ms"]:
                a, b = (jittered(stream, jitter, rng, end) for stream in (stream_a, stream_b))
                for width in cfg["bin_ms"]:
                    bins = end // width
                    a_bins, b_bins = [t // width for t in a], {t // width for t in b}
                    matches = coincidence(a_bins, b_bins, 0, bins)
                    share = matches / len(a)
                    offsets = rng.sample(range(1, bins), cfg["rotations"])
                    null = sum(coincidence(a_bins, b_bins, offset, bins) >= matches for offset in offsets)
                    pvalue = (1 + null) / (1 + cfg["rotations"])
                    rows.append({
                        "session": session, "regime": regime, "width_ms": width, "jitter_ms": jitter,
                        "n_a": len(a), "n_b": len(b), "matches": matches, "share": share, "p_shift": pvalue,
                        "naive_reject": int(share >= cfg["naive_threshold"]), "shift_reject": int(pvalue <= cfg["alpha"]),
                    })
    return rows, raster


def wilson(successes, n):
    p = successes / n
    z = 1.959963984540054
    denominator = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denominator
    lower = 0.0 if successes == 0 else max(0, center - half)
    upper = 1.0 if successes == n else min(1, center + half)
    return [lower, upper]


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["regime"], row["width_ms"], row["jitter_ms"])].append(row)
    return [
        {"regime": regime, "width_ms": width, "jitter_ms": jitter, "sessions": len(group),
         "mean_share": mean(row["share"] for row in group),
         "naive_rate": mean(row["naive_reject"] for row in group),
         "shift_rate": mean(row["shift_reject"] for row in group),
         "shift_ci": wilson(sum(row["shift_reject"] for row in group), len(group))}
        for (regime, width, jitter), group in sorted(groups.items())
    ]


def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
