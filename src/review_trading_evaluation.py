"""Same-origin, post-signal quote checks for the existing spread-change signals."""

import json

import numpy as np
import pandas as pd

from src.analyze_treasury_forecasting import blp_forecasts, series_panels, TARGET
from src.analyze_treasury_model_selection import COHORT, INPUT
from src.analyze_treasury_interim import CLEAN, TABLE, FIGURE, plt
from src.refresh_treasury_5y10y import PANEL

METHODS = ("archived_weekly_mean", "next_session", "one_week_delay")
COSTS = (0., .25)  # Assumed total round-trip spread cost, not a verified executable quote.


def daily_marks(raw):
    selected = raw.loc[raw.is_selected_regime_by_public_break & raw.tenor.eq("5y")
                       & raw.currency.isin(COHORT) & raw.date.le("2026-09-30")]
    assert not selected.duplicated(["date", "currency"]).any()
    marks = selected.pivot(index="date", columns="currency", values="x_govt_raw_bps").reindex(columns=COHORT).dropna()
    assert marks.index.is_unique and marks.index.is_monotonic_increasing
    return marks


def timed_changes(points, marks):
    points = points.loc[points.tenor.eq("5y") & points.series.isin(COHORT)].copy()
    assert not points.duplicated(["origin", "series"]).any()
    assert points.groupby("origin").series.nunique().eq(len(COHORT)).all()
    rows, missing = [], []
    for origin, group in points.groupby("origin"):
        windows = {}
        for method, lag in (("next_session", 0), ("one_week_delay", 7)):
            cutoff = origin + pd.Timedelta(days=lag)
            if cutoff + pd.Timedelta(days=7) > marks.index.max():
                missing.append(dict(origin=origin, method=method, joint_quote_dates=0,
                                    reason="Price archive ends before the comparison week is complete"))
                break
            available = marks.loc[(marks.index > cutoff) & (marks.index <= cutoff + pd.Timedelta(days=7))]
            if len(available) < 2:
                missing.append(dict(origin=origin, method=method, joint_quote_dates=len(available),
                                    reason="Fewer than two post-signal joint dates; never forward filled"))
                break
            entry, exit_ = available.index[[0, -1]]
            assert origin < entry < exit_
            windows[method] = (entry, exit_, available.iloc[-1] - available.iloc[0])
        if len(windows) != 2:
            continue
        group = group.set_index("series").reindex(COHORT)
        for method in METHODS:
            if method == METHODS[0]:
                # Reference arithmetic only: its starting weekly mean predates signal completion.
                entry, exit_, changes = pd.NaT, origin + pd.Timedelta(days=7), group.actual
            else:
                entry, exit_, changes = windows[method]
            for currency in COHORT:
                rows.append(dict(origin=origin, currency=currency, method=method,
                                 entry_date=entry, exit_date=exit_, change_bps=changes[currency],
                                 ma1=group.loc[currency, "ma1"], ar1=group.loc[currency, "ar1"]))
    data = pd.DataFrame(rows)
    assert not data.duplicated(["origin", "currency", "method"]).any()
    assert data.groupby(["method", "origin"]).currency.nunique().eq(len(COHORT)).all()
    assert data.groupby("method").origin.nunique().nunique() == 1
    return data, pd.DataFrame(missing)


def pnl_paths(matched):
    parts = []
    for signal in ("ma1", "ar1"):
        weighted = matched.assign(weight=np.sign(matched[signal]) / len(COHORT))
        weighted["gross"] = weighted.weight * weighted.change_bps
        weighted["exposure"] = weighted.weight.abs()
        weekly = weighted.groupby(["method", "origin"]).agg(
            gross_bps=("gross", "sum"), exposure=("exposure", "sum"),
            entry_date=("entry_date", "first"), exit_date=("exit_date", "first"))
        assert weekly.exposure.le(1 + 1e-12).all()
        for cost in COSTS:
            part = weekly.assign(signal=signal, roundtrip_cost_bps=cost)
            part["net_bps"] = part.gross_bps - cost * part.exposure
            parts.append(part.reset_index())
    paths = pd.concat(parts, ignore_index=True)
    assert paths.groupby(["method", "signal", "roundtrip_cost_bps"]).size().nunique() == 1
    return paths


