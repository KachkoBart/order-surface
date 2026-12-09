"""Measure in-sample selection inflation under an independent target."""

import json
import sys

import numpy as np


def pearson_by_column(features, target):
    features = features - features.mean(axis=0)
    target = target - target.mean()
    scale = np.sqrt(np.square(features).sum(axis=0) * np.square(target).sum())
    return (features.T @ target) / scale


def measure(rng, candidate_count, feature_correlation):
    noise = rng.standard_normal((512, 128))
    shared = rng.standard_normal(512)[:, None]
    target = rng.standard_normal(512)
    features = np.sqrt(feature_correlation) * shared + np.sqrt(1 - feature_correlation) * noise
    candidates = features[:, :candidate_count]
    train = pearson_by_column(candidates[:256], target[:256])
    holdout = pearson_by_column(candidates[256:], target[256:])
    chosen = np.argmax(np.abs(train))
    gaps = np.abs(train) - np.abs(holdout)
    return gaps[chosen], gaps[0]


def run(config):
    rows = []
    for factor in config["factors"]:
        for index in range(config["replicates"]):
            rng = np.random.default_rng(np.random.SeedSequence([config["seed"], index]))
            metric, baseline = measure(rng, factor["candidate_count"], factor["feature_correlation"])
            rows.append({
                "factor": factor["label"],
                "replicate": index,
                "metric": float(metric),
                "baseline": float(baseline),
            })
    return rows


if __name__ == "__main__":
    print(json.dumps(run(json.load(sys.stdin)), allow_nan=False))
