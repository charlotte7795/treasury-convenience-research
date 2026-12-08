"""Reproduce the monthly supply comparisons from the archived normalized panels."""

import argparse
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal

from src.analyze_two_country_supply import chart, diagnostics

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = "supply_timing_2026-12-08"
DATA = ROOT / "data" / "derived" / SNAPSHOT
RESULTS = ROOT / "results" / SNAPSHOT
COVERAGE = {
    "AUD": "observed gross and matched holdings",
    "SEK": "observed gross and matched holdings",
    "CAD": "observed gross and matched holdings",
    "GBP": "observed gross and reconstructed APF",
    "DKK": "reconstructed sensitivity",
}


def reproduce():
    core = pd.read_csv(DATA / "monthly_four_market_panel.csv", parse_dates=["month"])
    denmark = pd.read_csv(DATA / "dk_monthly_reconstructed.csv", parse_dates=["month"])
    lags, periods = diagnostics(core)
    dk_lags, dk_periods = diagnostics(denmark)
    contemporaneous = (
        pd.concat([lags, dk_lags], ignore_index=True)
        .query("band == 'primary' and supply_lag_months == 0")
        .assign(coverage=lambda data: data.currency.map(COVERAGE))
        .sort_values(["currency", "tenor", "outcome", "supply_measure"])
    )
    return core, denmark, {
        "lag_diagnostics": lags,
        "calendar_periods": periods,
        "dk_lags_reconstructed": dk_lags,
        "dk_calendar_reconstructed": dk_periods,
        "comparative_summary": contemporaneous,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--check", action="store_true", help="compare with the committed tables")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    core, denmark, tables = reproduce()
    for name, data in tables.items():
        if args.check:
            date_columns = [key for key in ("first_change_month", "last_change_month") if key in data]
            expected = pd.read_csv(RESULTS / f"{name}.csv", parse_dates=date_columns)
            keys = ["currency", "band", "tenor", "supply_measure"]
            keys += [key for key in ("supply_lag_months", "outcome", "year") if key in data]
            assert_frame_equal(
                expected.sort_values(keys, kind="stable").reset_index(drop=True),
                data[expected.columns].sort_values(keys, kind="stable").reset_index(drop=True),
                check_dtype=False, check_exact=False, atol=1e-7, rtol=1e-6,
            )
        data.to_csv(args.output / f"{name}.csv", index=False, float_format="%.8f")
    chart(core, args.output / "Australia_Sweden_Supply_Timing.png")
    chart(core, args.output / "Canada_UK_Supply_Timing.png", {"CAD": "Canada", "GBP": "UK"})
    chart(denmark, args.output / "Denmark_Reconstructed_Supply_Timing.png",
          {"DKK": "Denmark"}, title="Denmark | Reconstructed sovereign supply sensitivity")


if __name__ == "__main__":
    main()
