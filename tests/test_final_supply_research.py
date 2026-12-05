import unittest

import numpy as np
import pandas as pd

from src.finalize_supply_research import panel_fit
from src.analyze_sovereign_cds import load_cds, INPUT


class FinalSupplyTests(unittest.TestCase):
    def test_country_quarter_effects_and_common_us_supply(self):
        rng = np.random.default_rng(8)
        rows = []
        for q, date in enumerate(pd.date_range("2023-03-31", periods=14, freq="QE")):
            for i, country in enumerate(["CAD", "GBP", "NZD", "SEK"]):
                x = rng.normal()
                rows.append(dict(currency=country, quarter_end=date, supply=x,
                                 relative_supply=x-10*np.sin(q), outcome=3*x+i+20*np.cos(q)))
        sample = pd.DataFrame(rows)
        original = panel_fit(sample, ["supply"], ["outcome"])
        relative = panel_fit(sample, ["relative_supply"], ["outcome"])
        self.assertAlmostEqual(original.beta.iloc[0], 3.)
        self.assertAlmostEqual(original.beta.iloc[0], relative.beta.iloc[0])
        self.assertEqual(original.quarters.iloc[0], 14)
        self.assertEqual(original.n.iloc[0], 56)

    def test_rank_deficient_supply_is_not_estimable(self):
        sample = pd.DataFrame([dict(currency=c, quarter_end=q, supply=i, outcome=i)
                               for i,q in enumerate(pd.date_range("2023-03-31",periods=14,freq="QE"))
                               for c in ("CAD","NZD","SEK")])
        # Exact rank after floating-point projection is checked against economic variation.
        sample["supply"] = 0.
        with self.assertRaises(AssertionError):
            panel_fit(sample, ["supply"], ["outcome"])

    @unittest.skipUnless((INPUT / "Bloomberg_8_Country_5Y_10Y_Sovereign_CDS_BDH_Template.xlsx").is_file(),
                         "local raw source needed")
    def test_repaired_raw_cds_coverage_and_no_imputation(self):
        data, metadata = load_cds(INPUT)
        check = data.attrs["ingestion_audit"]
        self.assertEqual(len(data), 12111)
        self.assertEqual(len(metadata), 16)
        self.assertEqual(check.old_date_object_count.sum(), 11133)
        self.assertEqual(check.serial_dates_added.sum(), 978)
        self.assertEqual(check.duplicate_dates.sum(), 0)
        cad = data.query("currency == 'CAD' and tenor == '5y'")
        self.assertEqual(len(cad), 978)
        self.assertEqual(cad.date.min(), pd.Timestamp("2023-01-02"))
        self.assertEqual(cad.date.max(), pd.Timestamp("2026-09-30"))
        self.assertTrue(cad.cds.gt(0).all())


if __name__ == "__main__":
    unittest.main()
