"""Locked final mechanism tests and advisor figures; no specification search or live refresh."""

import json
import textwrap

import numpy as np
import pandas as pd
from scipy.stats import t

from src.analyze_stress_supply_pilot import german_general_government
from src.analyze_supply_dynamics import build_panel, nzd_d30_bridge, Y, X
from src.analyze_treasury_interim import ROOT, CLEAN, TABLE, plt
from src.analyze_treasury_model_selection import COHORT
from src.refresh_treasury_5y10y import PANEL
from src import analyze_sovereign_cds as cds
from src.review_trading_evaluation import run as trading_run

OUT = ROOT / "output/final_execution_2026-12-04"
CORE = ("CAD", "GBP", "NZD", "SEK")
START, END = pd.Timestamp("2023-03-31"), pd.Timestamp("2026-06-30")
SCOPE = {
    "CAD": "G4 par bonds/notes; conventional-only and denomination scope qualified",
    "GBP": "Conventional gross gilts minus monetary-policy APF, not all BoE holdings",
    "NZD": "Marketable nominal NZGB minus corrected D30 marketable RBNZ nominal holdings",
    "SEK": "Conventional nominal bonds matched to SO1xxx; exclude green and indexed",
    "EUR": "German S13 long-term face debt minus euro-area central-bank holdings; NOT Bund-only",
}
COLORS = ["#007C72", "#B45C38", "#426B9A", "#946240", "#7265A7", "#52793E"]


def savefig(fig, name, source):
    fig.text(.01, -.1, textwrap.fill(source,150), fontsize=8, color="0.35")
    fig.savefig(OUT / "figures" / f"{name}.png", dpi=180, bbox_inches="tight")
    fig.savefig(OUT / "figures" / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)


def load_stock():
    stock = pd.read_csv(ROOT / "outputs/samim-stress-supply/sovereign_stress_supply_corrected_panel.csv",
                        parse_dates=["quarter_end"])
    bridge = nzd_d30_bridge().reindex(stock.loc[stock.currency.eq("NZD"), "quarter_end"])
    assert bridge.scope_reconciled.all()
    np.testing.assert_allclose(stock.loc[stock.currency.eq("NZD"), "cb_held_lcu_bn"], bridge.cb_held_lcu_bn)
    germany = german_general_government()
    mask = stock.currency.eq("EUR")
    stock.loc[mask, ["outstanding_lcu_bn", "cb_held_lcu_bn"]] = germany.reindex(
        stock.loc[mask, "quarter_end"])[["outstanding_lcu_bn", "cb_held_lcu_bn"]].to_numpy()
    # Australia is included only from a separately verified nominal face-value bridge.
    au_path = OUT / "australia_verified_quarterly.csv"
    if au_path.exists():
        au = pd.read_csv(au_path, parse_dates=["quarter_end"])
        assert au.scope_reconciled.eq(True).all() and len(au) == 19
        mask = stock.currency.eq("AUD")
        stock.loc[mask, ["outstanding_lcu_bn", "cb_held_lcu_bn"]] = au.set_index("quarter_end").reindex(
            stock.loc[mask, "quarter_end"])[["outstanding_lcu_bn", "cb_held_lcu_bn"]].to_numpy()
        SCOPE["AUD"] = "AOFM settlement AUD nominal Treasury Bonds including nominal green bond, minus RBA nominal Commonwealth holdings"
    currencies = list(CORE) + (["AUD"] if au_path.exists() else []) + ["EUR"]
    stock = stock.loc[stock.currency.isin(currencies)].sort_values(["currency", "quarter_end"])
    assert stock[["outstanding_lcu_bn", "cb_held_lcu_bn", "nominal_gdp_4q_lcu_bn"]].notna().all().all()
    assert stock.cb_held_lcu_bn.ge(0).all() and stock.cb_held_lcu_bn.le(stock.outstanding_lcu_bn).all()
    stock["net_lcu_bn"] = stock.outstanding_lcu_bn - stock.cb_held_lcu_bn
    stock["coverage_limitation"] = stock.currency.map(SCOPE)
    stock.to_csv(OUT / "supply_stock_panel.csv", index=False)
    germany.assign(scope=SCOPE["EUR"]).to_csv(OUT / "germany_scope_verified.csv")
    return stock, currencies


