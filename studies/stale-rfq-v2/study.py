"""Measure missed inventory breaches when snapshots are stale."""

import json
import sys

import numpy as np


def measure(rng, lag_events, persistence):
    arrivals = rng.standard_normal(900)
    for index in range(1, len(arrivals)):
        arrivals[index] += persistence * arrivals[index - 1]
    inventory = np.cumsum(np.sign(arrivals))
    previous = np.maximum(0, np.arange(len(inventory)) - lag_events)
    breach = np.abs(inventory) >= 6
    missed = breach & (np.abs(inventory[previous]) < 6)
    return missed.mean(), 0.0


def run(config):
    rows = []
    for factor in config["factors"]:
        for index in range(config["replicates"]):
            rng = np.random.default_rng(np.random.SeedSequence([config["seed"], index]))
            metric, baseline = measure(rng, factor["lag_events"], factor["persistence"])
            rows.append({
                "factor": factor["label"],
                "replicate": index,
                "metric": float(metric),
                "baseline": float(baseline),
            })
    return rows


if __name__ == "__main__":
    print(json.dumps(run(json.load(sys.stdin)), allow_nan=False))
