# Public sovereign supply and one-week Treasury convenience forecasts

This is the publication-timed supply test summarized in Section 5.6 of the [final report](../final_report_submission_2026-12-11/Treasury_Convenience_Word_Aligned_Report.pdf). It tests whether settled auction flows add a useful one-week signal to the archived bilateral convenience forecasts. The [monthly supply study](../supply_timing_2026-12-08/README.md) uses a separate retrospective stock design.

## Inputs and signal timing

- **Australia** uses positive allotments from AOFM competitive nominal Treasury bond tenders, including eligible green tenders. [AOFM issuance workbook](../../data/official/aofm_2026-12-04/nominal_bond_issuance.xlsx)
- **United Kingdom** uses positive nominal allocations from Bank of England APF active gilt sales. [BoE sales workbook](../../data/official/stress_supply_2026-11-03/boe_apf_sales.xlsx)
- The [weekly targets](../../data/derived/country_stress_weekly_panel.csv.gz), [archived forecasts](../../data/derived/trading_review_forecast_points.csv.gz) and [daily marks](../../data/derived/raw_g10_benchmark_eq6_5y10y_refreshed_panel.csv.gz) use the existing project snapshots.
- At Friday origin *t*, the flow sums settlements in [*t* − 7 calendar days, *t*). Remaining maturity at settlement determines the bucket, [4, 6) years for 5Y and [9, 11) years for 10Y. DV01 uses a fixed 4% valuation yield and is in local-currency millions per bp. The face-value comparison uses local-currency billions.
- The MA(1) overlay adds the current flow multiplied by a coefficient fitted without an intercept to earlier realized one-step forecast errors. A week with no measured flow receives no adjustment. Direct AR regressions with and without flow provide a separate comparison. The 5Y trading comparison uses the original 72 eligible origins, next-session entry after the forecast, and last common mark in the following seven days. The overlay adjusts only AUD and GBP in the eight-market portfolio.

The settlement cutoff is a conservative availability rule. The predictors cover two specific public operations. Complete historical vintages of the outside-central-bank DV01 stock and contemporaneous expectations would be needed to test full net supply or auction surprises.

## Forecasts and trading

| Market | Forecasts | Nonzero-flow weeks | MA(1) RMSE (bp) | MA(1) + DV01 RMSE (bp) |
|---|---:|---:|---:|---:|
| AUD 5Y | 73 | 26 | 2.912 | 2.930 |
| AUD 10Y | 71 | 40 | 3.117 | 3.168 |
| GBP 5Y | 73 | 10 | 1.260 | 1.262 |
| GBP 10Y | 71 | 3 | 1.735 | 1.754 |

The face-value and direct AR comparisons also show higher out-of-sample RMSE when adding flow in each of the four market-tenor pairs.

| Eight-market 5Y strategy | Cumulative gross proxy (bp) | Cumulative net proxy (bp) | Net change vs MA(1) (bp) |
|---|---:|---:|---:|
| Archived MA(1) | +2.59 | −15.41 | — |
| MA(1) + DV01 flow | +5.97 | −12.03 | +3.38 |
| MA(1) + face flow | +5.15 | −12.85 | +2.57 |

Net P&L applies an assumed 0.25 bp round-trip cost. The DV01 overlay changes five of the eligible bilateral positions, three in AUD and two in GBP. The report's paired 95% incremental cumulative P&L interval is **[-0.88, +9.94] bp**. The experiment provides insufficient evidence to adopt the overlay. These P&L series are normalized spread proxies from indicative marks, with executable prices, financing, carry and roll outside the model.

**Version reconciliation.** `trading_summary.csv` retains the original [-0.87, +9.63] bp interval (10,000 draws, seed 20261208). The submission's [supporting bundle](../final_report_submission_2026-12-11/Treasury_Convenience_Supporting_Materials.zip) uses the same four-calendar-week circular blocks as the baseline table with 2,000 draws and seed 20261204. Its replay reproduces both intervals from the same 72 paired weekly P&L values. The change is due to the Monte Carlo draws; +3.3815 bp and all forecasts and positions are unchanged.

## Files and reproduction

| File | Contents |
|---|---|
| [weekly_supply.csv](weekly_supply.csv) | Friday features, flow counts and latest settlement by market and tenor |
| [forecast_points.csv](forecast_points.csv) | Origin-level forecasts, realized changes, coefficients and timing fields |
| [forecast_summary.csv](forecast_summary.csv) | Forecast counts, RMSE, MAE, direction hits and loss comparisons |
| [trading_paths.csv](trading_paths.csv) | Matched weekly paths by scope, model and cost scenario |
| [trading_summary.csv](trading_summary.csv) | Cumulative and weekly proxy P&L, risk statistics and incremental intervals |

Install the [repository requirements](../../requirements.txt) and run the [analysis script](../../src/evaluate_public_supply_forecast.py) from the repository root.

```bash
tmp=$(mktemp -d)
MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 python -m src.evaluate_public_supply_forecast "$tmp"
```

For the `ma1_dv01` and `ma1_face` rows, the incremental comparator is `ma1`. The `comparator` column identifies the comparison used for other rows. The forecast comparisons share origins within each market-tenor pair, and the trading comparisons share the same 72 origins across strategies.
