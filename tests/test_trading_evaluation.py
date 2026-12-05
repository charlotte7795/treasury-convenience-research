import unittest

import numpy as np
import pandas as pd

from src.analyze_treasury_model_selection import COHORT
from src.review_trading_evaluation import performance, pnl_paths, timed_changes


class TradingEvaluationTests(unittest.TestCase):
    def inputs(self):
        origins = pd.date_range("2025-01-03", periods=6, freq="W-FRI")
        points = pd.DataFrame([dict(origin=day, series=ccy, tenor="5y", actual=2., ma1=1., ar1=-1.)
                               for day in origins for ccy in COHORT])
        dates = pd.bdate_range("2025-01-03", "2025-02-18")
        marks = pd.DataFrame(np.repeat(np.arange(len(dates))[:, None], len(COHORT), axis=1),
                             index=dates, columns=COHORT)
        return points, marks

    def test_post_signal_dates_common_sample_and_cost(self):
        points, marks = self.inputs()
        matched, missing = timed_changes(points, marks)
        # The last origin has an incomplete delayed comparison week.
        self.assertEqual(matched.origin.nunique(), 5)
        self.assertIn("complete", missing.reason.iloc[-1])
        actual = matched.loc[matched.method.ne("archived_weekly_mean")]
        self.assertTrue(actual.entry_date.gt(actual.origin).all())
        self.assertTrue(actual.exit_date.gt(actual.entry_date).all())
        self.assertTrue(actual.change_bps.eq(4).all())
        paths = pnl_paths(matched)
        self.assertTrue(paths.groupby(["method", "signal", "roundtrip_cost_bps"]).size().eq(5).all())
        zero = paths.query("roundtrip_cost_bps == 0").set_index(["method", "signal", "origin"])
        costly = paths.query("roundtrip_cost_bps == .25").set_index(["method", "signal", "origin"])
        np.testing.assert_allclose(zero.net_bps - costly.net_bps, .25)
        self.assertTrue(performance(paths).n_weeks.eq(5).all())

    def test_missing_quote_is_not_forward_filled(self):
        points, marks = self.inputs()
        first = points.origin.min()
        sparse = marks.loc[~marks.index.to_series().between(first + pd.Timedelta(days=1),
                                                            first + pd.Timedelta(days=6)).to_numpy()]
        matched, missing = timed_changes(points, sparse)
        self.assertNotIn(first, set(matched.origin))
        self.assertIn(first, set(missing.origin))
