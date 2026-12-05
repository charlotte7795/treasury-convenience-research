"""Quarterly supply changes and foreign bond-minus-swap repricing; descriptive only."""

import json

import numpy as np
import pandas as pd
from scipy.stats import t

from src.analyze_stress_supply_pilot import PUBLIC_PANEL, german_general_government
from src.analyze_treasury_interim import CLEAN, FIGURE, ROOT, TABLE, plt
from src.refresh_treasury_5y10y import PANEL

BASE = ("CAD", "GBP", "SEK")
COHORTS = {"three_matched": BASE, "plus_Germany_general": (*BASE, "EUR"),
           "four_with_D30_NZD": (*BASE, "NZD"),
           "five_with_D30_NZD_and_Germany": (*BASE, "NZD", "EUR")}
D30 = ROOT / "data/official/rbnz_d30_2026-11-17/hd30.xlsx"
LEGS = ["foreign_swap_spread_bps", "foreign_govt_yield", "foreign_swap"]
Y = ["d_bond_minus_swap_bps", "d_govt_bps", "d_swap_bps"]
X = ["net_flow_10pp", "gross_flow_10pp", "cb_release_10pp"]


def nzd_d30_bridge():
    """Reconcile nominal debt and remove the same non-market issuance from both legs."""
    codes = {"ROSI.MAA1.P1": "d30_total_bn", "ROSN.MAB2.P1ZZD": "d30_rbnz_bn",
             "ROSN.MAF1.P1": "d30_secondary_bn", "ROSN.MAB2.P1ZZP7": "d30_eqc_bn"}
    raw = pd.read_excel(D30, sheet_name="Data", header=4)
    units = pd.read_excel(D30, sheet_name="Data", header=None, nrows=5)
    for code in codes:
        assert units.iloc[3, raw.columns.get_loc(code)] == "NZDm"
    meta = pd.read_excel(D30, sheet_name="Table Description", header=None).set_index(0)[1]
    assert meta["Published Date"] == pd.Timestamp("2026-11-17")
    assert "nominal value" in meta["Table"]
    raw = raw.rename(columns={raw.columns[0]: "month", **codes}).set_index("month")
    monthly = raw[list(codes.values())].apply(pd.to_numeric) / 1000
    assert isinstance(monthly.index, pd.DatetimeIndex) and monthly.index.is_unique
    assert monthly.index.is_month_end.all()
    assert pd.period_range(monthly.index.min(), monthly.index.max(), freq="M").size == len(monthly)
    nominal = pd.read_excel(ROOT / "data/official/stress_supply_2026-11-03/nzdm_bonds_history.xlsx",
                            sheet_name="Month_end", header=5)
    nominal = nominal.loc[nominal.Type.eq("Nominal")]
    amounts = nominal.iloc[:, 6:].apply(pd.to_numeric)
    assert amounts.shape[1] == 5 and amounts.notna().all().all()
    amounts.columns = ["nzdm_total_bn", "nzdm_nonmarket_rbnz_bn", "nzdm_eqc_bn",
                       "nzdm_sresl_bn", "nzdm_market_bn"]
    grouped = amounts.groupby(nominal["Month end"]).sum() / 1000
    monthly = monthly.join(grouped, how="left")
    monthly["total_reconciliation_bn"] = monthly.d30_total_bn - monthly.nzdm_total_bn
    monthly["outstanding_lcu_bn"] = monthly.nzdm_market_bn
    monthly["cb_held_lcu_bn"] = monthly.d30_rbnz_bn - monthly.nzdm_nonmarket_rbnz_bn
    monthly["net_outside_rbnz_bn"] = monthly.outstanding_lcu_bn - monthly.cb_held_lcu_bn
    monthly["secondary_bridge_error_bn"] = monthly.net_outside_rbnz_bn - (
        monthly.d30_secondary_bn - monthly.nzdm_sresl_bn)
    monthly["scope_reconciled"] = (
        monthly.total_reconciliation_bn.abs().le(.002)
        & monthly.secondary_bridge_error_bn.abs().le(.002)
        & monthly.cb_held_lcu_bn.ge(0)
        & monthly.cb_held_lcu_bn.le(monthly.outstanding_lcu_bn))
    # Do not fill blank EQC cells or promote unmatched historical months into the regression.
    return monthly


