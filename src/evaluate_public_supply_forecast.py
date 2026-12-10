"""Test one-week convenience forecasts using public, settled sovereign supply flows."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.analyze_australia_duration_supply import BANDS, unit_dv01
from src.analyze_treasury_forecasting import TARGET, fit_parameter
from src.analyze_treasury_model_selection import COHORT, INPUT, ROOT
from src.prepare_australia_supply import transaction_table
from src.review_trading_evaluation import COSTS, daily_marks

MARKETS = ("AUD", "GBP")
WEEK = pd.Timedelta(days=7)
SOURCES = ROOT / "data/derived"
BASELINE = SOURCES / "trading_review_forecast_points.csv.gz"
PRICES = SOURCES / "raw_g10_benchmark_eq6_5y10y_refreshed_panel.csv.gz"
BOE = ROOT / "data/official/stress_supply_2026-11-03/boe_apf_sales.xlsx"
METRICS = ("dv01", "face")


def transactions():
    au = transaction_table("nominal_bond_issuance.xlsx")
    # Competitive nominal tenders, including green issues. Syndications are a separate channel.
    au = au.loc[au["Tender Number"].str.fullmatch(r"(?:Green Bond/)?TB\d+", case=False, na=False)]
    au = au.rename(columns={"Date Held": "operation", "Date Settled": "settlement",
                            "Maturity": "maturity", "Coupon": "coupon",
                            "Amount Allotted": "face", "ISIN": "isin"})
    au = au.assign(currency="AUD", face=au.face.astype(float) / 1e9)
    gb = pd.read_excel(BOE, header=1).dropna(subset="ISIN")
    fields = gb["Bond\n"].str.extract(r"UKT_([\d.]+)_(\d{6})$")
    gb = gb.rename(columns={"Operation date": "operation", "Settlement date": "settlement",
                            "ISIN": "isin", "Total allocation (nominal £mn)": "face"})
    maturity_code = fields[1]
    maturity = pd.to_datetime("20" + maturity_code.str[4:] + maturity_code.str[:4], format="%Y%d%m")
    gb = gb.assign(currency="GBP", maturity=maturity,
                   coupon=fields[0].astype(float), face=gb.face.astype(float) / 1000)
    cols = ["currency", "isin", "operation", "settlement", "maturity", "coupon", "face"]
    rows = pd.concat([au[cols], gb[cols]], ignore_index=True)
    for col in ("operation", "settlement", "maturity"):
        rows[col] = pd.to_datetime(rows[col], errors="coerce")
    rows = rows.loc[rows.operation.ge("2022-12-01") & rows.face.gt(0)].copy()
    assert rows[cols].notna().all().all()
    assert rows.maturity.gt(rows.settlement).all() and rows.operation.le(rows.settlement).all()
    assert not rows.duplicated(["currency", "isin", "operation"]).any()
    rows["dv01"] = [row.face * unit_dv01(row.settlement, row.maturity, row.coupon, .04)
                    for row in rows.itertuples(index=False)]
    return rows


def features(rows, weeks):
    pieces = []
    for currency in MARKETS:
        for tenor, (low, high) in BANDS["primary"].items():
            selected = rows.loc[rows.currency.eq(currency)]
            years = (selected.maturity - selected.settlement).dt.days / 365.25
            selected = selected.loc[years.ge(low) & years.lt(high)]
            # Friday signal deliberately excludes Friday settlements. Assign each completed
            # settlement to the first Friday strictly after it.
            origin = selected.settlement + pd.offsets.Week(weekday=4)
            assert origin.gt(selected.settlement).all() and origin.le(selected.settlement + WEEK).all()
            selected = selected.assign(origin=origin)
            grouped = selected.groupby("origin")
            sums = grouped.agg(dv01=("dv01", "sum"), face=("face", "sum"),
                               transactions=("isin", "size"), latest_settlement=("settlement", "max"))
            sums = sums.reindex(weeks)
            sums[list(METRICS) + ["transactions"]] = sums[list(METRICS) + ["transactions"]].fillna(0)
            pieces.append(sums.reset_index(names="origin").assign(currency=currency, tenor=tenor))
    return pd.concat(pieces, ignore_index=True)


def archived_ma1_training(changes, cutoff):
    """Build the pre-test one-step MA forecasts with 26 observed changes to initialize."""
    params = None
    training = []
    for origin in changes.index[changes.notna() & changes.shift(-1).notna() & (changes.index < cutoff)]:
        history = changes.loc[:origin].asfreq("W-FRI")
        if history.count() < 26:
            continue
        fit = fit_parameter(history, (0, 0, 1), params)
        params = fit.params
        training.append((origin, fit.forecast(1).iloc[0]))
    return pd.Series(dict(training), name="ma1", dtype=float)


def fitted_predictions(weekly, flow, baselines):
    records = []
    for (currency, tenor), group in flow.groupby(["currency", "tenor"]):
        changes = weekly.query("currency == @currency and tenor == @tenor").set_index("week")[TARGET]
        frame = group.set_index("origin").assign(current=changes, actual=changes.shift(-1)).dropna(subset=["current", "actual"])
        locked = baselines.query("series == @currency and tenor == @tenor").set_index("origin")
        pretest_ma1 = archived_ma1_training(changes, locked.index.min())
        residuals = frame.join(pd.concat([pretest_ma1, locked.ma1])).dropna(subset=["ma1"])
        residuals["error"] = residuals.actual - residuals.ma1
        for origin, row in frame.loc[frame.index.intersection(locked.index)].iterrows():
            train = frame.loc[:origin - WEEK]
            assert len(train) >= 70 and (train.index + WEEK <= origin).all()
            out = {"origin": origin, "tenor": tenor, "currency": currency, "actual": row.actual,
                   "train_n": len(train), "last_train_target": train.index.max() + WEEK,
                   "flows": row.transactions, "latest_settlement": row.latest_settlement}
            for key in ("rw", "ar1", "ma1"):
                out[key] = locked.at[origin, key]
            assert np.isclose(row.actual, locked.at[origin, "actual"], atol=1e-8)
            for model, cols in [("direct_ar", ["current"]), *[(f"direct_ar_{metric}", ["current", metric]) for metric in METRICS]]:
                x = np.column_stack((np.ones(len(train)), train[cols]))
                beta, _, rank, _ = np.linalg.lstsq(x, train.actual, rcond=None)
                assert rank == x.shape[1]
                out[model] = np.r_[1., row[cols].to_numpy(dtype=float)] @ beta
                if len(cols) == 2:
                    out[model + "_slope"] = beta[-1]
                    out[cols[-1]] = row[cols[-1]]
            matured = residuals.loc[:origin - WEEK]
            assert len(matured) >= 45
            for metric in METRICS:
                predictor = matured[metric].to_numpy()
                # Zero flow means no adjustment to the existing MA(1) signal.
                beta = (predictor @ matured.error.to_numpy()) / (predictor @ predictor)
                assert np.isfinite(beta)
                out[f"ma1_{metric}_slope"] = beta
                out[f"ma1_{metric}"] = out["ma1"] + beta * row[metric]
            records.append(out)
    return pd.DataFrame(records)


def uncertainty(values):
    calendar = values.asfreq("W-FRI").to_numpy()
    rng = np.random.default_rng(20261208)
    starts = rng.integers(0, len(calendar), (10000, int(np.ceil(len(calendar) / 4))))
    indices = (starts[:, :, None] + np.arange(4)).reshape(10000, -1)[:, :len(calendar)] % len(calendar)
    return np.quantile(np.nanmean(calendar[indices], axis=1), [.025, .975])


def forecast_performance(points):
    rows = []
    for (tenor, currency), p in points.groupby(["tenor", "currency"]):
        p = p.sort_values("origin").set_index("origin")
        for model in ("rw", "ma1", "ar1", "direct_ar", "direct_ar_dv01", "direct_ar_face", "ma1_dv01", "ma1_face"):
            residual = p.actual - p[model]
            comparator = "ma1" if model.startswith("ma1_") else "direct_ar"
            base = p.actual - p[comparator]
            delta = residual ** 2 - base ** 2
            lo, hi = uncertainty(delta)
            rows.append(dict(tenor=tenor, currency=currency, model=model, comparator=comparator, n=len(p),
                             first_origin=p.index.min(), last_origin=p.index.max(),
                             active_flows=int(p.flows.gt(0).sum()), rmse=np.sqrt((residual ** 2).mean()),
                             mae=residual.abs().mean(), mse_diff_vs_comparator=delta.mean(),
                             mse_diff_low=lo, mse_diff_high=hi,
                             direction_hit=(np.sign(p[model]) == np.sign(p.actual)).mean() if model != "rw" else np.nan))
    return pd.DataFrame(rows)


def trade(points, baseline, prices):
    marks = daily_marks(prices)
    primary = points.query("tenor == '5y'").set_index(["origin", "currency"])
    locked = baseline.query("tenor == '5y' and series in @COHORT")
    records = []
    for origin, group in locked.groupby("origin"):
        # Match the published comparison sample: both execution windows require two marks.
        if origin + 2 * WEEK > marks.index.max():
            continue
        near = marks.loc[(marks.index > origin) & (marks.index <= origin + WEEK)]
        far = marks.loc[(marks.index > origin + WEEK) & (marks.index <= origin + 2 * WEEK)]
        if min(len(near), len(far)) < 2 or not all((origin, c) in primary.index for c in MARKETS):
            continue
        change = near.iloc[-1] - near.iloc[0]
        existing = group.set_index("series").ma1.reindex(COHORT)
        assert existing.notna().all()
        direct = primary.loc[origin]
        for scope in (*MARKETS, "eight_currency_overlay"):
            baseline_signal = existing if scope == "eight_currency_overlay" else existing.loc[[scope]]
            markets = list(MARKETS) if scope == "eight_currency_overlay" else [scope]
            for model in ("ma1", "direct_ar", "direct_ar_dv01", "direct_ar_face", "ma1_dv01", "ma1_face"):
                signal = baseline_signal.copy()
                if model != "ma1":
                    signal.loc[markets] = direct.loc[markets, model]
                position = np.sign(signal) / len(signal)
                gross = float((position * change.reindex(position.index)).sum())
                exposure = position.abs().sum()
                for cost in COSTS:
                    records.append(dict(origin=origin, scope=scope, model=model, cost=cost,
                                        entry=near.index[0], exit=near.index[-1], gross=gross,
                                        exposure=exposure, pnl=gross - cost * exposure))
    paths = pd.DataFrame(records)
    summary = []
    for (scope, model, cost), rows in paths.groupby(["scope", "model", "cost"]):
        pnl = rows.set_index("origin").pnl.sort_index()
        comparator = "ma1" if model.startswith("ma1_") else "direct_ar"
        base = paths.query("scope == @scope and cost == @cost and model == @comparator").set_index("origin").pnl
        delta = pnl - base
        lo, hi = uncertainty(delta)
        cum = np.r_[0., pnl.cumsum()]
        summary.append(dict(scope=scope, model=model, comparator=comparator, cost=cost, n=len(pnl), gross=rows.gross.sum(),
                            total_pnl=pnl.sum(), weekly_mean=pnl.mean(), weekly_vol=pnl.std(),
                            sharpe=np.sqrt(52) * pnl.mean() / pnl.std(),
                            max_drawdown=(np.maximum.accumulate(cum) - cum).max(),
                            incremental_total_vs_comparator=delta.sum(),
                            incremental_total_low=lo * len(pnl), incremental_total_high=hi * len(pnl)))
    return paths, pd.DataFrame(summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    weekly = pd.read_csv(INPUT, parse_dates=["week"])
    baseline = pd.read_csv(BASELINE, parse_dates=["origin"])
    prices = pd.read_csv(PRICES, parse_dates=["date"], low_memory=False)
    flows = transactions()
    features_by_week = features(flows, pd.DatetimeIndex(sorted(weekly.week.unique())))
    points = fitted_predictions(weekly, features_by_week, baseline)
    paths, performance = trade(points, baseline, prices)
    for name, data in [("weekly_supply", features_by_week), ("forecast_points", points),
                       ("forecast_summary", forecast_performance(points)),
                       ("trading_paths", paths), ("trading_summary", performance)]:
        data.to_csv(args.output / f"{name}.csv", index=False, float_format="%.8f")


if __name__ == "__main__":
    main()
