# SPDX-License-Identifier: AGPL-3.0-or-later
"""Design checks, saved models against the calculations, and the control code. CAD tests read the saved files."""
import json, os, shutil, subprocess, sys, tempfile, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import design, tier

class Designs(unittest.TestCase):
    def setUp(self):
        self.D = design.load(); self.R = design.run(self.D)
        with open(f"{ROOT}/cad/out/properties.json") as f: self.P = json.load(f)

    def test_every_requirement_passes(self):
        for n, o in self.R.items():
            for k, ok in o["checks"].items(): self.assertTrue(ok, f"{n}: {k}")

    def test_saved_results_are_current(self):
        with open(f"{ROOT}/data/designs_results.json") as f: self.assertEqual(json.load(f), json.loads(json.dumps(design.rnd(self.R))))

    def test_checks_can_fail(self):
        self.D["fridge"]["insul_freezer"] = 25; self.D["bot"]["payload"] = 3
        r = design.run(self.D); self.assertFalse(all(r["fridge"]["checks"].values())); self.assertFalse(all(r["bot"]["checks"].values()))

    def test_model_volumes_match_calculation(self):
        for n in ("dutch", "skillet"): self.assertAlmostEqual(self.P[n]["brimful_l"], self.R[n]["results"]["brimful_l"], delta=.02)

    def test_model_sizes(self):
        self.assertEqual(self.P["fridge"]["size_mm"][2], round(self.R["fridge"]["results"]["height_mm"]))
        self.assertEqual(self.P["mixer"]["size_mm"][2], self.D["mixer"]["height"])

    def test_every_model_was_exported(self):
        for n in self.P:
            for e in ("step", "stl"): self.assertGreater(os.path.getsize(f"{ROOT}/cad/out/{n}.{e}"), 10000)

    def test_one_heavy_appliance_per_circuit(self):
        for n, key in (("oven", "limit_w"), ("induction", "limit_w")): self.assertLessEqual(self.D[n][key], self.D["circuit_w"])
        d = tier.load(f"{ROOT}/data/tier-10k.json"); self.assertLessEqual(self.D["circulator"]["heater_w"], d["appliances"]["circulator"][0])

    def test_knife_dxfs_are_flat_and_full_size(self):
        try: import ezdxf; from ezdxf import bbox
        except ImportError: self.skipTest("ezdxf not installed")
        for n, (L, H) in self.D["knives"]["blades"].items():
            s = bbox.extents(ezdxf.readfile(f"{ROOT}/cad/out/knife_{n}.dxf").modelspace()).size; tang = 118 if L > 120 else 100
            self.assertAlmostEqual(s.x, L + tang, delta=4, msg=n); self.assertAlmostEqual(s.y, H, delta=6, msg=n); self.assertLess(s.z, .01, n)

    def test_control_code(self):
        if not shutil.which("g++"): self.skipTest("g++ not installed")
        with tempfile.TemporaryDirectory() as t:
            subprocess.run(["g++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-O2", f"{ROOT}/control/test_sbcore.cpp", "-o", f"{t}/t"], check=True)
            self.assertEqual(subprocess.run([f"{t}/t"], stdout=subprocess.DEVNULL).returncode, 0)

if __name__ == "__main__":
    unittest.main()