def correct_scope(stock):
    """Retain the original collection, but do not reuse non-market NZDM issuance as QE holdings."""
    result = stock.copy()
    nz = result.currency.eq("NZD")
    result.loc[nz, ["outstanding_lcu_bn", "cb_held_lcu_bn", "net_supply_pct_gdp"]] = np.nan
    result.loc[nz, "coverage"] = "WITHDRAWN: NZDM RBNZ column is non-market issuance, not total holdings"
    audit = pd.DataFrame([
        ["CAD", "Included", "G4 bonds at published par; excludes bills, government accounts and index uplift"],
        ["GBP", "Included with qualification", "Conventional gilts; monetary-policy APF only"],
        ["SEK", "Included", "Conventional bonds matched to SO1xxx Riksbank holdings"],
        ["EUR", "Separate scope sensitivity", "Long-term German general government, not federal-only Bunds"],
        ["NZD", "Excluded / prior net-supply result withdrawn", "NZDM Definition tab identifies RBNZ column as non-market issuance; marketable LSAP holdings missing"],
        ["AUD", "Excluded from dynamics", "Only one verified gross-stock anchor; no matched historical stock panel"],
        ["CHF", "Excluded", "Matching central-bank holdings not verified"],
        ["DKK", "Excluded", "Matching central-bank holdings not verified"],
    ], columns=["currency", "status", "definition"])
    return result, audit


def build_panel(stock, raw, germany, currencies=None):
    currencies = list(currencies) if currencies is not None else [*BASE, "NZD", "EUR"]
    stock = stock.loc[stock.currency.isin(currencies)].copy()
    de = stock.currency.eq("EUR")
    aligned = germany.reindex(stock.loc[de, "quarter_end"])
    stock.loc[de, ["outstanding_lcu_bn", "cb_held_lcu_bn"]] = aligned[
        ["outstanding_lcu_bn", "cb_held_lcu_bn"]].to_numpy()
    assert not stock.duplicated(["currency", "quarter_end"]).any()
    stock = stock.sort_values(["currency", "quarter_end"])
    previous_gdp = stock.groupby("currency").nominal_gdp_4q_lcu_bn.shift()
    for column, source, sign in [("gross_flow_10pp", "outstanding_lcu_bn", 1),
                                 ("cb_release_10pp", "cb_held_lcu_bn", -1)]:
        stock[column] = sign * stock.groupby("currency")[source].diff() / previous_gdp * 10
    stock["net_flow_10pp"] = stock.gross_flow_10pp + stock.cb_release_10pp
    direct = stock.groupby("currency").apply(
        lambda g: (g.outstanding_lcu_bn - g.cb_held_lcu_bn).diff(), include_groups=False
    ).reset_index(level=0, drop=True).reindex(stock.index)
    np.testing.assert_allclose(stock.net_flow_10pp, 10 * direct / previous_gdp, equal_nan=True)
    stock["lag_net_flow_10pp"] = stock.groupby("currency").net_flow_10pp.shift()
    selected = raw.loc[raw.is_selected_regime_by_public_break & raw.currency.isin(currencies)].copy()
    assert not selected.duplicated(["currency", "tenor", "date"]).any()
    selected["month"] = selected.date.dt.to_period("M")
    grouped = selected.groupby(["currency", "tenor", "month"])
    monthly = grouped[LEGS].mean()
    good = grouped.size().ge(15) & grouped.regime.nunique().eq(1)
    monthly = monthly.where(good)
    monthly["regime"] = grouped.regime.first().where(good)
    monthly = monthly.reset_index()
    monthly["quarter_end"] = monthly.month.dt.asfreq("Q").dt.to_timestamp(how="end").dt.normalize()
    by_quarter = monthly.groupby(["currency", "tenor", "quarter_end"])
    outcomes = by_quarter[LEGS].mean()
    complete = by_quarter[LEGS].count().eq(3).all(axis=1) & by_quarter.regime.nunique().eq(1)
    outcomes = outcomes.where(complete).reset_index().sort_values(["currency", "tenor", "quarter_end"])
    outcomes["bond_minus_swap_bps"] = -outcomes.foreign_swap_spread_bps
    outcomes["govt_bps"] = 100 * outcomes.foreign_govt_yield
    outcomes["swap_bps"] = 100 * outcomes.foreign_swap
    np.testing.assert_allclose(outcomes.bond_minus_swap_bps,
                               outcomes.govt_bps - outcomes.swap_bps, atol=1e-8, equal_nan=True)
    outcomes["regime"] = by_quarter.regime.first().reindex(
        pd.MultiIndex.from_frame(outcomes[["currency", "tenor", "quarter_end"]])).to_numpy()
    groups = outcomes.groupby(["currency", "tenor"])
    adjacent = outcomes.quarter_end.dt.to_period("Q").astype("int64").sub(
        groups.quarter_end.shift().dt.to_period("Q").astype("int64")).eq(1)
    stable = adjacent & outcomes.regime.eq(groups.regime.shift())
    for source in ["bond_minus_swap_bps", "govt_bps", "swap_bps"]:
        outcomes["d_" + source] = groups[source].diff().where(stable)
    data = outcomes.merge(stock, on=["currency", "quarter_end"], how="inner", validate="m:1")
    data = data.loc[data.quarter_end.between("2023-01-01", "2026-06-30")]
    assert not data.duplicated(["currency", "tenor", "quarter_end"]).any()
    return data


