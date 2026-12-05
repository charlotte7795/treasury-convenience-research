import unittest

import pandas as pd

from src.analyze_stress_supply_pilot import (
    COHORT, EXPOSURE, OUTCOMES, run_paired_diagnostic, screen,
)


class StressSupplyPilotTests(unittest.TestCase):
    def test_recovers_stress_slope_without_common_weekly_term(self):
        exposure = pd.read_csv(EXPOSURE)
        debt = exposure.set_index("currency").gross_debt_pct_gdp / 10
        rows = []
        for j, week in enumerate(pd.date_range("2025-03-07", periods=40, freq="W-FRI")):
            stress = int(j % 4 == 0 or str(week.date()) in {"2025-04-04", "2025-04-11"})
            for i, currency in enumerate(COHORT):
                gov = (1 + 2 * stress) * debt[currency] + 0.01 * i * j + j
                rows.append(dict(week=week, tenor="5y", currency=currency, stress=stress, valid_change=True,
                                 **dict(zip(OUTCOMES, [gov, 0., float(j), float(j) - gov]))))
        panel = pd.DataFrame(rows)
        fits = screen(panel, exposure)
        full = fits.query("sample == 'all' and omitted == 'none'").set_index("outcome")
        self.assertAlmostEqual(full.loc[OUTCOMES[0], "bps_per_10pp"],
                               -full.loc[OUTCOMES[3], "bps_per_10pp"])
        self.assertAlmostEqual(full.loc[OUTCOMES[2], "bps_per_10pp"], 0.)
        self.assertGreater(full.loc[OUTCOMES[0], "bps_per_10pp"], 1.9)
        self.assertLess(full.loc[OUTCOMES[0], "bps_per_10pp"], 2.1)
        reduced = fits.query("sample == 'ex_tariff' and omitted == 'none'").set_index("outcome")
        self.assertEqual(full.n_stress.iloc[0] - reduced.n_stress.iloc[0], 2)
        with self.assertRaises(AssertionError):
            screen(panel, exposure.assign(vintage_month="2026-10"))

    def test_withdrawn_nzd_scope_cannot_be_used_by_default(self):
        with self.assertRaisesRegex(ValueError, "Withdrawn NZD scope"):
            run_paired_diagnostic()