def endpoint_accounting(stock, raw):
    selected = raw.loc[raw.is_selected_regime_by_public_break & raw.currency.isin(stock.currency)
                       & raw.tenor.isin(["5y", "10y"])]
    marks = selected.pivot(index="date", columns=["currency", "tenor"],
                           values="foreign_swap_spread_bps").dropna()
    assert marks.shape[1] == stock.currency.nunique() * 2
    days = [marks.loc[:endpoint].index[-1] for endpoint in (START, END)]
    assert all(0 <= (end-day).days <= 7 for end, day in zip((START, END), days))
    rows = []
    for currency, frame in stock.groupby("currency"):
        endpoints = frame.set_index("quarter_end").loc[[START, END]]
        first, last = endpoints.iloc[0], endpoints.iloc[1]
        gross, held = [last[c]-first[c] for c in ("outstanding_lcu_bn", "cb_held_lcu_bn")]
        net = gross - held
        for tenor in ("5y", "10y"):
            spread_first, spread_last = marks.loc[days, (currency, tenor)]
            row = dict(currency=currency, tenor=tenor, stock_start=START, stock_end=END,
                       rate_start=days[0], rate_end=days[1], stock_quarters=len(frame),
                       gross_start_bn=first.outstanding_lcu_bn, gross_end_bn=last.outstanding_lcu_bn,
                       holdings_start_bn=first.cb_held_lcu_bn, holdings_end_bn=last.cb_held_lcu_bn,
                       net_start_bn=first.net_lcu_bn, net_end_bn=last.net_lcu_bn,
                       delta_gross_bn=gross, delta_holdings_bn=held, delta_net_bn=net,
                       delta_gross_fixed_gdp_pp=100*gross/first.nominal_gdp_4q_lcu_bn,
                       holdings_reduction_fixed_gdp_pp=-100*held/first.nominal_gdp_4q_lcu_bn,
                       delta_net_fixed_gdp_pp=100*net/first.nominal_gdp_4q_lcu_bn,
                       gdp_denominator_effect_pp=100*last.net_lcu_bn*(1/last.nominal_gdp_4q_lcu_bn-1/first.nominal_gdp_4q_lcu_bn),
                       spread_start_bps=spread_first, spread_end_bps=spread_last,
                       swap_spread_change_bps=spread_last-spread_first,
                       spread_compression_bps=spread_first-spread_last,
                       coverage_limitation=SCOPE[currency],
                       flow_interpretation=("Settled issuance identified; scheduled maturities and small stock-flow residual retained; RBA reduction maturity-aligned, not gross-sales certification"
                                            if currency == "AUD" else "Stock changes, not independently verified issuance or active CB sales"))
            for label, field in [("gross", "outstanding_lcu_bn"), ("holdings", "cb_held_lcu_bn"), ("net", "net_lcu_bn")]:
                row[f"delta_{label}_ratio_pp"] = 100*(last[field]/last.nominal_gdp_4q_lcu_bn-first[field]/first.nominal_gdp_4q_lcu_bn)
            np.testing.assert_allclose(row["delta_net_ratio_pp"], row["delta_net_fixed_gdp_pp"]+row["gdp_denominator_effect_pp"], atol=1e-10)
            rows.append(row)
    result = pd.DataFrame(rows)
    result.to_csv(OUT / "country_supply_endpoint_comparison.csv", index=False)
    return result


def uk_cb_flow_bridge(endpoints):
    """APF nominal transaction records distinguish active sales from maturing holdings."""
    operations = []
    for name, sign in [("purchases",1),("sales",-1)]:
        p = pd.read_excel(ROOT/f"data/official/stress_supply_2026-11-03/boe_apf_{name}.xlsx",header=1)
        p = p.loc[p.ISIN.notna()].copy()
        suffix = p["Bond\n"].str.extract(r"_(\d{2})(\d{2})(\d{2})$",expand=True)
        p["maturity"] = pd.to_datetime("20"+suffix[2]+suffix[1]+suffix[0],format="%Y%m%d").to_numpy()
        p["amount_bn"] = sign*pd.to_numeric(p["Total allocation (nominal £mn)"])/1000
        operations.append(p)
    trades = pd.concat(operations)
    within = trades["Settlement date"].gt(START) & trades["Settlement date"].le(END)
    purchases = trades.loc[within & trades.amount_bn.gt(0),"amount_bn"].sum()
    sales = -trades.loc[within & trades.amount_bn.lt(0),"amount_bn"].sum()
    matured = trades.loc[trades.maturity.gt(START) & trades.maturity.le(END)
                        & trades["Settlement date"].le(trades.maturity)].groupby("ISIN").amount_bn.sum()
    assert matured.ge(-1e-6).all()
    row = endpoints.query("currency == 'GBP' and tenor == '5y'").iloc[0]
    residual = row.delta_holdings_bn-(purchases-sales-matured.sum())
    assert abs(residual)<.002
    pd.DataFrame([dict(currency="GBP",start=START,end=END,nominal_purchases_bn=purchases,
                       active_apf_sales_bn=sales,passive_maturity_runoff_bn=matured.sum(),
                       observed_holdings_change_bn=row.delta_holdings_bn,reconciliation_error_bn=residual,
                       scope="Monetary-policy APF only; actual settlement/ISIN nominal records")]).to_csv(
                           OUT/"uk_apf_active_passive_bridge.csv",index=False)