def estimate(frame, predictors, time_effects=True, hac=2):
    columns = predictors + Y
    effects = pd.get_dummies(frame.currency, dtype=float).to_numpy()
    if time_effects:
        effects = np.column_stack([effects, pd.get_dummies(frame.quarter_end, dtype=float).iloc[:, 1:]])
    values = frame[columns].to_numpy()
    residualized = values - effects @ np.linalg.lstsq(effects, values, rcond=None)[0]
    x, outcomes = residualized[:, :len(predictors)], residualized[:, len(predictors):]
    assert np.linalg.matrix_rank(x) == len(predictors)
    beta = np.linalg.lstsq(x, outcomes, rcond=None)[0]
    np.testing.assert_allclose(beta[:, 0], beta[:, 1] - beta[:, 2], atol=1e-9)
    periods = pd.DatetimeIndex(frame.quarter_end).to_period("Q").asi8
    n_quarters = len(np.unique(periods))
    df = len(frame) - np.linalg.matrix_rank(effects) - len(predictors)
    assert df > 0 and n_quarters >= 8
    bread = np.linalg.inv(x.T @ x)
    rows = []
    for j, outcome in enumerate(Y):
        error = outcomes[:, j] - x @ beta[:, j]
        scores = np.zeros((periods.max() - periods.min() + 1, len(predictors)))
        np.add.at(scores, periods - periods.min(), x * error[:, None])
        meat = scores.T @ scores
        for lag in range(1, hac + 1):
            cross = scores[lag:].T @ scores[:-lag]
            meat += (1 - lag / (hac + 1)) * (cross + cross.T)
        covariance = bread @ meat @ bread * len(frame) / df
        se = np.sqrt(np.maximum(0, covariance.diagonal()))
        critical = t.ppf(.975, n_quarters - 1)
        for i, predictor in enumerate(predictors):
            rows.append(dict(
                outcome=outcome, predictor=predictor, beta=beta[i, j], se=se[i],
                ci_low=beta[i, j] - critical * se[i], ci_high=beta[i, j] + critical * se[i],
                n=len(frame), quarters=n_quarters, countries=frame.currency.nunique(),
                first_quarter=frame.quarter_end.min(), last_quarter=frame.quarter_end.max(),
                hac_quarters=hac, residualized_exposure_sd=x[:, i].std(ddof=0),
                inference="Exploratory quarter-score HAC; t(T-1) intervals; no multiplicity correction",
            ))
    return pd.DataFrame(rows)


