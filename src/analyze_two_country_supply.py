"""Compare monthly outside-central-bank DV01 and face supply in Australia and Sweden."""

import argparse
from pathlib import Path

import matplotlib.dates as mdates
import numpy as np
import pandas as pd

from src.analyze_australia_duration_supply import BANDS, END, START, unit_dv01
from src.analyze_australia_supply_timing import OUTCOMES, SUPPLY_CHANGE, lag_table, match_data, prices, year_table
from src.analyze_treasury_interim import ROOT, plt

FACE_CHANGE = "outside_face_bn_change"
SWEDEN = ROOT / "data/official/stress_supply_2026-11-03"
COUNTRIES = {"AUD": "Australia", "SEK": "Sweden"}


def swedish_supply(path):
    issued = pd.read_csv(path, parse_dates=["month", "maturity", "first_issue"])
    months = pd.date_range(START, END, freq="ME")
    assert pd.DatetimeIndex(issued.month.unique()).equals(months)
    assert not issued.duplicated(["month", "isin"]).any()
    assert issued.maturity.gt(issued.month).all()
    assert issued.groupby("isin")[["series", "maturity", "coupon_pct"]].nunique().eq(1).all().all()
    holdings = pd.read_csv(SWEDEN / "riksbank_bond_holdings.csv", sep=";").rename(columns={
        "ISIN": "isin", "Security ID / Värdepappers ID": "security", "Maturity Date / Förfallodatum": "hold_maturity",
    })
    holds = holdings.loc[holdings.security.str.fullmatch(r"SO1\d{3}", na=False)]
    date_names = months.strftime("%Y-%m-%d").tolist()
    held = holds.melt(id_vars=["isin", "security", "hold_maturity"], value_vars=date_names,
                      var_name="month", value_name="held_sek")
    held["month"] = pd.to_datetime(held.month)
    held["hold_maturity"] = pd.to_datetime(held.hold_maturity)
    assert held.held_sek.notna().all() and held.held_sek.ge(0).all()
    audit = issued.merge(held, on=["month", "isin"], how="outer", validate="1:1", indicator=True)
    assert audit.loc[audit._merge.eq("right_only"), "held_sek"].eq(0).all()
    matched = audit.loc[~audit._merge.eq("right_only")].copy()
    both = matched._merge.eq("both")
    assert matched.loc[both, "hold_maturity"].eq(matched.loc[both, "maturity"]).all()
    assert matched.loc[both, "security"].str[2:].astype(int).eq(matched.loc[both, "series"]).all()
    matched["held_sek"] = matched.held_sek.fillna(0)
    assert matched.held_sek.le(matched.outstanding_sek).all()
    matched["outside_face_bn"] = (matched.outstanding_sek - matched.held_sek) / 1e9
    matched["outside_dv01"] = matched.outside_face_bn * pd.Series([
        unit_dv01(r.month, r.maturity, r.coupon_pct, .04, frequency=1)
        for r in matched.itertuples()
    ], index=matched.index)
    gross_check = pd.read_csv(SWEDEN / "sweden_conventional_stock.csv", parse_dates=["quarter_end"]).set_index("quarter_end")
    dates = months[months.is_quarter_end]
    np.testing.assert_allclose(matched.groupby("month").outstanding_sek.sum().loc[dates] / 1e9,
                               gross_check.outstanding_lcu_bn.loc[dates], atol=1e-8)
    np.testing.assert_allclose(matched.groupby("month").held_sek.sum(), held.groupby("month").held_sek.sum(), atol=1e-6)
    # The January 2024 report books a February 2 settlement. Reconcile the
    # original reports first, then exclude this line until it settles.
    pre_settlement = matched.first_issue.gt(matched.month)
    assert list(matched.loc[pre_settlement, ["month", "isin"]].itertuples(index=False, name=None)) == [
        (pd.Timestamp("2024-01-31"), "SE0021308541")
    ]
    matched["included_after_settlement"] = ~pre_settlement
    remaining = (matched.maturity - matched.month).dt.days / 365.25
    panels = []
    for band, buckets in BANDS.items():
        for tenor, (lo, hi) in buckets.items():
            bucket = matched.loc[~pre_settlement & remaining.ge(lo) & remaining.lt(hi)]
            values = bucket.groupby("month")[["outside_face_bn", "outside_dv01"]].sum().reindex(months, fill_value=0)
            values["bond_lines"] = bucket.groupby("month").size().reindex(months, fill_value=0)
            panels.append(values.rename_axis("month").reset_index().assign(band=band, tenor=tenor))
    return pd.concat(panels), matched.drop(columns="_merge")


def sweden_bucket_exits(matched):
    """List surviving issues whose remaining term crosses a bucket's lower boundary."""
    previous = matched.loc[matched.included_after_settlement].copy()
    previous["next_month"] = previous.month + pd.offsets.MonthEnd()
    current = matched.loc[matched.included_after_settlement, ["month", "isin"]]
    continuing = previous.merge(current, left_on=["next_month", "isin"], right_on=["month", "isin"],
                                suffixes=("_prior", ""), validate="1:1")
    before = (continuing.maturity - continuing.month_prior).dt.days / 365.25
    after = (continuing.maturity - continuing.month).dt.days / 365.25
    parts = []
    for band, buckets in BANDS.items():
        for tenor, (lo, hi) in buckets.items():
            exits = continuing.loc[before.ge(lo) & before.lt(hi) & after.lt(lo)].copy()
            parts.append(exits[["month", "isin", "series", "maturity", "outside_face_bn", "outside_dv01"]]
                         .rename(columns={"outside_face_bn": "prior_outside_face_bn",
                                          "outside_dv01": "prior_outside_dv01"})
                         .assign(band=band, tenor=tenor))
    return pd.concat(parts, ignore_index=True)


