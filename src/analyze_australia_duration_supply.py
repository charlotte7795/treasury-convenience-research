"""Retrospective AU maturity-matched supply and AOFM announcement diagnostics."""


import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import t

from src.analyze_treasury_interim import calendar_hac, plt
from src.prepare_australia_supply import MONTHS, ROOT, nominal_stock, transaction_table

GUIDANCE = ROOT / "results/supply_timing_2026-12-08/australia/aofm_guidance_events.csv"
VERIFIED = ROOT / "results" / "final_execution_2026-12-04"
START, END = pd.Timestamp("2023-03-31"), pd.Timestamp("2026-06-30")
BANDS = {"primary": {"5y": (4, 6), "10y": (9, 11)}, "wide": {"5y": (3, 7), "10y": (8, 12)}}
RATE_COLUMNS = ["foreign_govt_yield", "foreign_swap", "foreign_swap_spread_bps", "x_govt_raw_bps"]
FLOW_COLUMNS = ["issuance", "redemptions", "rba_maturity_offset", "rba_surviving_net_change",
                "age_and_bucket_migration", "stock_flow_residual"]


def load_bonds():
    """Cross-check all-month face amounts against the existing reconciliation."""
    _, _, _, gross = nominal_stock()
    keys = ["month", "maturity", "coupon"]
    holdings = pd.read_csv(VERIFIED / "australia_bond_scope_match.csv", parse_dates=keys[:2])
    issuance = transaction_table("nominal_bond_issuance.xlsx")
    issuance = issuance.loc[issuance["Date Settled"].between(MONTHS[0] + pd.Timedelta(days=1), END)].copy()
    issuance["month"] = issuance["Date Settled"] + pd.offsets.MonthEnd(0)
    issuance["gross_issued_bn"] = pd.to_numeric(issuance["Amount Allotted"]) / 1e9
    issuance = issuance.rename(columns={"Maturity": "maturity", "Coupon": "coupon"})
    issuance["maturity"] = pd.to_datetime(issuance["maturity"])
    issuance["coupon"] = pd.to_numeric(issuance["coupon"])
    issuance = issuance.groupby(keys).gross_issued_bn.sum()
    assert issuance.index.isin(gross.set_index(keys).index).all()

    # Absent lines have zero exposure only after reconciling aggregates and individual flows.
    bonds = gross.set_index(keys).join(holdings.set_index(keys)[["held_bn"]]).join(issuance)
    bonds = bonds.unstack(["maturity", "coupon"]).reindex(MONTHS).fillna(0).stack(
        ["maturity", "coupon"], future_stack=True
    )
    bonds.index = bonds.index.set_names(keys)
    bonds["outside_bn"] = bonds.gross_bn - bonds.held_bn
    assert bonds.outside_bn.ge(-1e-8).all()
    verified = pd.read_csv(VERIFIED / "australia_matched_monthly.csv", parse_dates=["month"]).set_index("month")
    np.testing.assert_allclose(bonds.groupby("month")[["gross_bn", "held_bn", "outside_bn"]].sum(),
                               verified[["outstanding_lcu_bn", "cb_held_lcu_bn", "net_lcu_bn"]], atol=.002)
    return bonds.reset_index()


