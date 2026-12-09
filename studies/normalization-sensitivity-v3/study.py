"""Measure sign disagreements between equal and order-size weights."""

import json
import sys

import numpy as np


def measure(rng, size_dispersion, cost_coupling):
    standard_log_size = rng.standard_normal(400)
    size = np.exp(size_dispersion * standard_log_size)
    cost_difference = 0.02 + rng.standard_normal(400) + cost_coupling * standard_log_size
    equal_weighted = cost_difference.mean()
    size_weighted = np.sum(cost_difference * size) / np.sum(size)
    return np.sign(equal_weighted) != np.sign(size_weighted), 0.0


def run(config):
    rows = []
    for factor in config["factors"]:
        for index in range(config["replicates"]):
            rng = np.random.default_rng(np.random.SeedSequence([config["seed"], index]))
            metric, baseline = measure(rng, factor["size_dispersion"], factor["cost_coupling"])
            rows.append({
                "factor": factor["label"],
                "replicate": index,
                "metric": float(metric),
                "baseline": float(baseline),
            })
    return rows


if __name__ == "__main__":
    print(json.dumps(run(json.load(sys.stdin)), allow_nan=False))