def fit_models(panel):
    rows = []
    for label, currencies in COHORTS.items():
        for tenor in ("5y", "10y"):
            sample = panel.loc[panel.currency.isin(currencies) & panel.tenor.eq(tenor)].dropna(subset=X + Y + ["lag_net_flow_10pp"])
            assert sample.groupby("quarter_end").currency.nunique().eq(len(currencies)).all()
            for omitted in ("none", *currencies):
                group = sample.loc[sample.currency.ne(omitted)]
                specs = {"net": [X[0]], "gross_and_cb": X[1:]}
                if omitted == "none":
                    specs["lag_net"] = ["lag_net_flow_10pp"]
                for name, predictors in specs.items():
                    for hac in ([2, 4] if omitted == "none" else [2]):
                        rows.append(estimate(group, predictors, hac=hac).assign(
                            cohort=label, tenor=tenor, omitted=omitted, spec=name))
    return pd.concat(rows, ignore_index=True)


def figures(panel, fits):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    for ax, tenor in zip(axes, ["5y", "10y"]):
        view = fits.query("tenor == @tenor and omitted == 'none' and hac_quarters == 2 and spec != 'lag_net' and outcome == @Y[0]")
        for j, (cohort, color) in enumerate([("three_matched", "#007C72"), ("plus_Germany_general", "#AD6926")]):
            part = view.query("cohort == @cohort").set_index("predictor").reindex(X)
            offset = (j - .5) * .15
            ax.errorbar(part.beta, np.arange(3) + offset,
                        xerr=[part.beta - part.ci_low, part.ci_high - part.beta], fmt="o",
                        color=color, capsize=3, label="3 markets" if j == 0 else "+ Germany (broader)")
        ax.axvline(0, color="0.4", linewidth=.8)
        ax.set(yticks=np.arange(3), yticklabels=["Net balance change", "Gross balance change", "CB holdings reduction"],
               title=tenor.upper(), xlabel="Bond-minus-swap change (bps per 10 GDP pp)")
        ax.invert_yaxis()
        ax.grid(axis="x", alpha=.2)
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("Supply changes and repricing | 2023 Q1–2026 Q2\nCountry and quarter effects; exploratory 95% intervals", fontsize=12)
    fig.savefig(FIGURE / "supply_dynamic_coefficients.png", dpi=170)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    for currency, group in panel.query("tenor == '5y' and currency != 'NZD'").groupby("currency"):
        ratio = 100 * (group.outstanding_lcu_bn - group.cb_held_lcu_bn) / group.nominal_gdp_4q_lcu_bn
        axes[0].plot(group.quarter_end, ratio, label=currency)
        axes[1].plot(group.quarter_end, group.bond_minus_swap_bps - group.bond_minus_swap_bps.iloc[0], label=currency)
    axes[0].set(title="Recorded net bond balance / GDP", ylabel="GDP percentage points")
    axes[1].set(title="5Y foreign bond minus swap", ylabel="Change from 2023 Q1 (bps)")
    for ax in axes:
        ax.grid(alpha=.2)
        ax.tick_params(axis="x", rotation=30)
    axes[0].legend(ncol=3, frameon=False, fontsize=8)
    fig.suptitle("Latest-vintage descriptive comparison | German scope is broader", fontsize=12)
    fig.savefig(FIGURE / "supply_dynamic_paths.png", dpi=170)
    plt.close(fig)


def nzd_figure(quarters, fits):
    fig, axes = plt.subplots(1, 3, figsize=(14, 4), layout="constrained")
    axes[0].plot(quarters.index, quarters.nzdm_market_bn, label="Old net proxy (invalid)", linestyle="--", color="0.5")
    axes[0].plot(quarters.index, quarters.net_outside_rbnz_bn, label="Corrected outside-RBNZ stock", color="#007C72")
    axes[0].set(title="NZD nominal bonds: scope correction", ylabel="NZD billions")
    axes[0].tick_params(axis="x", rotation=30)
    axes[0].legend(fontsize=7, frameon=False)
    for ax, tenor in zip(axes[1:], ["5y", "10y"]):
        view = fits.query("tenor == @tenor and omitted == 'none' and hac_quarters == 2 and spec == 'net' and outcome == @Y[0]")
        view = view.set_index("cohort").reindex(COHORTS)
        ax.errorbar(view.beta, np.arange(4), xerr=[view.beta-view.ci_low, view.ci_high-view.beta],
                    fmt="o", capsize=3, color="#007C72")
        ax.axvline(0, linewidth=.8, color="0.5")
        ax.set(yticks=np.arange(4), yticklabels=["Original 3", "3 + Germany", "3 + NZD (D30)", "3 + NZD + Germany"],
               title=f"{tenor.upper()} net-change slope", xlabel="bps per 10 GDP pp")
        ax.invert_yaxis()
    for ax in axes:
        ax.grid(alpha=.2)
    fig.suptitle("D30 nominal holdings, not LSAP-only | 14-quarter rate-change tests; exploratory 95% intervals", fontsize=11)
    fig.savefig(FIGURE / "nzd_d30_supply_sensitivity.png", dpi=170)
    plt.close(fig)


