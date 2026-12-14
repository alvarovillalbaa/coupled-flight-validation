"""Independent accounting and admission controls for the exported cases."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

import run


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = run.admit(run.PORTABLE.read_bytes())
        cls.result = json.loads((Path(__file__).parent / "result.json").read_bytes())["main"]

    def test_equal_kerosene_reference_required(self):
        changed = deepcopy(self.bundle)
        changed["AE-03-H2"]["main"][0]["arms"]["kerosene"]["prescribed_kg"] += 1
        with self.assertRaisesRegex(ValueError, "unmatched reference"):
            run.shaft_pair(changed, "main")

    def test_missing_commercial_case_rejected(self):
        changed = deepcopy(self.bundle["AE-10"])
        changed["main"].pop()
        with self.assertRaisesRegex(ValueError, "coverage"):
            run.audit_airframes(changed, "main")

    def test_transfer_still_fails_after_removing_repeated_tube_cases(self):
        rows = [r for r in self.bundle["AE-10"]["main"] if r["carrier"] == "hydrogen_jet"]
        # Tube geometry, mass and gate are unaffected by any novel-design perturbation.
        unique = [r for r in rows if r["airframe"] != "tube" or r["scenario"] == "design"]
        self.assertEqual(len(unique), 36)
        failed = [r for r in unique if r["failed"]]
        self.assertEqual(len(failed), 26)
        rescued = [r for r in failed if r["failed"] == ["volume"] and r["storage_m3"] <= 48]
        self.assertEqual(len(rescued), 4)
        self.assertEqual({r["km"] for r in rescued}, {1500})

    def test_common_support_for_engine_mass_challenge(self):
        cases = self.result["commercial"]["decisions"]
        for body, expected in (("slender", (10, 4, 3)), ("blended", (10, 9, 6))):
            common = [r["savings_pct"] for r in cases if r["case"][2] == body and
                      "savings_pct" in r and None not in r["savings_pct"].values()]
            self.assertEqual((len(common), sum(r["original"] >= 5 for r in common),
                              sum(r["extra"] >= 5 for r in common)), expected)


if __name__ == "__main__":
    unittest.main()
