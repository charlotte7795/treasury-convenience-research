import unittest

import numpy as np
import pandas as pd

from src.analyze_supply_dynamics import correct_scope, estimate, nzd_d30_bridge


class SupplyDynamicTests(unittest.TestCase):
    def test_d30_market_scope_reconciles_without_imputing_eqc(self):
        monthly = nzd_d30_bridge()
        dates = pd.date_range("2021-12-31", "2026-06-30", freq="QE")
        quarters = monthly.loc[dates]
        self.assertEqual(len(monthly), 136)
        self.assertEqual(len(quarters), 19)
        self.assertTrue(quarters.scope_reconciled.all())
        self.assertTrue(quarters.d30_eqc_bn.isna().all())
        self.assertAlmostEqual(quarters.loc["2021-12-31", "cb_held_lcu_bn"], 50.093)
        self.assertAlmostEqual(quarters.loc["2026-06-30", "cb_held_lcu_bn"], 11.691)
        self.assertAlmostEqual(quarters.loc["2026-06-30", "net_outside_rbnz_bn"], 182.087)
        np.testing.assert_allclose(quarters.net_outside_rbnz_bn, quarters.d30_secondary_bn, atol=.002)
        np.testing.assert_allclose(quarters.outstanding_lcu_bn - quarters.cb_held_lcu_bn,
                                   quarters.net_outside_rbnz_bn)

    def test_nzd_non_market_issuance_is_not_used_as_holdings(self):
        original = pd.DataFrame([dict(currency="NZD", outstanding_lcu_bn=190.,
                                     cb_held_lcu_bn=4.9, net_supply_pct_gdp=40., coverage="Paired")])
        corrected, audit = correct_scope(original)
        self.assertTrue(corrected[["outstanding_lcu_bn", "cb_held_lcu_bn", "net_supply_pct_gdp"]].isna().all().all())
        self.assertEqual(original.cb_held_lcu_bn.iloc[0], 4.9)
        self.assertIn("withdrawn", audit.set_index("currency").loc["NZD", "status"])

    def test_removes_shared_quarter_shock_and_reconciles_legs(self):
        rng = np.random.default_rng(17)
        quarters = pd.date_range("2022-03-31", periods=16, freq="QE")
        rows = []
        for q, date in enumerate(quarters):
            for country, name in enumerate(["CAD", "GBP", "NZD", "SEK"]):
                gross, release = rng.normal(size=2)
                swap = 3 * gross - 2 * release + q
                bond_minus_swap = .7 * gross + 1.2 * release + 50 * np.sin(q) + country
                rows.append(dict(currency=name, quarter_end=date, gross_flow_10pp=gross,
                                 cb_release_10pp=release, d_bond_minus_swap_bps=bond_minus_swap,
                                 d_govt_bps=bond_minus_swap + swap, d_swap_bps=swap))
        result = estimate(pd.DataFrame(rows), ["gross_flow_10pp", "cb_release_10pp"])
        coefficients = result.pivot(index="predictor", columns="outcome", values="beta")
        self.assertAlmostEqual(coefficients.loc["gross_flow_10pp", "d_bond_minus_swap_bps"], .7)
        self.assertAlmostEqual(coefficients.loc["cb_release_10pp", "d_bond_minus_swap_bps"], 1.2)
        np.testing.assert_allclose(coefficients.d_bond_minus_swap_bps,
                                   coefficients.d_govt_bps - coefficients.d_swap_bps, atol=1e-10)
        self.assertTrue(result.quarters.eq(16).all())
        self.assertTrue(result.n.eq(64).all())