def performance(paths):
    rows = []
    for (method, signal, cost), group in paths.groupby(["method", "signal", "roundtrip_cost_bps"]):
        group = group.sort_values("origin")
        pnl = group.set_index("origin").net_bps
        calendar = pnl.reindex(pd.date_range(pnl.index.min(), pnl.index.max(), freq="W-FRI")).to_numpy()
        rng = np.random.default_rng(20261204)
        starts = rng.integers(0, len(calendar), (2000, int(np.ceil(len(calendar) / 4))))
        indices = (starts[:, :, None] + np.arange(4)).reshape(2000, -1)[:, :len(calendar)] % len(calendar)
        # Missing eligible origins stay missing, not zero-return observations.
        means = np.nanmean(calendar[indices], axis=1)
        deviations = np.nanstd(calendar[indices], axis=1, ddof=1)
        low, high = np.quantile(means, [.025, .975])
        sd_low, sd_high = np.quantile(deviations, [.025, .975])
        sharpe_draws = np.divide(np.sqrt(52) * means, deviations,
                                out=np.full_like(means, np.nan), where=deviations > 1e-12)
        finite_sharpes = sharpe_draws[np.isfinite(sharpe_draws)]
        sharpe_low, sharpe_high = (np.quantile(finite_sharpes, [.025, .975]) if len(finite_sharpes)
                                  else (np.nan, np.nan))
        equity = np.r_[0., pnl.cumsum()]
        sd = pnl.std(ddof=1)
        rows.append(dict(
            method=method, signal=signal, roundtrip_cost_bps=cost, n_weeks=len(group),
            n_calendar_weeks=len(calendar), eligible_week_share=len(group) / len(calendar),
            first_origin=group.origin.min(), last_origin=group.origin.max(),
            cumulative_net_bps=pnl.sum(), mean_weekly_bps=pnl.mean(), sd_weekly_bps=sd,
            mean_weekly_ci_low=low, mean_weekly_ci_high=high,
            sd_weekly_ci_low=sd_low, sd_weekly_ci_high=sd_high,
            cumulative_ci_low=len(pnl) * low, cumulative_ci_high=len(pnl) * high,
            proxy_sharpe_ci_low=sharpe_low, proxy_sharpe_ci_high=sharpe_high,
            n_active_weeks=int(group.exposure.gt(0).sum()), mean_absolute_exposure=group.exposure.mean(),
            total_absolute_exposure_weeks=group.exposure.sum(),
            annualized_mean_bps=52 * pnl.mean(), annualized_vol_bps=np.sqrt(52) * sd,
            annualized_mean_ci_low=52 * low, annualized_mean_ci_high=52 * high,
            proxy_sharpe=np.sqrt(52) * pnl.mean() / sd if sd > 0 else np.nan,
            max_drawdown_bps=(np.maximum.accumulate(equity) - equity).max(),
            fraction_positive=pnl.gt(0).mean(), break_even_roundtrip_bps=group.gross_bps.sum() / group.exposure.sum(),
        ))
    return pd.DataFrame(rows)


