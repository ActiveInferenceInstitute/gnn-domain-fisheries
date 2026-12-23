import math
import unittest

from fisheries_study.core import (
    POLICIES,
    REGIMES,
    SEEDS_PER_REGIME,
    catchability,
    catchability_diagnostic,
    known_trajectory_reference,
    simulate,
)


class FisheriesCoreTests(unittest.TestCase):
    def test_catchability_regimes(self):
        self.assertEqual(catchability("stable", 0), 1.0)
        self.assertEqual(catchability("stable", 20), 1.0)
        self.assertGreater(catchability("rising", 20), catchability("rising", 0))
        self.assertLess(catchability("falling", 20), catchability("falling", 0))
        self.assertGreaterEqual(catchability("falling", 39), 0.35)
        with self.assertRaises(ValueError):
            catchability("unknown", 0)

    def test_trajectory_deterministic_and_finite(self):
        for regime in REGIMES:
            for policy in POLICIES:
                first = simulate(regime, policy, 0)
                second = simulate(regime, policy, 0)
                self.assertEqual(first, second)
                for key in ("final_biomass", "total_yield", "yield_cv", "mean_monitoring_cost"):
                    self.assertTrue(math.isfinite(first[key]))
                self.assertGreaterEqual(first["total_yield"], 0.0)
                self.assertGreaterEqual(first["final_biomass"], 0.01)
                self.assertGreaterEqual(first["years_below_reference"], 0)
                self.assertLessEqual(first["years_below_reference"], 40)
        with self.assertRaises(ValueError):
            simulate("stable", "unknown", 0)

    def test_catchability_diagnostic(self):
        diag = catchability_diagnostic()
        self.assertTrue(diag["catchability_changes_survey_without_biomass_change"])
        self.assertTrue(diag["fixed_assumption_misreads_rising_catchability"])
        self.assertTrue(diag["joint_recovers_catchability_noise_free"])
        for row in diag["rows"]:
            self.assertEqual(row["true_biomass"], 100.0)
            if row["regime"] != "stable":
                self.assertNotEqual(row["survey_index"], 100.0)

    def test_known_trajectory_reference_length_and_positive(self):
        reference = known_trajectory_reference()
        self.assertEqual(len(reference), 5)
        self.assertEqual(reference[0], 80.0)
        self.assertTrue(all(math.isfinite(value) and value > 0.0 for value in reference))
        self.assertEqual(reference, known_trajectory_reference())

    def test_monitoring_cost_ordering(self):
        fixed = simulate("rising", "fixed_survey_threshold", 0)
        joint = simulate("rising", "joint_monitoring", 0)
        self.assertEqual(fixed["mean_monitoring_cost"], 1.0)
        self.assertEqual(joint["mean_monitoring_cost"], 2.0)


if __name__ == "__main__":
    unittest.main()