def panel_fit(frame, predictors, outcomes=Y, hac=2):
    """Country/quarter FE; calendar-quarter summed-score HAC with small-T intervals."""
    assert not frame.duplicated(["currency", "quarter_end"]).any()
    effects = np.column_stack([pd.get_dummies(frame.currency, dtype=float),
                               pd.get_dummies(frame.quarter_end, dtype=float).iloc[:, 1:]])
    values = frame[predictors + outcomes].to_numpy()
    within = values-effects @ np.linalg.lstsq(effects, values, rcond=None)[0]
    x, y = within[:, :len(predictors)], within[:, len(predictors):]
    rank = np.linalg.matrix_rank(effects)
    df = len(frame)-rank-len(predictors)
    quarters = pd.DatetimeIndex(frame.quarter_end).to_period("Q").asi8
    ntime = len(np.unique(quarters))
    assert df > 0 and ntime >= 8 and np.linalg.matrix_rank(x) == len(predictors)
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    bread = np.linalg.inv(x.T @ x)
    results = []
    for j, outcome in enumerate(outcomes):
        error = y[:, j]-x @ beta[:, j]
        score = np.zeros((quarters.max()-quarters.min()+1, len(predictors)))
        np.add.at(score, quarters-quarters.min(), x*error[:, None])
        meat = score.T @ score
        for lag in range(1, hac+1):
            cross = score[lag:].T @ score[:-lag]
            meat += (1-lag/(hac+1))*(cross+cross.T)
        se = np.sqrt(np.maximum(0, np.diag(bread @ meat @ bread * len(frame)/df)))
        critical = t.ppf(.975, ntime-1)
        for k, predictor in enumerate(predictors):
            results.append(dict(outcome=outcome, predictor=predictor, beta=beta[k,j], se=se[k],
                                ci_low=beta[k,j]-critical*se[k], ci_high=beta[k,j]+critical*se[k],
                                within_r2=1-(error@error)/(y[:,j]@y[:,j]), n=len(frame),
                                quarters=ntime, countries=frame.currency.nunique(), residual_df=df,
                                country_list=" ".join(sorted(frame.currency.unique())),
                                first_quarter=frame.quarter_end.min(), last_quarter=frame.quarter_end.max(),
                                hac_quarters=hac, within_exposure_sd=x[:,k].std(ddof=0),
                                effect_one_within_sd_bps=beta[k,j]*x[:,k].std(ddof=0)))
    return pd.DataFrame(results)


def supply_tests(panel, australia):
    cohorts = {"core4": CORE, "core4_plus_Germany_broader": (*CORE, "EUR")}
    if australia:
        cohorts.update(core4_plus_Australia=(*CORE, "AUD"),
                       core4_plus_Australia_Germany=(*CORE, "AUD", "EUR"))
    specifications = {"net": [X[0]], "gross": [X[1]], "lag_net": ["lag_net_flow_10pp"],
                      "gross_and_cb": X[1:]}
    rows = []
    for cohort, countries in cohorts.items():
        for tenor in ("5y", "10y"):
            same = panel.loc[panel.currency.isin(countries) & panel.tenor.eq(tenor)].dropna(subset=X+Y+["lag_net_flow_10pp"])
            assert same.groupby("quarter_end").currency.nunique().eq(len(countries)).all()
            for omit in ("none", *countries):
                group = same.loc[same.currency.ne(omit)]
                for name, predictors in specifications.items():
                    for hac in ([2,4] if omit == "none" else [2]):
                        rows.append(panel_fit(group, predictors, hac=hac).assign(
                            cohort=cohort, tenor=tenor, spec=name, omitted=omit))
    fits = pd.concat(rows, ignore_index=True)
    fits.to_csv(OUT / "supply_final_regressions.csv", index=False)
    # Compare tenor sensitivities with one paired outcome, not independent t statistics.
    index = ["currency", "quarter_end"]
    difference = panel.pivot(index=index, columns="tenor", values=Y[0])
    difference["tenor_contrast_bps"] = difference["10y"]-difference["5y"]
    pair = panel.loc[panel.tenor.eq("5y")].merge(difference.tenor_contrast_bps, on=index, validate="1:1")
    contrast = []
    for cohort, countries in cohorts.items():
        group = pair.loc[pair.currency.isin(countries)].dropna(subset=[X[0], "tenor_contrast_bps"])
        contrast.append(panel_fit(group, [X[0]], ["tenor_contrast_bps"]).assign(cohort=cohort))
    pd.concat(contrast).to_csv(OUT / "supply_tenor_contrast.csv", index=False)
    return fits


