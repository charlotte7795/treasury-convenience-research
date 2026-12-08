"""Monthly timing of AUD bond supply and bilateral Treasury convenience."""

import argparse
from pathlib import Path

import matplotlib.dates as mdates
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import t

from src.analyze_australia_duration_supply import END, START, load_bonds, monthly_supply
from src.analyze_treasury_interim import ROOT, calendar_hac, plt

FIELDS = ["x_govt_raw_bps", "x_rf_raw_bps", "us_swap_spread_bps", "foreign_swap_spread_bps"]
PRICE_SOURCE = ROOT / "data/derived/raw_g10_benchmark_eq6_5y10y_refreshed_panel.csv.gz"
OUTCOMES = ["convenience_change_bp", "au_spread_compression_bp"]
SUPPLY_CHANGE = "outside_dv01_change"
TENORS = ["5y", "10y"]


def prices(currency="AUD"):
    raw = pd.read_csv(PRICE_SOURCE, parse_dates=["date"], usecols=[
        "date", "currency", "tenor", "is_selected_regime_by_public_break", *FIELDS,
    ])
    selected = raw.loc[raw.currency.eq(currency) & raw.tenor.isin(TENORS)
                       & raw.date.between(START - pd.Timedelta(days=7), END)
                       & raw.is_selected_regime_by_public_break]
    aligned = selected.pivot(index="date", columns="tenor", values=FIELDS).dropna()
    last = aligned.groupby(aligned.index.to_period("M")).tail(1)
    dates = pd.date_range(START, END, freq="ME")
    assert last.index.to_period("M").equals(dates.to_period("M"))
    assert np.all(((dates - last.index).days >= 0) & ((dates - last.index).days <= 7))
    panels = []
    for tenor in TENORS:
        wide = last.xs(tenor, level="tenor", axis=1)
        price = pd.DataFrame({
            "quote_date": last.index, "convenience_bp": wide.x_govt_raw_bps.to_numpy(),
            "au_cash_minus_swap_bp": -wide.foreign_swap_spread_bps.to_numpy(),
            "usd_proxy_bp": wide.x_rf_raw_bps.to_numpy(),
            "us_swap_spread_bp": wide.us_swap_spread_bps.to_numpy(),
        }, index=dates)
        np.testing.assert_allclose(price.convenience_bp, price.au_cash_minus_swap_bp
                                   + price.usd_proxy_bp + price.us_swap_spread_bp, atol=1e-8)
        price[OUTCOMES + ["usd_proxy_change_bp", "us_swap_spread_change_bp"]] = price.iloc[:, 1:].diff().to_numpy()
        panels.append(price.rename_axis("month").reset_index().assign(tenor=tenor))
    return pd.concat(panels)


def match_data():
    supply = monthly_supply(load_bonds()).query("reference_yield == 0.04").copy()
    panel = supply.merge(prices(), on=["month", "tenor"], validate="m:1")
    panel = panel.sort_values(["band", "tenor", "month"]).reset_index(drop=True)
    groups = panel.groupby(["band", "tenor"], sort=False)
    panel[SUPPLY_CHANGE] = groups.outside_dv01.diff()
    assert groups.month.size().eq(40).all()
    for measure in [SUPPLY_CHANGE, *OUTCOMES]:
        panel["trailing_3m_" + measure] = groups[measure].transform(lambda x: x.rolling(3).sum())
    return panel


def lag_table(panel):
    rows = []
    for (band, tenor), group in panel.groupby(["band", "tenor"], sort=False):
        group = group.set_index("month")
        for lag in range(3):
            supply = group[SUPPLY_CHANGE].shift(lag)
            for outcome in OUTCOMES:
                pair = pd.concat([supply, group[outcome]], axis=1).dropna()
                x, y = pair[SUPPLY_CHANGE], pair[outcome]
                fit = sm.OLS(y, sm.add_constant(x)).fit()
                se = np.sqrt(calendar_hac(fit, pair.index, maxlags=3)[1, 1])
                beta = fit.params[SUPPLY_CHANGE]
                width = t.ppf(.975, fit.df_resid) * se
                nonzero = x.abs().gt(1e-8) & y.abs().gt(1e-8)
                same = np.sign(x[nonzero]).eq(np.sign(y[nonzero]))
                rows.append(dict(band=band, tenor=tenor, supply_lag_months=lag, outcome=outcome,
                                 n=len(pair), pearson=x.corr(y), beta=beta, ci_low=beta-width,
                                 ci_high=beta+width, same_sign=int(same.sum()), sign_n=int(nonzero.sum())))
    return pd.DataFrame(rows)


