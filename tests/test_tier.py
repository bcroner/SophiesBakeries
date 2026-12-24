# SPDX-License-Identifier: AGPL-3.0-or-later
import os, sys, unittest
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import tier

class TierTest(unittest.TestCase):
    def setUp(self):
        self.d = tier.load(os.path.join(ROOT, "data", "tier-10k.json"))

    def test_family_of_eight(self):
        self.assertEqual(len(self.d["family"]), 8)

    def test_upfront_fits_at_current_prices(self):
        self.assertGreaterEqual(tier.upfront(self.d)["margin"], 0)

    def test_month_fits_on_every_food_plan(self):
        for p in tier.PLANS:
            self.assertGreaterEqual(tier.monthly(self.d, p)["left for new equipment (bot fund)"], 0)

    def test_two_circuits_hold_every_schedule(self):
        for s in self.d["schedules"].values():
            self.assertEqual(tier.check_circuits(self.d, s["runs"])[1], [])

    def test_checker_catches_one_circuit_overload(self):
        self.assertTrue(tier.check_circuits(self.d, self.d["schedules"]["weekday"]["runs"], merge=True)[1])

if __name__ == "__main__":
    unittest.main()