def joint_supply_cds(panel, allowed):
    quotes, _ = cds.load_cds(cds.INPUT)
    rates, _ = cds.load_repo(ROOT)
    daily = quotes.merge(rates, on=cds.KEY, validate="1:1")
    months = cds.monthly(daily, ["cds", *cds.OUTCOMES])
    months["quarter_end"] = months.month.dt.asfreq("Q").dt.end_time.dt.normalize()
    regime = daily.assign(month=daily.date.dt.to_period("M")).groupby(["currency", "tenor", "month"]).regime.first()
    months = months.merge(regime.rename("regime"), on=["currency", "tenor", "month"], validate="1:1")
    grouped = months.groupby(["currency", "tenor", "quarter_end"])
    q = grouped[["cds", *cds.OUTCOMES]].mean().where(
        grouped[["cds", *cds.OUTCOMES]].count().eq(3).all(axis=1) & grouped.regime.nunique().eq(1)).reset_index()
    q = q.merge(grouped.regime.first().rename("regime"), on=["currency", "tenor", "quarter_end"], validate="1:1")
    q = q.sort_values(["currency", "tenor", "quarter_end"])
    g = q.groupby(["currency", "tenor"])
    adjacent = q.quarter_end.dt.to_period("Q").astype("int64").sub(
        g.quarter_end.shift().dt.to_period("Q").astype("int64")).eq(1)
    for col in ["cds", *cds.OUTCOMES]:
        q["d_"+col] = g[col].diff().where(adjacent & q.regime.eq(g.regime.shift()))
    group = panel.drop(columns=Y).merge(q[["currency", "tenor", "quarter_end", "d_cds", "d_bond_minus_swap"]],
                                        on=["currency", "tenor", "quarter_end"], validate="1:1")
    group = group.loc[group.currency.isin(allowed)].dropna(subset=["d_cds", "d_bond_minus_swap", X[0]])
    coverage = group.groupby(["currency", "tenor"]).agg(changes=("quarter_end","size"), first=("quarter_end","min"), last=("quarter_end","max"))
    coverage.to_csv(OUT / "supply_cds_joint_coverage.csv")
    results, decisions, samples = [], [], []
    for tenor in ("5y", "10y"):
        sample = group.loc[group.tenor.eq(tenor)].copy()
        counts = sample.groupby("currency").size()
        # Predeclared measurement gate, not a coefficient/significance selection.
        sample = sample.loc[sample.currency.isin(counts[counts.ge(4)].index)]
        sample = sample.loc[sample.groupby("quarter_end").currency.transform("size").ge(2)]
        feasible = sample.currency.nunique() >= 3 and sample.quarter_end.nunique() >= 8 and len(sample) >= 28
        reason = "Meets prespecified >=3 countries, >=8 quarters, >=28 rows; >=4 changes/country and >=2 countries/quarter"
        if feasible:
            try:
                candidates = [panel_fit(sample, preds, ["d_bond_minus_swap"]).assign(tenor=tenor, spec=label)
                              for label, preds in [("supply_only", [X[0]]), ("cds_only", ["d_cds"]),
                                                   ("supply_plus_cds", [X[0], "d_cds"])]]
            except AssertionError:
                feasible, reason = False, "Insufficient residual rank/degrees of freedom after fixed effects"
            else:
                results.extend(candidates)
                samples.append(sample)
        else:
            reason = "Insufficient actual country-quarter coverage for the prespecified joint-model gate"
        decisions.append(dict(tenor=tenor, executed=feasible, n=len(sample), countries=sample.currency.nunique(),
                              quarters=sample.quarter_end.nunique(), reason=reason,
                              interpretation="Unbalanced matched-price-date sample; exploratory, not causal or predictive"))
    pd.DataFrame(decisions).to_csv(OUT / "supply_cds_joint_decision.csv", index=False)
    result = pd.concat(results, ignore_index=True) if results else pd.DataFrame(columns=["tenor","spec","predictor","beta","ci_low","ci_high"])
    result.to_csv(OUT / "supply_cds_joint_results.csv", index=False)
    if samples:
        pd.concat(samples).to_csv(OUT / "supply_cds_joint_sample.csv", index=False)
    return result


