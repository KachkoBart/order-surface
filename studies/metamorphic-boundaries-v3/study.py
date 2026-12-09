"""Compare fixed-budget test suites on three seeded pricing defects."""

import json
import sys

import numpy as np


def detects_defect(inputs, mutation_family):
    match mutation_family:
        case 0:
            defective = inputs == 0
        case 1:
            defective = inputs < 0.004
        case 2:
            defective = (inputs > 0.48) & (inputs < 0.50)
        case _:
            raise ValueError("Unknown mutation family")

    reference = np.exp(-0.04 * inputs)
    mutated = np.where(defective, reference + 0.02, reference)
    return np.any(np.abs(mutated - reference) > 0.0001)


def measure(rng, boundary_draws, mutation_family):
    uniform = rng.random(64)
    trace = rng.random(64)
    probes = np.where(trace < 0.33, 0, np.where(trace < 0.66, 0.002, 0.00001))
    modified = uniform.copy()
    modified[:boundary_draws] = probes[:boundary_draws]
    return detects_defect(modified, mutation_family), detects_defect(uniform, mutation_family)


def run(config):
    rows = []
    for factor in config["factors"]:
        for index in range(config["replicates"]):
            rng = np.random.default_rng(np.random.SeedSequence([config["seed"], index]))
            metric, baseline = measure(rng, factor["boundary_draws"], factor["mutation_family"])
            rows.append({
                "factor": factor["label"],
                "replicate": index,
                "metric": float(metric),
                "baseline": float(baseline),
            })
    return rows


if __name__ == "__main__":
    print(json.dumps(run(json.load(sys.stdin)), allow_nan=False))