def main():
    stock = pd.read_csv(PUBLIC_PANEL, parse_dates=["quarter_end"])
    stock, audit = correct_scope(stock)
    monthly = nzd_d30_bridge()
    monthly.to_csv(CLEAN / "nzd_d30_monthly_bridge.csv", index_label="month")
    nz = stock.currency.eq("NZD")
    quarters = monthly.reindex(stock.loc[nz, "quarter_end"])
    assert len(quarters) == 19 and quarters.scope_reconciled.eq(True).all()
    amounts = ["outstanding_lcu_bn", "cb_held_lcu_bn"]
    stock.loc[nz, amounts] = quarters[amounts].to_numpy()
    stock.loc[nz, "net_supply_pct_gdp"] = 100 * (stock.loc[nz, amounts[0]] - stock.loc[nz, amounts[1]]) / stock.loc[nz, "nominal_gdp_4q_lcu_bn"]
    stock.loc[nz, "coverage"] = "D30 corrected: nominal market stock less matched RBNZ holdings; not LSAP-only"
    audit.loc[audit.currency.eq("NZD"), ["status", "definition"]] = [
        "Included via D30; former result stays withdrawn",
        "NZDM market nominal bonds; D30 RBNZ nominal holdings minus NZDM non-market RBNZ issuance; not LSAP-only"]
    quarters.to_csv(TABLE / "nzd_d30_quarterly_scope_audit.csv", index_label="quarter_end")
    stock.to_csv(PUBLIC_PANEL.with_name("sovereign_stress_supply_corrected_panel.csv"), index=False)
    audit.to_csv(TABLE / "supply_scope_audit.csv", index=False)
    raw = pd.read_csv(PANEL, parse_dates=["date"], low_memory=False)
    panel = build_panel(stock, raw, german_general_government())
    panel.to_csv(CLEAN / "supply_dynamic_quarterly_panel.csv", index=False)
    fits = fit_models(panel)
    fits.to_csv(TABLE / "supply_dynamic_regressions.csv", index=False)
    figures(panel, fits)
    nzd_figure(quarters, fits)
    summary = {
        "run_date": "2026-12-04", "data_vintage": "November 3 collection plus November 17 RBNZ D30; October 9 rates",
        "sample": "2023Q1–2026Q2", "frequency": "actual quarters; no interpolation or backfill",
        "target": "foreign government yield minus local swap, bps",
        "exposure": "quarterly face-value balance change / previous-quarter trailing-four-quarter GDP; per 10 GDP pp",
        "cb_release": "negative holdings change, including maturities; not necessarily active sales",
        "boundaries": ["Not original-paper exact replication", "Not point-in-time or causal",
                       "Country and quarter effects remove common global repricing",
                       "14 quarterly shocks; country-quarter rows are not independent time shocks",
                       "NZD restored using D30 nominal holdings, excluding NZDM non-market issuance from both legs; not LSAP-only",
                       "All 19 NZD quarter-end nominal totals and secondary-market bridges reconcile within NZD 2 million",
                       "UK subtracts monetary-policy APF only; Germany includes general government",
                       "Rates are quarterly means of complete monthly means; supply is quarter-end"],
    }
    (TABLE / "supply_dynamic_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(fits.query("omitted == 'none' and hac_quarters == 2 and spec == 'net' and outcome == @Y[0]")[
        ["cohort", "tenor", "beta", "ci_low", "ci_high"]].round(3).to_string(index=False))
    return panel, fits


if __name__ == "__main__":
    main()