def year_table(panel):
    changed = panel.dropna(subset=[SUPPLY_CHANGE]).copy()
    changed["year"] = changed.month.dt.year
    rows = []
    for (band, tenor, year), group in changed.groupby(["band", "tenor", "year"]):
        x, y = group[SUPPLY_CHANGE], group.convenience_change_bp
        nonzero = x.abs().gt(1e-8) & y.abs().gt(1e-8)
        rows.append(dict(band=band, tenor=tenor, year=year,
                         first_change_month=group.month.min(), last_change_month=group.month.max(),
                         n=len(group), cumulative_dv01_change=x.sum(), cumulative_convenience_bp=y.sum(),
                         cumulative_au_spread_compression_bp=group.au_spread_compression_bp.sum(),
                         cumulative_usd_proxy_bp=group.usd_proxy_change_bp.sum(),
                         cumulative_us_swap_spread_bp=group.us_swap_spread_change_bp.sum(),
                         same_sign=int(np.sign(x[nonzero]).eq(np.sign(y[nonzero])).sum()),
                         sign_n=int(nonzero.sum())))
    return pd.DataFrame(rows)


def plot(panel, out):
    selected = panel.query("band == 'primary'")
    fig, axes = plt.subplots(4, 2, figsize=(12, 9), sharex=True, sharey="row", layout="constrained")
    fig.suptitle("Australia | Outside-RBA supply and bilateral U.S. Treasury convenience",
                 fontsize=15, fontweight="bold")
    for i, tenor in enumerate(TENORS):
        group = selected.loc[selected.tenor.eq(tenor)]
        dates = group.month
        axes[0, i].set_title(tenor.upper(), fontweight="bold")
        for j, (field, color, label) in enumerate([
            (SUPPLY_CHANGE, "#127d75", "Monthly DV01 change\n(AUD mn per bp)"),
            ("convenience_change_bp", "#275485", "Monthly convenience change\n(bp)"),
            ("trailing_3m_" + SUPPLY_CHANGE, "#127d75", "Trailing 3M DV01 change\n(AUD mn per bp)"),
            ("trailing_3m_convenience_change_bp", "#275485", "Trailing 3M convenience\n(bp)"),
        ]):
            ax = axes[j, i]
            if j < 2:
                ax.bar(dates, group[field], width=19, color=color, alpha=.88)
            else:
                ax.plot(dates, group[field], color=color, lw=2)
                if j == 3:
                    ax.plot(dates, group.trailing_3m_au_spread_compression_bp, color="#ad542d",
                            linestyle="--", lw=1.5, label="AUD spread compression")
                    if i == 0:
                        ax.legend(loc="upper left", frameon=False, fontsize=8)
            ax.axhline(0, color="#647585", linewidth=.7)
            ax.grid(axis="y", alpha=.20)
            ax.spines[["top", "right"]].set_visible(False)
            if i == 0:
                ax.set_ylabel(label, fontsize=9)
        axes[-1, i].xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
        axes[-1, i].xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
        axes[-1, i].tick_params(axis="x", labelsize=8, labelrotation=17)
    fig.savefig(out / "Australia_Supply_Convenience_Timing.png", dpi=170)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output/australia_supply_timing")
    out = parser.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    panel = match_data()
    for name, data in [("monthly", panel), ("lag_diagnostics", lag_table(panel)),
                       ("calendar_year_diagnostics", year_table(panel))]:
        data.to_csv(out / (name + ".csv"), index=False, float_format="%.8f")
    plot(panel, out)


if __name__ == "__main__":
    main()
