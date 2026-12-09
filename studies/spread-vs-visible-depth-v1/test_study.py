"""Focused regression checks for the decisions that determine the estimand."""

import unittest

import numpy as np

from study import Books, clean_side, compare, circular_weights, day_values, frozen_protocol, policy_masks, sweep_scores, sweep_vwap


class SweepTests(unittest.TestCase):
    def test_clean_source_merges_only_positive_volumes_and_sorts_by_side(self):
        entries = [{"price": price, "volume": volume} for price, volume in [(102, 1), (100, 0), (101, 2), (102, 3)]]
        self.assertEqual(clean_side(entries, "buy"), ([(101, 2), (102, 4)], True))
        self.assertEqual(clean_side(entries, "sell"), ([(102, 4), (101, 2)], True))

    def test_partial_last_level_and_censoring(self):
        prices = np.tile([100.0, 101.0, 103.0], (3, 1))
        amounts = np.tile([2.0, 3.0, 5.0], (3, 1))
        actual = sweep_vwap(prices, amounts, np.array([6.0, 10.0, 11.0]))
        np.testing.assert_allclose(actual, [606 / 6, 1018 / 10, np.nan])

    def test_signed_cost_common_reference_and_alternative_volume_units(self):
        prices = np.array([[[[[101.0], [98.0]], [[99.0], [97.0]]]]])
        volumes = np.ones_like(prices)
        books = Books(prices, volumes, None, None, None, None, np.array([[100.0]]), None)
        np.testing.assert_allclose(sweep_scores(books, 50), [[[[100.0, -100.0], [200.0, 300.0]]]])
        self.assertTrue(np.isnan(sweep_scores(books, 50, quote_volume=True)).all())

    def test_common_support_and_uncensored_before_ranking(self):
        comparison = compare(
            np.array([[[0.5, 1, 2]]]),
            np.array([[[[np.nan, 5.0, 4.0], [1.0, np.nan, np.nan]]]]),
            np.ones((1, 1, 3), dtype=bool),
            0.01,
        )
        np.testing.assert_array_equal(comparison.adequate, [[[True, False]]])
        np.testing.assert_array_equal(comparison.no_covered_spread_winner, [[[True, False]]])
        np.testing.assert_array_equal(comparison.disjoint, [[[True, False]]])
        np.testing.assert_allclose(comparison.best_regret, [[[1.0, 0.0]]])

    def test_ties_distinguish_ambiguous_overlap_from_guaranteed_disagreement(self):
        scores = np.array([[[[1.10, 1.00, 2.00], [1.10, 1.30, 1.00]]]])
        spread = np.array([[[1.000, 1.005, 1.025]]])
        outcome = compare(spread, scores, np.ones((1, 1, 3), dtype=bool), 0.01)
        np.testing.assert_array_equal(outcome.ambiguous, [[[True, False]]])
        np.testing.assert_array_equal(outcome.disjoint, [[[False, True]]])
        np.testing.assert_allclose(outcome.best_regret, [[[0, 0.10]]])
        np.testing.assert_allclose(outcome.worst_regret, [[[0.10, 0.30]]])

    def test_strict_all_assets_removes_hour_from_all_pairs(self):
        counts = np.full((2, 3, 6, 2), 20)
        counts[0, 2, 0, 1] = 19
        usable = np.ones((2, 3, 6), dtype=bool)
        books = Books(None, None, counts, None, None, usable, None, None)
        outcome = compare(np.ones_like(usable), np.ones((2, 3, 2, 6)), usable, 0.01)
        masks = policy_masks(books, outcome)
        self.assertFalse(masks["strict_all18"][0].any())
        self.assertTrue(masks["strict_all18"][1].all())
        self.assertTrue(masks["strict_pair6"][0, :2].all())

    def test_block_weights_resample_complete_days_deterministically(self):
        values = np.ones((48, 3, 2))
        np.testing.assert_array_equal(day_values(values), [144, 144])
        weights = circular_weights(365, 7, 50, 81)
        np.testing.assert_array_equal(weights, circular_weights(365, 7, 50, 81))
        np.testing.assert_array_equal(weights.sum(axis=1), np.repeat(365, 50))
        np.testing.assert_array_equal(circular_weights(7, 7, 2, 12), np.ones((2, 7)))
        self.assertEqual(frozen_protocol()["archive"]["hours"], 8760)


if __name__ == "__main__":
    unittest.main()
