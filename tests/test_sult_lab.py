import unittest
from sult_lab.engine import SULTModel
from sult_lab.report import render_html_report


class TestSULTLab(unittest.TestCase):
    def setUp(self):
        self.m = SULTModel(interest=0.05)

    def test_assurance_annuity_identity(self):
        # Exact actuarial identity: A_x = 1 - d * a_due_x
        for age in (25, 40, 60):
            lhs = self.m.whole_life_assurance(age)
            rhs = 1.0 - self.m.d * self.m.annuity_due(age)
            self.assertAlmostEqual(lhs, rhs, places=5)

    def test_endowment_identity(self):
        lhs = self.m.endowment_assurance(35, 20)
        rhs = 1.0 - self.m.d * self.m.annuity_due(35, 20)
        self.assertAlmostEqual(lhs, rhs, places=5)

    def test_survival_monotonicity(self):
        self.assertGreater(self.m.tpx(40, 5), self.m.tpx(40, 15))
        self.assertGreater(self.m.tpx(30, 10), self.m.tpx(70, 10))

    def test_fpt_year1_reserve_is_zero(self):
        res = self.m.reserve_schedule(35, horizon=20)
        self.assertEqual(res["schedule"][0]["v_fpt"], 0.0)
        self.assertEqual(res["schedule"][1]["v_fpt"], 0.0)
        self.assertGreater(res["schedule"][10]["v_nlp"], res["schedule"][10]["v_fpt"])

    def test_thiele_recursion_matches_prospective_reserve(self):
        res = self.m.reserve_schedule(40, horizon=25, face=250000.0)
        self.assertLess(res["max_thiele_recursion_error"], 1e-3)

    def test_woolhouse_monthly_less_than_annual_due(self):
        self.assertLess(self.m.annuity_due_mthly_woolhouse(35, 12), self.m.annuity_due(35))

    def test_negative_duration_raises(self):
        with self.assertRaises(ValueError):
            self.m.tpx(35, -1)

    def test_html_report_renders_svg_curves(self):
        res = self.m.reserve_schedule(35, horizon=30)
        html = render_html_report(res)
        self.assertIn("<svg", html)
        self.assertIn("Full Preliminary Term", html)


if __name__ == "__main__":
    unittest.main()
