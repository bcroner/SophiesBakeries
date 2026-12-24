# SPDX-License-Identifier: AGPL-3.0-or-later
"""The saved chef's knife files against params.json."""
import json, os, sys, unittest
K = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "builds", "chef-knife"))
sys.path.insert(0, K)

class ChefKnife(unittest.TestCase):
    def setUp(self):
        with open(f"{K}/params.json") as f: self.P = json.load(f)
        with open(f"{K}/out/results.json") as f: self.R = json.load(f)

    def test_checks_pass(self): self.assertTrue(all(self.R["checks"].values()))

    def test_dxf_matches_params(self):
        try: import ezdxf; from ezdxf import bbox
        except ImportError: self.skipTest("ezdxf not installed")
        for n in ("blank", "scale"):
            m = ezdxf.readfile(f"{K}/out/{n}.dxf").modelspace(); h = sorted((round(c.dxf.center.x, 3), round(c.dxf.center.y, 3)) for c in m.query("CIRCLE"))
            self.assertEqual(h, sorted(map(tuple, self.P["pins"]))); self.assertTrue(all(abs(c.dxf.radius * 2 - self.P["hole_d"]) < 1e-6 for c in m.query("CIRCLE")))
            b = bbox.extents(m); self.assertAlmostEqual(b.extmin.x, self.P["butt_x"], places=3); self.assertLess(b.size.z, 1e-6)
            if n == "blank": self.assertAlmostEqual(b.extmax.x, self.P["tip"][0], places=3); self.assertAlmostEqual(b.extmin.y, 0, places=3); self.assertAlmostEqual(b.extmax.y, self.P["heel_h"], places=3)

    def test_rebuild_gives_saved_results(self):
        try: import build_knife
        except ImportError: self.skipTest("cadquery not installed")
        self.assertEqual(json.loads(json.dumps(build_knife.results()[0])), self.R)

if __name__ == "__main__": unittest.main()