def supply_figures(stock, endpoints, fits):
    currencies = list(stock.currency.unique())
    fig, axes = plt.subplots(2, 3, figsize=(14, 8), layout="constrained")
    for ax, currency in zip(axes.flat, currencies):
        group = stock.loc[stock.currency.eq(currency)]
        for col, label, color, style in [("outstanding_lcu_bn","Gross stock",COLORS[2],"-"),
                                         ("cb_held_lcu_bn","Measured CB holdings",COLORS[1],"--"),
                                         ("net_lcu_bn","Outside measured CB",COLORS[0],"-")]:
            ax.plot(group.quarter_end, 100*group[col]/group.nominal_gdp_4q_lcu_bn, color=color, ls=style, label=label)
        ax.set(title=currency+(" (broader government)" if currency=="EUR" else ""), ylabel="Percent of trailing-4Q nominal GDP")
        ax.grid(alpha=.2); ax.tick_params(axis="x", rotation=25)
    for ax in list(axes.flat)[len(currencies):]:
        ax.set_visible(False)
    axes.flat[0].legend(fontsize=8, frameon=False)
    fig.suptitle("Nominal bond stocks | actual quarter ends, 2021Q4-2026Q2", fontsize=14)
    savefig(fig,"05a_supply_stocks","Sources: AOFM/RBA, BoC G4, DMO/BoE APF, NZDM/RBNZ D30, Riksgalden/Riksbank, ECB; OECD GDP. Scope qualifications in country table.")
    fig, axes = plt.subplots(2, 3, figsize=(14, 8), layout="constrained")
    for ax, currency in zip(axes.flat, currencies):
        group = stock.loc[stock.currency.eq(currency)]
        for col, label, color, style in [("outstanding_lcu_bn","Gross stock",COLORS[2],"-"),
                                         ("cb_held_lcu_bn","Measured CB holdings",COLORS[1],"--"),
                                         ("net_lcu_bn","Outside measured CB",COLORS[0],"-")]:
            ax.plot(group.quarter_end, group[col], color=color, ls=style, label=label)
        ax.set(title=currency+(" (broader government)" if currency=="EUR" else ""), ylabel=f"{currency} billions, nominal / face")
        ax.grid(alpha=.2); ax.tick_params(axis="x", rotation=25)
    for ax in list(axes.flat)[len(currencies):]: ax.set_visible(False)
    axes.flat[0].legend(fontsize=8, frameon=False)
    fig.suptitle("Gross stock, measured CB holdings and outside-CB stock | 2021Q4-2026Q2", fontsize=14)
    savefig(fig,"05a2_nominal_supply_stocks","Sources: AOFM/RBA, national official debt/holdings statistics and ECB. Native currencies are not directly comparable; EUR broader scope, UK APF-only, AUD includes nominal green bond.")
    e = endpoints.loc[endpoints.tenor.eq("5y")]
    fig, ax = plt.subplots(figsize=(10,5),layout="constrained")
    x = np.arange(len(e))
    ax.bar(x-.18,e.delta_gross_fixed_gdp_pp,.36,label="Gross-stock increase",color=COLORS[2])
    ax.bar(x+.18,e.holdings_reduction_fixed_gdp_pp,.36,label="Negative CB-holdings change",color=COLORS[1])
    ax.scatter(x,e.delta_net_fixed_gdp_pp,c="black",marker="D",label="Outside-CB stock increase",zorder=4)
    ax.set(xticks=x,xticklabels=e.currency,ylabel="GDP percentage points, fixed March-2023 annual-GDP denominator",
           title="Stock-change accounting | March 2023 to June 2026")
    ax.axhline(0,color="0.4",lw=.8); ax.legend(fontsize=8,frameon=False); ax.grid(axis="y",alpha=.2)
    savefig(fig,"05b_supply_change_accounting","Sources: matched official stock/holdings and OECD GDP. Balance changes are not verified net issuance or active QT sales; EUR is broader government.")
    fig, axes = plt.subplots(1,2,figsize=(12,5),layout="constrained")
    for ax,tenor in zip(axes,["5y","10y"]):
        e=endpoints.loc[endpoints.tenor.eq(tenor)]
        for r in e.itertuples():
            ax.scatter(r.delta_net_fixed_gdp_pp,r.spread_compression_bps,marker="D" if r.currency=="EUR" else "o",s=45)
            ax.annotate(r.currency,(r.delta_net_fixed_gdp_pp,r.spread_compression_bps),xytext=(4,5),textcoords="offset points",fontsize=9)
        ax.set(title=tenor.upper(),xlabel="Outside-CB stock increase / initial GDP (pp)",ylabel="Swap-minus-government compression (bps)")
        ax.axhline(0,color="0.5",lw=.8); ax.axvline(0,color="0.5",lw=.8); ax.grid(alpha=.2)
    fig.suptitle("Matched actual endpoints | March 2023 to June 2026; descriptive country comparison")
    savefig(fig,"05c_supply_vs_compression","Sources: official stocks, OECD GDP and raw Bloomberg. Same endpoint quote dates; no fitted causal line; EUR broader scope.")
    fig,axes=plt.subplots(1,2,figsize=(12,7 if fits.cohort.nunique()>2 else 5),layout="constrained")
    cohort_labels = {"core4":"Core 4", "core4_plus_Germany_broader":"Core 4 + DE (broad)",
                     "core4_plus_Australia":"Core 4 + AU", "core4_plus_Australia_Germany":"Core 4 + AU + DE (broad)"}
    for ax,tenor in zip(axes,["5y","10y"]):
        v=fits.query("tenor == @tenor and omitted == 'none' and hac_quarters == 2 and outcome == 'd_bond_minus_swap_bps' and spec in ['net','lag_net']")
        for i,r in enumerate(v.itertuples()):
            ax.errorbar(r.beta,i,xerr=[[r.beta-r.ci_low],[r.ci_high-r.beta]],fmt="o",capsize=3,color=COLORS[0])
        labels=[cohort_labels[r.cohort]+" | "+r.spec for r in v.itertuples()]
        ax.set(yticks=np.arange(len(v)),yticklabels=labels,title=tenor.upper(),xlabel="bps per 10 GDP pp balance change")
        ax.axvline(0,color="0.5",lw=.8); ax.grid(axis="x",alpha=.2); ax.invert_yaxis()
    fig.suptitle("Quarterly supply tests | 2023Q1-2026Q2 | country and quarter effects; exploratory 95% HAC-2 intervals")
    savefig(fig,"05d_supply_coefficient_intervals","Source: locked supply mechanism tests; 14 time periods, not independent country-quarter macro shocks. All predefined models retained in CSV.")
    if "AUD" in currencies:
        a=pd.read_csv(OUT/"australia_monthly_stock_flow_bridge.csv",parse_dates=["month"])
        a=a.loc[a.month.between("2023-04-30","2026-06-30")]
        fig,axes=plt.subplots(1,2,figsize=(13,5),layout="constrained")
        contributions=[a.settled_gross_issuance_bn.sum(),-a.scheduled_maturity_principal_bn.sum(),
                       -a.cb_holdings_change_bn.sum()]
        axes[0].bar(["Settled\nissuance","Scheduled\nmaturities","RBA holdings\nreduction"],contributions,color=COLORS[:3])
        for i,value in enumerate(contributions):
            axes[0].annotate(f"{value:+.3f}",(i,value),xytext=(0,5 if value>=0 else -15),textcoords="offset points",ha="center")
        axes[0].axhline(0,color=".4",lw=.8)
        axes[0].set(title="Outside-RBA balance bridge",ylabel="AUD billions, nominal")
        axes[0].margins(y=.2)
        axes[1].plot(a.month,-a.cb_holdings_change_bn,label="Observed holdings reduction",color=COLORS[0])
        axes[1].plot(a.month,a.maturity_aligned_cb_reduction_bn,label="Prior holdings maturing that month",color=COLORS[1],ls="--")
        axes[1].set(title="RBA reductions align with maturities",ylabel="AUD billions per month, nominal")
        axes[1].legend(fontsize=8,frameon=False); axes[1].tick_params(axis="x",rotation=25)
        for ax in axes: ax.grid(axis="y",alpha=.2)
        fig.suptitle("Australia | March 2023 to June 2026 | no new model specifications")
        savefig(fig,"05e_australia_flow_bridge","Sources: AOFM settlement transactions/face values and RBA bond-level holdings. Additional stock-flow residual -AUD 95,000 retained; no nonmaturity net holdings changes, not proof of no offsetting gross trades.")


