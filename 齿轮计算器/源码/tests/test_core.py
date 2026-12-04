# -*- coding: utf-8 -*-
"""算法单元测试（unittest）：锁死关键数值，防止改坏。

运行： python tests/test_core.py   （在 flower 目录下）
"""
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gear_core as core  # noqa: E402


class TestCyl(unittest.TestCase):
    def test_外齿四圆_m3_z20(self):
        r = core.cyl(3, 20, 0, 20, 1.0, 0.25, 0, False, 0.38)
        self.assertAlmostEqual(r["d"], 60.0, places=4)
        self.assertAlmostEqual(r["da"], 66.0, places=4)      # d + 2m
        self.assertAlmostEqual(r["df"], 52.5, places=4)      # d - 2.5m
        self.assertAlmostEqual(r["rb"], 28.1908, places=3)   # d/2·cos20
        self.assertAlmostEqual(r["off"], 4.5, places=6)      # 90/z

    def test_内齿圈_m14_z96_x0233(self):
        r = core.cyl(14, 96, 0, 20, 1.0, 0.25, 0.233, True, 0.214)
        self.assertAlmostEqual(r["d"], 1344.0, places=3)
        self.assertAlmostEqual(r["da"], 1322.5237, places=2)
        self.assertAlmostEqual(r["df"], 1372.4763, places=2)
        self.assertAlmostEqual(r["rb"], 631.4734, places=2)
        self.assertAlmostEqual(r["off"], 0.9375, places=6)

    def test_斜齿轮_端面模数(self):
        r = core.cyl(3, 20, 15, 20, 1.0, 0.25, 0, False, 0.38)
        mt = 3 / math.cos(math.radians(15))
        self.assertAlmostEqual(r["d"], 20 * mt, places=4)

    def test_根切判据(self):
        bad = core.cyl(4, 12, 0, 20, 1.0, 0.25, 0, False, 0.38)
        self.assertTrue(bad["undercut"])
        good = core.cyl(4, 30, 0, 20, 1.0, 0.25, 0, False, 0.38)
        self.assertFalse(good["undercut"])

    def test_齿顶厚为正(self):
        r = core.cyl(3, 20, 0, 20, 1.0, 0.25, 0, False, 0.38)
        self.assertGreater(r["sa"], 0.5)


class TestBevel(unittest.TestCase):
    def test_锥齿_z46_δ7156_m6(self):
        r = core.bevel_out(46, 6.0, 71.56, 0.85, -0.35, 0.188, 20.0, 0.38)
        zv = 46 / math.cos(math.radians(71.56))
        self.assertAlmostEqual(r["d"], 6.0 * zv, places=3)
        self.assertGreater(r["da"], r["d"])
        self.assertLess(r["df"], r["d"])
        self.assertGreater(r["sa"], 0.0)


class TestRack(unittest.TestCase):
    def test_齿条_m14_z20(self):
        r = core.rack_out(14, 20)
        self.assertAlmostEqual(r["p"], 43.9823, places=3)
        self.assertAlmostEqual(r["s"], 21.9911, places=3)
        self.assertAlmostEqual(r["h"], 31.5, places=3)
        self.assertAlmostEqual(r["top_w"], 11.8000, places=3)
        self.assertAlmostEqual(r["root_e"], 9.2522, places=3)

    def test_齿条自校验_和等于齿距(self):
        r = core.rack_out(14, 20)
        ta = math.tan(math.radians(20))
        self.assertAlmostEqual(r["top_w"] + (r["e"] + 2 * r["ha"] * ta), r["p"], places=6)
        self.assertAlmostEqual(r["root_t"] + r["root_e"], r["p"], places=6)

    def test_斜齿条端面齿距(self):
        r = core.rack_out(14, 20, 20, 1, 0.25, 0, 0.214, 1000, 15)
        self.assertAlmostEqual(r["p"], 43.9823 / math.cos(math.radians(15)), places=3)
        self.assertAlmostEqual(r["p_n"], 43.9823, places=3)

    def test_齿条z0只算齿形(self):
        r = core.rack_out(10, 0)
        self.assertEqual(r["total"], 0.0)


class TestFillet(unittest.TestCase):
    def test_推荐值_小模数(self):
        rho, factor, note = core.recommend_rho(3, 3.75, 9.0, "gear")
        self.assertAlmostEqual(factor, 0.38, places=4)
        self.assertIn("0.38m", note)

    def test_推荐值_大模数(self):
        rho, factor, _ = core.recommend_rho(14, 17.5, 20.0, "gear")
        self.assertAlmostEqual(factor, 0.35, places=4)

    def test_推荐值_齿条受槽宽限制(self):
        rho, factor, note = core.recommend_rho(14, 17.5, 9.2522, "rack")
        self.assertLess(factor, 0.30)
        self.assertLessEqual(rho, 0.45 * 9.2522 + 1e-6)
        self.assertIn("槽宽", note)

    def test_圆角校验(self):
        # 窄槽（齿条那种）：0.38m=5.32 放不下
        fi = core.fillet_info(14, 20, 8.0, 0.1, 0.38, 17.5)
        self.assertFalse(fi["ok"])
        # 正常齿轮（m14 z96 内齿圈真实齿根）：放得下
        r = core.cyl(14, 96, 0, 20, 1.0, 0.25, 0.0, True, 0.38)
        fi2 = core.fillet_info(14, 96, r["df"] / 2.0, 0.01636, 0.38,
                               r["fillet"]["hf"])
        self.assertTrue(fi2["ok"], fi2)


class TestParseAngle(unittest.TestCase):
    def test_小数当分(self):
        self.assertAlmostEqual(core.parse_angle("71.56"), 71 + 56 / 60.0, places=4)

    def test_度分符号(self):
        self.assertAlmostEqual(core.parse_angle("71°56′"), 71 + 56 / 60.0, places=4)

    def test_普通小数(self):
        self.assertAlmostEqual(core.parse_angle("20"), 20.0, places=4)

    def test_负角(self):
        self.assertAlmostEqual(core.parse_angle("-0.35"), -0.35, places=4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