def unit_dv01(month, maturity, coupon, reference_yield, frequency=2):
    """Local-currency millions per bp on 1bn of par, using a common flat yield."""
    # Coupon dates are set by maturity day, including 21st-of-month AGS lines.
    if maturity <= month:
        return 0.
    n = int(np.ceil((maturity - month).days / 365.25 * frequency)) + 2
    dates = [maturity - pd.DateOffset(months=(12 // frequency) * i) for i in range(n)]
    remaining = np.array([(date - month).days / 365.25 for date in dates if date > month])
    flows = np.full(len(remaining), coupon / (100 * frequency))
    flows[0] += 1.
    high = (1 + (reference_yield + .0001) / frequency) ** (-frequency * remaining)
    low = (1 + (reference_yield - .0001) / frequency) ** (-frequency * remaining)
    return float((flows @ (low - high)) * 500)


def monthly_supply(bonds):
    groups = ["maturity", "coupon"]
    grouped = bonds.groupby(groups, sort=False)
    for field in ["gross_bn", "held_bn", "outside_bn"]:
        bonds[f"prior_{field}"] = grouped[field].shift()
    bonds["prior_month"] = bonds.month - pd.offsets.MonthEnd(1)
    matured = bonds.maturity.gt(bonds.prior_month) & bonds.maturity.le(bonds.month)
    bonds["gross_redemption_bn"] = bonds.prior_gross_bn.where(matured, 0.)
    bonds["rba_maturity_bn"] = bonds.prior_held_bn.where(matured, 0.)
    bonds["rba_surviving_reduction_bn"] = bonds.prior_held_bn - bonds.held_bn - bonds.rba_maturity_bn
    bonds["unexplained_gross_bn"] = (
        bonds.gross_bn - bonds.prior_gross_bn - bonds.gross_issued_bn + bonds.gross_redemption_bn
    )
    window = bonds.month.gt(START)
    assert bonds.loc[window, "unexplained_gross_bn"].abs().max() < .0001
    assert bonds.loc[window, "rba_surviving_reduction_bn"].abs().max() < 1e-8
    years = (bonds.maturity - bonds.month).dt.days / 365.25
    prior_years = (bonds.maturity - bonds.prior_month).dt.days / 365.25
    result = []
    for rate in (.03, .04, .05):
        dv01 = pd.Series([unit_dv01(row.month, row.maturity, row.coupon, rate)
                          for row in bonds.itertuples()], index=bonds.index)
        prior_dv01 = dv01.groupby([bonds.maturity, bonds.coupon]).shift()
        for band, tenors in BANDS.items():
            for tenor, (lo, hi) in tenors.items():
                in_band = years.ge(lo) & years.lt(hi)
                weight = dv01.where(in_band, 0.)
                prior_weight = prior_dv01.where(prior_years.ge(lo) & prior_years.lt(hi), 0.)
                terms = pd.DataFrame({
                    "month": bonds.month,
                    "bond_lines": (bonds.outside_bn.gt(0) & in_band).astype(int),
                    "outside_face_bn": bonds.outside_bn.where(in_band, 0.),
                    "gross_dv01": weight * bonds.gross_bn,
                    "rba_dv01": weight * bonds.held_bn,
                    "outside_dv01": weight * bonds.outside_bn,
                    "issuance": weight * bonds.gross_issued_bn,
                    "redemptions": -prior_weight * bonds.gross_redemption_bn,
                    "rba_maturity_offset": prior_weight * bonds.rba_maturity_bn,
                    "rba_surviving_net_change": weight * bonds.rba_surviving_reduction_bn,
                    "age_and_bucket_migration": (weight - prior_weight) *
                    (bonds.prior_outside_bn - bonds.gross_redemption_bn + bonds.rba_maturity_bn),
                    "stock_flow_residual": weight * bonds.unexplained_gross_bn,
                })
                totals = terms.groupby("month").sum()
                totals["outside_dv01_change"] = totals.outside_dv01.diff()
                np.testing.assert_allclose(totals[FLOW_COLUMNS].sum(axis=1).iloc[1:],
                                           totals.outside_dv01_change.iloc[1:], atol=1e-8)
                result.append(totals.loc[START:END].assign(band=band, tenor=tenor, reference_yield=rate))
    return pd.concat(result).reset_index()


def load_rates():
    source = ROOT / "data" / "derived" / "raw_g10_benchmark_eq6_5y10y_refreshed_panel.csv.gz"
    raw = pd.read_csv(source, usecols=["currency", "tenor", "date", "is_selected_regime_by_public_break",
                                      *RATE_COLUMNS], parse_dates=["date"])
    aud = raw.loc[raw.currency.eq("AUD") & raw.is_selected_regime_by_public_break
                  & raw.tenor.isin(["5y", "10y"]) & raw.date.between(START - pd.Timedelta(days=7), END)]
    wide = aud.pivot(index="date", columns="tenor", values=RATE_COLUMNS).dropna()
    for tenor in ("5y", "10y"):
        np.testing.assert_allclose(100 * (wide["foreign_swap", tenor] - wide["foreign_govt_yield", tenor]),
                                   wide["foreign_swap_spread_bps", tenor], atol=1e-8)
    return wide


def monthly_prices(rates):
    dates = rates.index.to_series().groupby(rates.index.to_period("M")).max()
    marks = rates.loc[dates].copy()
    marks["quote_date"] = marks.index
    marks.index = marks.index.to_period("M").to_timestamp("M")
    marks = marks.reindex(pd.date_range(START, END, freq="ME"))
    assert (marks.index.to_series() - marks.quote_date).dt.days.between(0, 7).all()
    parts = []
    for tenor in ("5y", "10y"):
        frame = marks.xs(tenor, axis=1, level=1).copy()
        frame["quote_date"] = marks.quote_date
        for name in ("foreign_govt_yield", "foreign_swap"):
            frame[name] *= 100
        frame["cash_minus_swap_bps"] = -frame.foreign_swap_spread_bps
        for name in ("cash_minus_swap_bps", "foreign_govt_yield", "foreign_swap"):
            frame[f"delta_{name}"] = frame[name].diff()
        parts.append(frame.assign(tenor=tenor))
    return pd.concat(parts).rename_axis("month").reset_index()


def endpoint_summary(panel):
    rows = []
    for (band, rate, tenor), group in panel.groupby(["band", "reference_yield", "tenor"]):
        first, last = group.iloc[0], group.iloc[-1]
        fields = ["outside_face_bn", "outside_dv01", "gross_dv01", "rba_dv01",
                  "foreign_govt_yield", "foreign_swap", "cash_minus_swap_bps"]
        row = {"band": band, "reference_yield": rate, "tenor": tenor,
               "start_quotes": first.quote_date, "end_quotes": last.quote_date}
        for name in fields:
            row.update({f"start_{name}": first[name], f"end_{name}": last[name],
                        f"change_{name}": last[name] - first[name]})
        row.update(group.iloc[1:][FLOW_COLUMNS].sum())
        rows.append(row)
    return pd.DataFrame(rows)


def associations(panel):
    """Monthly first differences, with a paired-tenor diagnostic."""
    rows = []
    for (band, rate), group in panel.groupby(["band", "reference_yield"]):
        predictors = ["outside_dv01_change", "issuance"]
        outcomes = ["delta_cash_minus_swap_bps", "delta_foreign_govt_yield", "delta_foreign_swap"]
        wide = group.pivot(index="month", columns="tenor", values=predictors + outcomes).iloc[1:]
        assert len(wide) == 39 and wide.notna().all().all()
        by_tenor = {tenor: wide.xs(tenor, axis=1, level=1) for tenor in ("5y", "10y")}
        by_tenor["10y_minus_5y"] = by_tenor["10y"] - by_tenor["5y"]
        for tenor, frame in by_tenor.items():
            for x in predictors:
                for y in outcomes:
                    fit = sm.OLS(frame[y], sm.add_constant(frame[x])).fit()
                    se = np.sqrt(calendar_hac(fit, frame.index, maxlags=3)[1, 1])
                    beta = fit.params[x]
                    half = t.ppf(.975, fit.df_resid) * se
                    rows.append({"band": band, "reference_yield": rate, "tenor": tenor, "predictor": x,
                                 "outcome": y, "months": len(frame), "beta": beta,
                                 "ci_low": beta - half, "ci_high": beta + half, "r2": fit.rsquared})
    return pd.DataFrame(rows)


def announcement_windows(rates, guidance=GUIDANCE):
    events = pd.read_csv(guidance, parse_dates=["fiscal_date", "aofm_date"])
    events["guidance_revision_aud_bn"] = events.new_guidance_aud_bn - events.old_guidance_aud_bn
    rows = []
    for event in events.itertuples(index=False):
        for window, pre_cutoff, post_cutoff, include_release_date in [
            ("fiscal_to_aofm_strict", event.fiscal_date, event.aofm_date, False),
            ("fiscal_to_aofm_date_inclusive", event.fiscal_date, event.aofm_date, True),
            ("aofm_only_strict", event.aofm_date, event.aofm_date, False),
        ]:
            pre = rates.loc[rates.index < pre_cutoff].tail(1)
            post = rates.loc[rates.index >= post_cutoff if include_release_date
                             else rates.index > post_cutoff].head(1)
            assert len(pre) == len(post) == 1
            assert (pre_cutoff - pre.index[0]).days <= 7 and (post.index[0] - post_cutoff).days <= 7
            change = (post.iloc[0] - pre.iloc[0]).unstack()
            for tenor in ("5y", "10y"):
                rows.append({"aofm_date": event.aofm_date, "window": window, "tenor": tenor,
                             "quote_start": pre.index[0], "quote_end": post.index[0],
                             "guidance_revision_aud_bn": event.guidance_revision_aud_bn,
                             "delta_govt_yield_bps": 100 * change.loc["foreign_govt_yield", tenor],
                             "delta_swap_bps": 100 * change.loc["foreign_swap", tenor],
                             "spread_compression_bps": -change.loc["foreign_swap_spread_bps", tenor],
                             "delta_relative_ust_convenience_bps": change.loc["x_govt_raw_bps", tenor]})
    return pd.DataFrame(rows)


def plot_case(panel, output):
    main = panel.loc[panel.band.eq("primary") & panel.reference_yield.eq(.04)]
    fig, axes = plt.subplots(2, 2, figsize=(10.6, 6), sharex=True, layout="constrained")
    for i, (tenor, group) in enumerate(main.groupby("tenor", sort=False)):
        label = "5Y [4, 6)" if tenor == "5y" else "10Y [9, 11)"
        x = group.month
        supply = axes[0, i]
        supply.plot(x, group.outside_dv01, color="#007C72", label="Outside RBA")
        supply.plot(x, group.gross_dv01, color="#9AA8B0", linestyle="--", label="Gross")
        supply.set(title=label, ylabel="AUD mn per bp", ylim=(0, None))
        supply.legend(frameon=False, loc="lower right")
        rates = axes[1, i]
        for field, desc, color in [
            ("cash_minus_swap_bps", "Government yield minus swap", "#212F45"),
            ("foreign_govt_yield", "Government yield", "#BB623F"),
            ("foreign_swap", "Swap rate", "#6A8BA7"),
        ]:
            rates.plot(x, group[field] - group[field].iloc[0], label=desc, color=color)
        rates.axhline(0, color=".8", linewidth=.7)
        rates.set(ylabel="Change since March 2023 (bp)")
        rates.legend(frameon=False, fontsize=8)
        for ax in (supply, rates):
            ax.grid(axis="y", alpha=.2)
            ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Australia | Maturity-matched government bond supply and pricing")
    fig.savefig(output / "australia_duration_supply.png", dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output/australia_duration_supply")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rates = load_rates()
    supply = monthly_supply(load_bonds())
    panel = supply.merge(monthly_prices(rates), on=["month", "tenor"], validate="m:1")
    assert len(panel) == 480
    for name, data in [("monthly_panel", panel), ("endpoint_summary", endpoint_summary(panel)),
                       ("monthly_associations", associations(panel)),
                       ("announcement_windows", announcement_windows(rates))]:
        data.to_csv(args.output / f"{name}.csv", index=False, float_format="%.8f")
    plot_case(panel, args.output)


if __name__ == "__main__":
    main()