def advisor_figures(raw):
    public = pd.read_csv(CLEAN/"public_cip_cleaned.csv",parse_dates=["date"])
    selected=raw.loc[raw.is_selected_regime_by_public_break & raw.currency.isin(COHORT)]
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout="constrained")
    for ax,tenor in zip(axes,["5y","10y"]):
        paired=selected.loc[selected.tenor.eq(tenor),["date","currency","tenor","x_govt_raw_bps"]].merge(
            public.loc[public.currency.isin(COHORT) & public.tenor.eq(tenor),["date","currency","tenor","cip_govt"]],
            on=["date","currency","tenor"],validate="1:1").dropna()
        common=paired.groupby("date").agg(n=("currency","nunique"),public=("cip_govt","mean"),raw=("x_govt_raw_bps","mean"))
        common=common.loc[common.n.eq(8),["public","raw"]].resample("ME").mean().dropna()
        ax.plot(common.index,common.public,color=COLORS[1],ls="--",label="Public V4, paired fixed eight")
        ax.plot(common.index,common.raw,color=COLORS[0],lw=1,label="Raw reconstruction, paired fixed eight")
        extension=selected.loc[selected.tenor.eq(tenor) & selected.date.gt(common.index.max()) & selected.date.le("2026-09-30")]
        daily=extension.groupby("date").agg(n=("currency","nunique"),value=("x_govt_raw_bps","mean"))
        ext=daily.loc[daily.n.eq(8),"value"].resample("ME").mean()
        ax.plot(ext.index,ext,color=COLORS[2],lw=2,label="Post-public-sample raw extension")
        ax.axvline(common.index.max(),color=".5",lw=.8,ls=":")
        ax.set_xlim(common.index.min(),pd.Timestamp("2026-09-30"))
        ax.set(title=tenor.upper(),ylabel="Relative Treasury convenience (bps)"); ax.grid(alpha=.2)
    axes[0].legend(fontsize=8,frameon=False)
    fig.suptitle("Public benchmark, raw reconstruction and observed extension | fixed eight-country mean")
    savefig(fig,"01_public_raw_extension","Sources: Schreger public CIP V4 and raw Bloomberg. Dashed boundary is public overlap end, not an assumed paper publication date. Extension through Sep 2026.")
    changes=pd.read_csv(TABLE/"treasury_final_country_changes.csv")
    changes=changes.query("baseline == '2023 annual average' and endpoint == '2026 Jan-Sep average'")
    values=changes.groupby("tenor").mean(numeric_only=True)
    values.to_csv(OUT/"rebound_decomposition.csv")
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout="constrained")
    for ax,tenor in zip(axes,["5y","10y"]):
        r=values.loc[tenor]; y=[r.x_rf_raw_bps,r.us_swap_spread_bps,-r.foreign_swap_spread_bps,r.x_govt_raw_bps]
        ax.bar(["Dollar proxy","US spread","Minus foreign spread","Total"],y,color=[*COLORS[:3],"#444444"])
        for i,v in enumerate(y): ax.annotate(f"{v:+.2f}",(i,v),xytext=(0,5 if v>=0 else -15),textcoords="offset points",ha="center",fontsize=9)
        ax.set(title=tenor.upper(),ylabel="Change / Eq.6 contribution (bps)"); ax.axhline(0,c=".4",lw=.8); ax.grid(axis="y",alpha=.2)
        ax.margins(y=.2)
        ax.tick_params(axis="x",rotation=12)
        np.testing.assert_allclose(sum(y[:3]),y[3],atol=1e-8)
    fig.suptitle("Rebound accounting | 2023 mean to Jan-Sep 2026 mean | fixed eight markets")
    savefig(fig,"02_rebound_decomposition","Source: raw Bloomberg; mean of complete country-month means. Accounting identity, not a causal mechanism. Dollar component is first-pass swap benchmark proxy.")
    fig,axes=plt.subplots(1,2,figsize=(13,5),layout="constrained")
    for ax,tenor in zip(axes,["5y","10y"]):
        c=changes.loc[changes.tenor.eq(tenor)].set_index("currency").reindex(COHORT)
        x=np.arange(8)
        ax.bar(x-.18,c.foreign_swap_bps,.36,label="Swap-rate change",color=COLORS[2])
        ax.bar(x+.18,-c.foreign_govt_yield_bps,.36,label="Minus government-yield change",color=COLORS[1])
        ax.scatter(x,c.foreign_swap_spread_bps,c="black",s=18,label="Swap-spread change",zorder=3)
        ax.set(xticks=x,xticklabels=COHORT,title=tenor.upper(),ylabel="Foreign swap-spread change / contribution (bps)")
        ax.axhline(0,c=".4",lw=.8); ax.grid(axis="y",alpha=.2)
    axes[0].legend(fontsize=8,frameon=False)
    fig.suptitle("Foreign spread = swap rate - government yield | 2023 mean to Jan-Sep 2026 mean")
    savefig(fig,"03_foreign_rate_yield_contributions","Source: raw Bloomberg, fixed eight markets. A +30.89 bp government-yield change contributes -30.89 bp to the foreign swap spread, not a yield decline.")
    country=pd.read_csv(OUT/"cds/sovereign_cds_country_rebound.csv")
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout="constrained")
    for ax,tenor in zip(axes,["5y","10y"]):
        c=country.loc[country.tenor.eq(tenor) & country.near_full_window].sort_values("currency")
        x=np.arange(len(c))
        ax.bar(x-.18,c.matched_change_bond_minus_swap,.36,label="Observed compression",color=COLORS[0])
        ax.bar(x+.18,c.fitted_change_bond_minus_swap,.36,label="CDS-associated fitted change",color=COLORS[1])
        ax.errorbar(x+.18,c.fitted_change_bond_minus_swap,
                    yerr=[c.fitted_change_bond_minus_swap-c.ci_low_change_bond_minus_swap,
                          c.ci_high_change_bond_minus_swap-c.fitted_change_bond_minus_swap],
                    fmt="none",ecolor=".25",capsize=3)
        ax.set(xticks=x,xticklabels=c.currency,title=tenor.upper(),ylabel="Bond-minus-swap change (bps)")
        ax.axhline(0,c=".4",lw=.8); ax.grid(axis="y",alpha=.2)
    axes[0].legend(fontsize=8,frameon=False)
    fig.suptitle("CDS and observed foreign spread compression | matched dates, 2023 to Jan-Sep 2026 means")
    savefig(fig,"04_cds_implied_observed","Source: repaired raw CDS and matched rates; >=11 baseline and all 9 endpoint months. Whiskers: exploratory coefficient-only 95% intervals. Fitted beta*DeltaCDS is not causal attribution.")


