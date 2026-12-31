import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from fisheries_study import study
from fisheries_study.core import POLICIES, REGIMES, SEEDS_PER_REGIME


class FisheriesStudyTests(unittest.TestCase):
    def test_protocol_declares_synthetic_and_openmse_gap(self):
        protocol = study.collect_protocol()
        self.assertEqual(len(protocol["synthetic_stock"]["regimes"]), len(REGIMES))
        self.assertEqual(set(protocol["policies"]), set(POLICIES))
        self.assertIn("openMSE", " ".join(protocol["limitations"]))
        self.assertEqual(protocol["synthetic_stock"]["seeds_per_regime"], SEEDS_PER_REGIME)

    def test_pilot_gate_rejects_failed_joint_recovers_catchability_noise_free(self):
        rows = study.run_all()
        diagnostics = study.catchability_diagnostic()
        self.assertTrue(study.summarize(rows, diagnostics)["gate_checks"]["pilot_gate_satisfied"])

        diagnostics["joint_recovers_catchability_noise_free"] = False
        gate = study.summarize(rows, diagnostics)["gate_checks"]
        self.assertFalse(gate["joint_recovers_catchability_noise_free"])
        self.assertFalse(gate["pilot_gate_satisfied"])

    def test_simulated_path_must_match_reference(self):
        rows = study.run_all()
        simulate = study.simulate

        def perturb(*args, **kwargs):
            result = simulate(*args, **kwargs)
            kwargs["biomass_path"][2] += 1
            return result

        with patch.object(study, "simulate", perturb):
            gate = study.summarize(rows, study.catchability_diagnostic())["gate_checks"]
        self.assertFalse(gate["known_trajectory_reproduced"])
        self.assertFalse(gate["pilot_gate_satisfied"])

    def test_generate_and_verify_evidence(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "evidence"
            study.generate_all(target)
            analysis = json.loads((target / "analysis.json").read_text())
            gate = analysis["gate_checks"]
            self.assertTrue(gate["pilot_gate_satisfied"])
            self.assertEqual(gate["trajectory_rows"], len(REGIMES) * SEEDS_PER_REGIME * len(POLICIES))
            self.assertTrue(gate["known_trajectory_reproduced"])
            self.assertTrue(gate["catchability_changes_survey_without_biomass_change"])
            old = study.EVIDENCE_DIR
            try:
                study.EVIDENCE_DIR = target
                result = study.verify_existing()
                self.assertTrue(result["ok"])
                self.assertEqual(result["replayed_files"], 5)
            finally:
                study.EVIDENCE_DIR = old


if __name__ == "__main__":
    unittest.main()
