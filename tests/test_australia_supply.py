import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import pandas as pd

from src.prepare_australia_supply import main, nominal_stock, MONTHS, RAW


@unittest.skipUnless((RAW/"nominal_bonds_settlement.xlsx").exists(), "Supplied AOFM files needed")
class AustraliaSupplyTests(unittest.TestCase):
    def test_nominal_liability_sign_and_independent_anchor(self):
        total, values, metadata, bonds = nominal_stock()
        self.assertEqual(len(total),55)
        self.assertTrue(total.index.equals(MONTHS))
        self.assertTrue(total.gt(0).all())
        self.assertAlmostEqual(total.loc["2022-06-30"],830.51175)
        self.assertGreater(values.isna().sum().sum(),0)
        np.testing.assert_allclose(values.sum(axis=1),total)

    def test_actual_scope_dates_flows_and_no_false_active_sales(self):
        with TemporaryDirectory() as temp, patch("src.prepare_australia_supply.OUT",Path(temp)):
            monthly,flow=main()
            quarters=pd.read_csv(Path(temp)/"australia_verified_quarterly.csv")
        self.assertEqual(len(monthly),55)
        self.assertEqual(len(quarters),19)
        self.assertTrue(quarters.scope_reconciled.all())
        self.assertLessEqual(flow.unexplained_stock_flow_residual_bn.abs().max(),.0001)
        window=flow.loc[flow.month.between("2023-04-30","2026-06-30")]
        self.assertAlmostEqual(window.settled_gross_issuance_bn.sum(),290.)
        self.assertAlmostEqual(window.gross_stock_change_bn.sum(),58.300197)
        self.assertAlmostEqual(window.cb_holdings_change_bn.sum(),-106.453)
        self.assertTrue(window.nonmaturity_cb_position_change_abs_bn.eq(0).all())
        np.testing.assert_allclose(-window.cb_holdings_change_bn,window.maturity_aligned_cb_reduction_bn,atol=.002)


if __name__=="__main__":
    unittest.main()