def trading_and_forecasts():
    points=pd.read_csv(CLEAN/"trading_review_forecast_points.csv",parse_dates=["origin"])
    summary,paths=trading_run(points)
    summary.to_csv(OUT/"final_trading_performance.csv",index=False)
    paths.to_csv(OUT/"final_trading_weekly_paths.csv",index=False)
    # Decompose the old headline into sample and execution effects without changing positions.
    comparisons=[]
    for signal in ("ma1","ar1"):
        p=points.loc[points.tenor.eq("5y") & points.series.isin(COHORT)].copy()
        old=p.assign(pnl=np.sign(p[signal])*p.actual/8).groupby("origin").pnl.sum()
        common=summary.query("signal == @signal and roundtrip_cost_bps == 0").set_index("method")
        before=common.loc["archived_weekly_mean","cumulative_net_bps"]
        after=common.loc["next_session","cumulative_net_bps"]
        comparisons.append(dict(signal=signal,original_origins=len(old),common_origins=int(common.n_weeks.iloc[0]),
                                original_headline_bps=old.sum(),same_sample_weekly_mean_bps=before,
                                same_sample_next_session_bps=after,sample_removal_bps=old.sum()-before,
                                execution_timing_reduction_bps=before-after))
    pd.DataFrame(comparisons).to_csv(OUT/"trading_execution_bridge.csv",index=False)
    records=[]
    for (tenor,series),p in points.groupby(["tenor","series"]):
        assert p.origin.is_unique
        for model in ("rw","ma1","ar1"):
            error=p.actual-p[model]
            records.append(dict(tenor=tenor,series=series,model=model,n=len(p),
                                first_origin=p.origin.min(),last_origin=p.origin.max(),rmse_bps=np.sqrt(np.mean(error**2)),
                                mae_bps=error.abs().mean(),bias_bps=(p[model]-p.actual).mean()))
    forecasts=pd.DataFrame(records)
    forecasts.to_csv(OUT/"final_forecasting_performance.csv",index=False)
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout="constrained")
    for ax,tenor in zip(axes,["5y","10y"]):
        p=forecasts.loc[forecasts.tenor.eq(tenor) & forecasts.series.eq("Basket")].set_index("model").reindex(["rw","ma1","ar1"])
        ax.bar(["Random walk","MA(1)","AR(1)"],p.rmse_bps,color=["#666666",COLORS[0],COLORS[1]])
        for i,r in enumerate(p.itertuples()): ax.annotate(f"{r.rmse_bps:.3f}",(i,r.rmse_bps),xytext=(0,4),textcoords="offset points",ha="center")
        ax.set(title=f"{tenor.upper()} basket | {int(p.n.iloc[0])} forecasts",ylabel="One-week-ahead RMSE (bps)")
        ax.grid(axis="y",alpha=.2)
    fig.suptitle("Expanding-window out-of-sample forecasts | 2025 to September 2026")
    savefig(fig,"06_out_of_sample_forecasts","Source: existing locked no-drift MA(1)/AR(1) forecasts, random-walk benchmark. Every prediction uses observations available through its origin; no supply-ARMAX.")
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout="constrained")
    for ax,signal in zip(axes,["ma1","ar1"]):
        for cost,color in [(0,COLORS[0]),(.25,COLORS[1])]:
            p=paths.query("method == 'next_session' and signal == @signal and roundtrip_cost_bps == @cost").sort_values("exit_date")
            ax.plot(p.exit_date,p.net_bps.cumsum(),label="Zero cost" if cost==0 else "Illustrative 0.25 bp round trip",color=color)
        ax.axhline(0,c=".4",lw=.8); ax.set(title=signal.upper(),ylabel="Cumulative normalized spread P&L (bps)",xlabel="Observed exit date")
        ax.grid(alpha=.2); ax.tick_params(axis="x",rotation=25)
    axes[0].legend(fontsize=8,frameon=False)
    fig.suptitle("Corrected post-signal marks | identical 72 origins and equal absolute-DV01 positions")
    savefig(fig,"07_corrected_trading_pnl","Source: raw Bloomberg quotes and fixed forecast signals. Cost is an illustrative assumption, not observed execution data. DV01 spread-P&L proxy, not an investment return.")
    return summary,forecasts