def plots(paths, summary):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    labels = {"archived_weekly_mean": "Weekly-mean arithmetic (not executable)",
              "next_session": "Next observed session to week-end",
              "one_week_delay": "One-week delayed next-session check"}
    colors = ("#687885", "#007C72", "#AC6926")
    for ax, signal in zip(axes, ("ma1", "ar1")):
        for method, color in zip(METHODS, colors):
            group = paths.query("signal == @signal and method == @method and roundtrip_cost_bps == .25").sort_values("exit_date")
            ax.plot(group.exit_date, group.net_bps.cumsum(), label=labels[method], color=color,
                    linestyle="--" if method == METHODS[0] else "-")
        ax.axhline(0, color="0.5", linewidth=.8)
        ax.set(title=signal.upper(), ylabel="Cumulative spread-change P&L proxy (bps)", xlabel="Marking / exit date")
        ax.grid(alpha=.2)
        ax.tick_params(axis="x", rotation=25)
    axes[0].legend(loc="best", fontsize=7, frameon=False)
    fig.suptitle("Identical forecast origins | equal-weight 5Y signals | assumed 0.25 bp round-trip cost", fontsize=11)
    fig.savefig(FIGURE / "trading_review_timed_pnl.png", dpi=170)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 4), layout="constrained")
    view = summary.query("method == 'next_session'").sort_values(["signal", "roundtrip_cost_bps"])
    x = np.arange(len(view))
    ax.errorbar(x, view.annualized_mean_bps,
                yerr=[view.annualized_mean_bps - view.annualized_mean_ci_low,
                      view.annualized_mean_ci_high - view.annualized_mean_bps],
                fmt="o", capsize=4, color="#007C72")
    ax.axhline(0, color="0.5", linewidth=.8)
    ax.set(xticks=x, xticklabels=[f"{r.signal.upper()} | cost {r.roundtrip_cost_bps:g}" for r in view.itertuples()],
           ylabel="Annualized mean proxy P&L (bps)", title="Next-session marks | exploratory 95% four-week-block intervals")
    ax.grid(axis="y", alpha=.2)
    fig.savefig(FIGURE / "trading_review_mean_uncertainty.png", dpi=170)
    plt.close(fig)


def run(baseline=None):
    if baseline is None:
        weekly = pd.read_csv(INPUT, parse_dates=["week"])
        baseline = pd.concat([blp_forecasts(data[TARGET]).assign(series=series, tenor="5y")
                              for series, data in series_panels(weekly, "5y", [TARGET]).items()], ignore_index=True)
    baseline.to_csv(CLEAN / "trading_review_forecast_points.csv", index=False)
    raw = pd.read_csv(PANEL, parse_dates=["date"], low_memory=False)
    matched, dropped = timed_changes(baseline, daily_marks(raw))
    paths = pnl_paths(matched)
    summary = performance(paths)
    matched.to_csv(CLEAN / "trading_review_timed_marks.csv", index=False)
    paths.to_csv(CLEAN / "trading_review_weekly_paths.csv", index=False)
    dropped.to_csv(TABLE / "trading_review_dropped_origins.csv", index=False)
    summary.to_csv(TABLE / "trading_review_performance.csv", index=False)
    plots(paths, summary)
    receipt = {
        "run_date": "2026-12-04", "signals": "Pre-specified MA(1), AR(1), no drift; training through 2024; expanding means",
        "common_origins": int(matched.origin.nunique()),
        "original_origins": int(baseline.query("tenor == '5y' and series != 'Basket'").origin.nunique()),
        "rule": "Equal absolute spread budget across eight currencies, unchanged for all marking comparisons",
        "cost": "0 and 0.25 bps assumed total round trip per deployed spread budget; not verified market costs",
        "capital": "No capital or NAV convention; no fabricated base-100 compounded return",
        "sharpe": "sqrt(52)*mean(PnL)/sd(PnL), zero proxy cash benchmark; not an investable excess-return Sharpe",
        "annualization": "52-week scaling of eligible-week conditional moments; not calendar-year portfolio returns",
        "caveats": ["End-of-day component quotes are indicative, not synchronized executable bid/ask",
                    "Next-session signal is still trained on weekly-average changes, not a reoptimized close target",
                    "Financing, carry, roll, hedge revaluation and complete-leg execution costs absent",
                    "Timing comparisons use exactly the same forecast origins and no filled price observations",
                    "Intervals are exploratory and conditional on selected models; not adjusted for data snooping"],
    }
    (TABLE / "trading_review_summary.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(summary.round(3).to_string(index=False))
    return summary, paths


if __name__ == "__main__":
    run()