def complete(panel, currency):
    panel = panel.rename(columns={"au_cash_minus_swap_bp": "local_cash_minus_swap_bp",
                                  OUTCOMES[1]: "local_spread_compression_bp"})
    columns = ["month", "quote_date", "band", "tenor", "outside_face_bn", "outside_dv01", "bond_lines",
               "convenience_bp", "local_cash_minus_swap_bp", "usd_proxy_bp", "us_swap_spread_bp",
               OUTCOMES[0], "local_spread_compression_bp", "usd_proxy_change_bp", "us_swap_spread_change_bp"]
    panel = panel[columns].sort_values(["band", "tenor", "month"]).reset_index(drop=True)
    buckets = panel.groupby(["band", "tenor"])
    assert buckets.month.size().eq(40).all()
    panel[SUPPLY_CHANGE] = buckets.outside_dv01.diff()
    panel[FACE_CHANGE] = buckets.outside_face_bn.diff()
    for name in [SUPPLY_CHANGE, FACE_CHANGE, OUTCOMES[0], "local_spread_compression_bp"]:
        assert buckets[name].count().eq(39).all()
        panel["trailing_3m_" + name] = buckets[name].transform(lambda x: x.rolling(3).sum())
    return panel.assign(currency=currency)


def diagnostics(panel):
    lags, years = [], []
    for currency, data in panel.groupby("currency"):
        data = data.rename(columns={"local_spread_compression_bp": OUTCOMES[1]})
        for label, field in [("dv01", SUPPLY_CHANGE), ("face", FACE_CHANGE)]:
            spec = data.assign(**{SUPPLY_CHANGE: data[field]})
            lag = lag_table(spec).replace({"outcome": {OUTCOMES[1]: "local_spread_compression_bp"}})
            year = year_table(spec).rename(columns={
                "cumulative_dv01_change": "cumulative_supply_change",
                "cumulative_au_spread_compression_bp": "cumulative_local_spread_compression_bp",
            })
            lags.append(lag.assign(currency=currency, supply_measure=label))
            years.append(year.assign(currency=currency, supply_measure=label))
    return pd.concat(lags), pd.concat(years)


def chart(panel, path, countries=COUNTRIES, title="Net government bond supply and bilateral U.S. Treasury convenience"):
    columns = 2 * len(countries)
    fig, axes = plt.subplots(3, columns, figsize=(3.4 * columns, 8), sharex=True, layout="constrained")
    fig.suptitle(title, fontweight="bold", wrap=True)
    spec = [(SUPPLY_CHANGE, "DV01 change", "mn/bp", "#127d75"),
            (FACE_CHANGE, "Face-value change", "bn", "#716196"),
            (OUTCOMES[0], "Convenience change", "bp", "#275485")]
    for j, (currency, tenor) in enumerate((c, t) for c in countries for t in ["5y", "10y"]):
        data = panel.query("band == 'primary' and currency == @currency and tenor == @tenor")
        axes[0, j].set_title(f"{countries[currency]} {tenor.upper()}", fontweight="bold")
        for i, (name, label, units, color) in enumerate(spec):
            ax = axes[i, j]
            ax.plot(data.month, data["trailing_3m_" + name], lw=2, color=color, label="UST convenience")
            if i == 2:
                ax.plot(data.month, data.trailing_3m_local_spread_compression_bp, lw=1.4, ls="--",
                        color="#ad542d", label="Local spread compression")
                if j == 0:
                    ax.legend(loc="upper right", fontsize=6.5, frameon=False)
            ax.set_ylabel(f"{label}\n({currency + ' ' if i < 2 else ''}{units})", fontsize=8)
            ax.axhline(0, lw=.7, color=".55")
            ax.grid(axis="y", alpha=.22)
            ax.spines[["top", "right"]].set_visible(False)
            ax.tick_params(axis="both", labelsize=7.5)
        axes[-1, j].xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
        axes[-1, j].xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
        axes[-1, j].tick_params(axis="x", labelrotation=24)
    fig.supxlabel("Trailing three-month changes ending at each month-end (overlapping windows)", fontsize=9)
    fig.savefig(path, dpi=165)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sweden_issues", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "output/two_country_supply")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    sweden, matched = swedish_supply(args.sweden_issues)
    panel = pd.concat([
        complete(match_data(), "AUD"),
        complete(sweden.merge(prices("SEK"), on=["month", "tenor"], validate="m:1"), "SEK"),
    ])
    lags, years = diagnostics(panel)
    assert len(panel) == 320 and len(lags) == 96 and len(years) == 64
    for name, data in [("monthly", panel), ("lag_diagnostics", lags), ("calendar_periods", years),
                       ("sweden_bond_matches", matched), ("sweden_bucket_exits", sweden_bucket_exits(matched))]:
        data.to_csv(args.output / f"{name}.csv", index=False, float_format="%.8f")
    chart(panel, args.output / "Australia_Sweden_Supply_Timing.png")


if __name__ == "__main__":
    main()