def main():
    (OUT/"figures").mkdir(parents=True,exist_ok=True)
    from src.prepare_australia_supply import RAW as AOFM_RAW, main as prepare_australia
    if (AOFM_RAW/"nominal_bonds_settlement.xlsx").exists():
        prepare_australia()
    cds.run(output=OUT/"cds")
    old=pd.read_csv(ROOT/"results/tables/sovereign_cds_regressions.csv")
    new=pd.read_csv(OUT/"cds/sovereign_cds_regressions.csv")
    keys=["outcome","factor","hac_weeks","sample","tenor","spec"]
    comparison=new.merge(old,on=keys,suffixes=("_fixed","_archive"),validate="1:1")
    comparison["beta_change"]=comparison.beta_fixed-comparison.beta_archive
    comparison.to_csv(OUT/"cds_repair_vs_archive.csv",index=False)
    stock,currencies=load_stock()
    raw=pd.read_csv(PANEL,parse_dates=["date"],low_memory=False)
    endpoints=endpoint_accounting(stock,raw)
    panel=build_panel(stock,raw,german_general_government(),currencies=currencies)
    panel.to_csv(OUT/"supply_final_quarterly_panel.csv",index=False)
    quarter_means=panel.pivot(index=["currency","tenor"],columns="quarter_end",values="foreign_swap_spread_bps")
    endpoints=endpoints.merge((quarter_means[START]-quarter_means[END]).rename("quarter_mean_spread_compression_bps"),
                              on=["currency","tenor"],validate="1:1")
    endpoints.to_csv(OUT/"country_supply_endpoint_comparison.csv",index=False)
    uk_cb_flow_bridge(endpoints)
    fits=supply_tests(panel,"AUD" in currencies)
    joint=joint_supply_cds(panel,[c for c in currencies if c!="EUR"])
    supply_figures(stock,endpoints,fits)
    advisor_figures(raw)
    trading,forecasts=trading_and_forecasts()
    receipt=dict(run_date="2026-12-04",supply_window="2023Q1-2026Q2",currencies=currencies,
                 australia_included="AUD" in currencies,cds_archived_max_beta_change=float(comparison.beta_change.abs().max()),
                 supply_specs=["net","gross","lag_net","gross_and_cb"],
                 identification="Within-country relative cross-country changes after quarter FE; not common global QT or causality",
                 paper_replication="Original Eq8/9 and Tables6/7/A4 use different outcome, sample and FE/normalization; this is our mechanism test",
                 us_ex_fed_needed=False,us_reason="Not needed for single-tenor country/quarter-FE design; common US regressor is absorbed",
                 stop_rule="Stop supply specification expansion after the locked models, irrespective of significance; no Supply-ARMAX",
                 trading_cost="0.25 bp per unit deployed DV01 budget; illustrative, not empirically calibrated")
    (OUT/"execution_receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(fits.query("omitted == 'none' and hac_quarters == 2 and outcome == 'd_bond_minus_swap_bps'")[["cohort","tenor","spec","predictor","beta","ci_low","ci_high","n"]].round(3).to_string(index=False))
    print(pd.read_csv(OUT/"supply_cds_joint_decision.csv").to_string(index=False))
    return endpoints,fits,joint,trading,forecasts


if __name__ == "__main__":
    main()
