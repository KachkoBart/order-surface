"""Replay the study entry points and compare results with published evidence."""

import csv
import importlib.util
import json
import math
import subprocess
import sys
import tempfile
import unittest
from itertools import groupby
from pathlib import Path
from random import Random
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ROOT / "studies"
CLOCK = STUDIES / "clock-aggregation-v1"
NUMPY_STUDIES = (
    "metamorphic-boundaries-v3",
    "normalization-sensitivity-v3",
    "selection-budget-v3",
    "stale-rfq-v2",
)


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def paired_interval(differences, group_index):
    rng = Random(47231 + group_index)
    samples = sorted(mean(rng.choices(differences, k=len(differences))) for _ in range(800))
    return samples[20], samples[779]


class ReproductionTests(unittest.TestCase):
    def test_clock_base(self):
        spec = importlib.util.spec_from_file_location("clock", CLOCK / "study.py")
        clock = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(clock)
        records, event_sample = clock.compute(read_json(CLOCK / "protocol.json"))
        self.assertEqual(
            [{key: str(value) for key, value in row.items()} for row in records],
            read_csv(CLOCK / "sessions.csv"),
        )
        self.assertEqual(
            [(regime, stream, str(timestamp)) for regime, stream, timestamp in event_sample],
            [tuple(row.values()) for row in read_csv(CLOCK / "event-sample.csv")],
        )
        self.assertEqual(clock.summarize(records), read_json(CLOCK / "summary.json"))

    def test_clock_supplement(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            subprocess.run(
                [sys.executable, str(CLOCK / "clock_extension.py"), "--output", str(output)],
                check=True,
                capture_output=True,
                timeout=180,
            )
            self.assertEqual(read_csv(output / "sessions.csv"), read_csv(CLOCK / "conditional-sessions.csv"))
            self.assertEqual(read_json(output / "primary.json"), read_json(CLOCK / "primary.json"))
            self.assertGreater((output / "clock-conditional.png").stat().st_size, 0)

    def check_rows(self, actual, expected):
        self.assertEqual(len(actual), len(expected))
        for row, reference in zip(actual, expected):
            self.assertEqual((row["factor"], str(row["replicate"])), (reference["factor"], reference["replicate"]))
            for key in ("metric", "baseline"):
                self.assertTrue(math.isclose(row[key], float(reference[key]), abs_tol=1e-12, rel_tol=0))

    def check_aggregates(self, rows, expected, with_intervals):
        groups = [(factor, list(samples)) for factor, samples in groupby(rows, key=lambda row: row["factor"])]
        self.assertEqual(len(groups), len(expected))
        for index, ((factor, values), reference) in enumerate(zip(groups, expected)):
            self.assertEqual((factor, len(values)), (reference["factor"], reference["n"]))
            metrics = [row["metric"] for row in values]
            baselines = [row["baseline"] for row in values]
            differences = [m - b for m, b in zip(metrics, baselines)]
            numbers = {"metric": mean(metrics), "baseline": mean(baselines), "difference": mean(differences)}
            if with_intervals:
                numbers["low"], numbers["high"] = paired_interval(differences, index)
            else:
                self.assertIsNone(reference["low"])
                self.assertIsNone(reference["high"])
            for key, value in numbers.items():
                self.assertTrue(math.isclose(value, reference[key], abs_tol=1e-12, rel_tol=0), (factor, key))

    def test_numpy_studies(self):
        for name in NUMPY_STUDIES:
            with self.subTest(study=name):
                directory = STUDIES / name
                config = directory / "execution.json"
                self.assertEqual(read_json(directory / "protocol.json")["execution"], read_json(config))
                result = subprocess.run(
                    [sys.executable, str(directory / "study.py")],
                    input=config.read_bytes(),
                    check=True,
                    capture_output=True,
                    timeout=120,
                )
                rows = json.loads(result.stdout)
                self.check_rows(rows, read_csv(directory / "sessions.csv"))
                self.check_aggregates(rows, read_json(directory / "summary.json"), name == "stale-rfq-v2")
