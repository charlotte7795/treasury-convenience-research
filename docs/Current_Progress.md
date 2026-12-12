# Current Research Progress

**Final submission.** [Report, source and formatting check](../results/final_report_submission_2026-12-11/) · [Presentation PDF](../results/final_presentation_2026-12-12/Treasury_Convenience_Seminar.pdf) · [Slides, script, figures and source](../results/final_presentation_2026-12-12/).

Updated December 4, 2026, with validated AOFM/RBA Australian supply, the locked country-sample expansion, repaired CDS ingestion, UK APF sales/runoff accounting and corrected trading performance.

**December 8 monthly extension.** [Supply timing findings and eight-market coverage](../results/supply_timing_2026-12-08/README.md). Remaining-maturity buckets, monthly lags and fixed calendar periods broaden the descriptive supply evidence. Denmark remains a reconstructed sensitivity. New Zealand, Germany and Switzerland require monthly holdings information at issue level.

**Public supply forecasting and trading.** [Methods, results and reproduction](../results/public_supply_forecasting_2026-12-08/README.md) document the settled-flow test on Australian tenders and U.K. APF sales. See report Section 5.6 for the unified trading intervals.

## Read First

The [executed notebook](../notebooks/Decoupling_Dollar_Treasury_Privilege_Raw_Replication_executed.ipynb)
is the canonical research log. Use Section 15C for the reviewed monthly accounting and
Extension 1 for sovereign CDS and Extension 2 (15J–15O) for time-series forecasting.
Sections 15R–15S contain the final supply and trading conclusions; 15P–15Q preserve the preceding stages. Read [Final Research Findings](../results/final_execution_2026-12-04/Final_Research_Findings.md) for the controlling summary, figures and exact result tables. The [seminar slides](../results/final_presentation_2026-12-12/Treasury_Convenience_Seminar.pptx) include the updated supply results and corrected trading replay.

## Findings And Limits

| Work | Result | Interpretation boundary |
| --- | --- | --- |
| Raw replication | G10 5Y validated; refreshed 5Y/10Y combined-regime checks 20/20, separate regimes 39/40 | DKK 5Y SOFR retains a review flag; not exact full-paper replication |
| Recent rebound | Fixed-eight 2023 mean to Jan-Sep 2026 mean: +20.65 bps at 5Y, +11.12 bps at 10Y | Relative convenience, not absolute Treasury performance |
| Equation 6 accounting | Falling foreign swap spreads provide the positive contribution; dollar proxy and U.S. spread partly offset | The same-leg identity is algebraic; no independent mechanism identification |
| Credit-risk extension, 15E | HY adds about 0.11/0.12 percentage points of recent in-sample R-squared | No meaningful predictive-improvement claim; candidate index definitions remain disclosed |
| Stress weeks, 15F | 13 recent stress weeks; stress-minus-ordinary changes approximately -1.24/-1.26 bps | A convenience-level rebound does not establish a recovered safe-haven response |
| Country attribution, 15G | AUD, Germany/EUR and SEK have the largest negative pair contrasts | Common U.S. contribution counted once; intervals and rankings exploratory |
| Supply screen, 15H | Fixed October 2022 IMF debt vintage gives positive slopes; intervals cross zero without tariff weeks | Gross general-government debt is not net marketable bond stock |
| Former net-supply sensitivity, 15I | Withdrawn December 4: the NZDM RBNZ column measures non-market issuance, not total monetary-policy holdings | Prior four-/six-market net-supply results are invalid as evidence; CIP and rebound accounting are unaffected |
| Dynamic supply, 15P | D30 restores correctly measured NZD: CAD/GBP/SEK/NZD contemporaneous 5Y/10Y net-change slopes +9.14/+5.45 bps per 10 GDP pp, 95% intervals [-14.83,33.11]/[-15.03,25.93] | Three-market favorable lagged slopes +38.03/+20.76 become −1.10/−5.43 with corrected NZD, intervals spanning zero. Adding broader-scope Germany also fails to establish a precise effect; 14 actual quarters, no causal/predictive claim |
| Final supply/CDS, 15R | Core plus validated AUD gives net slopes +10.24/+5.85 bp; plus AUD/Germany +7.91/+4.95; intervals span zero. Joint models have 42 rows/13 quarters each, but different country cohorts | Stop specification expansion; no robust causal/global-QT claim. AUD 10Y fails the fixed CDS coverage gate and is not filled |
| Australia accounting, 15R | March 2023-June 2026: gross stock +AUD 58.300bn, RBA holdings -106.453bn, outside-RBA stock +164.753bn; settled issuance 290.000bn, scheduled maturities 231.699708bn, residual -AUD 95,000 | Face/settlement match validated for 55 months/19 quarters. Nominal green bond included, indexed/bills/semis excluded. Maturity-aligned reductions do not rule out offsetting gross trades |
| Actual UK APF bridge, 15R | March 2023-June 2026: GBP 90.774bn active sales and 179.564bn maturity runoff reconcile to 270.338bn lower holdings | APF-only; other countries' holdings changes are not reclassified as active sales |
| Post-signal trade review, 15Q | Same 72 origins: MA(1)/AR(1) next-session gross proxy P&L +2.59/+2.45 bps, versus weekly-mean arithmetic +20.44/+19.51; assumed 0.25 bp round-trip cost gives −15.41/−15.55 bps | Not an investable total-return backtest; no verified financing, carry, full-leg execution costs or capital convention; zero-cost mean intervals include zero |
| Sovereign CDS, Extension 1 | [Weekly regressions](../results/tables/sovereign_cds_regressions.csv) give +0.255/+0.232 bps of spread per bp of CDS at 5Y/10Y with country and week effects. [Matched rebound comparisons](../results/tables/sovereign_cds_rebound_summary.csv) give −3.85/−4.44 bps implied versus +39.27/+38.32 bps actual on complete windows. | Swap rates have more negative slopes than yields. Market-adjusted spread slopes are small, with intervals crossing zero. |
| U.S.-relative CDS, Extension 1 | [Rebound thresholds](../results/tables/sovereign_cds_relative_rebound_summary.csv) quantify the U.S. CDS changes needed to offset or match observed moves. | With week fixed effects the common U.S. change is absorbed on the same sample. Realized relative results require both missing U.S. tenors. |
| Monthly stationarity, 15J | Both fixed-eight baskets have level ADF p-values above 0.05 and level KPSS p-values ≤0.01. After differencing, ADF p-values are below 0.001 and KPSS p-values are ≥0.10 | The 10Y trend result is lag-sensitive. See the [full tests](../results/tables/treasury_stationarity_tests.csv) and [seminar slide 28](../results/final_presentation_2026-12-12/Treasury_Convenience_Seminar.pdf#page=28). |
| Weekly 5Y model selection, 15K | The no-drift MA(1) and AR(1) have training AICc values of 380.93 and 381.40, respectively. See the [full candidate table](../results/tables/treasury_model_selection.csv). | The ranking summarizes training fit and does not establish an advantage out of sample. |
| One-week forecasts, 15L-15M | [BLP results](../results/tables/treasury_one_week_blp_rmse.csv) by tenor, sample and year. [Augmented regressions](../results/tables/treasury_one_week_augmented_rmse.csv) add each predictor separately. | Random walk leads for both baskets and the added 5Y predictors do not beat the best univariate comparison. |
| Volatility, 15N | [Volatility comparison](../results/tables/treasury_one_week_volatility.csv) covers expanding historical variance, EWMA and GARCH(1,1). | GARCH leads basket QLIKE and EWMA leads bilateral QLIKE. |
| Archived paper trading, 15O | [Simulation table](../results/tables/treasury_one_week_paper_trades.csv) reports the MA(1) and AR(1) signals with five position rules. | Superseded for trading interpretation by 15Q: the initial weekly mean predates signal completion and is not an executable entry mark. |

## New Data

- November 19 foreign 5Y/10Y sovereign CDS [source inventory and input schema](../data/refresh/sovereign_cds_2026-11-19/). See [country coverage](../results/tables/sovereign_cds_coverage.csv).
- November 2 saved-value risk/NZD workbooks: [data/refresh](../data/refresh/risk_extension_2026-11-02/).
- November 3 public-source collection: [official inputs](../data/official/stress_supply_2026-11-03/).
- Eight-market, 19-quarter collection: [Excel and CSV](../outputs/samim-stress-supply/).
  The November workbook and original CSV are superseded for NZD. Use
  [the corrected panel](../outputs/samim-stress-supply/sovereign_stress_supply_corrected_panel.csv),
  which reconstructs NZD marketable nominal holdings from D30, rather than treating
  non-market issuance as QE holdings. The old Section 15I estimates stay withdrawn.
- November 17 [RBNZ D30 workbook and source notes](../data/official/rbnz_d30_2026-11-17/):
  136 monthly observations, July 2015–October 2026. All 19 matched quarter-end nominal
  totals/secondary-market balances reconcile with NZDM. The source is nominal value,
  and RBNZ holdings cover more than LSAP; missing D30 EQC cells are not filled.
- German long-term general-government face-value holdings and gross outstanding:
  [supplemental table](../results/tables/stress_supply_germany_general_government.csv).
  This is broader than federal-only Bund supply and is not silently inserted into the narrower collection.
- Four supplied [AOFM workbooks](../data/official/aofm_2026-12-04/) resolve the 19-quarter nominal stock gap. The June 2022 annual-report anchor is now a cross-check, not the only Australian observation. All 1,006 positive RBA bond-month positions match the face-value universe.
- The raw CDS workbook is now archived locally and read with its own Excel epoch. All 978 Canadian 5Y serial dates are recovered, yielding 12,111 total quotes with no duplicated date keys. Recomputed coefficients match the archived results; the independent extraction file is not available.
- Earlier AOFM timeouts are resolved by the supplied files. [Remaining Data Gaps](../results/final_execution_2026-12-04/Remaining_Data_Gaps.md) now concerns CDS contract-metadata confirmation only, not repeat price exports.

Historical public dates are not inferred from today's revised download. The collection
originally labeled 76 rows paired using an invalid NZD holdings definition. There
are now 76 paired CAD/GBP/SEK/NZD rows using corrected D30 NZD inputs, and GDP for
all 152 market-quarter rows. The original three-market baseline is retained.
German supplemental coverage and the single Australian stock anchor are separate.

## Remaining Work

The bounded replication, rebound accounting, matched-risk test and stress attribution are
implemented. The supply extension is a diagnostic, not an unfinished claim of causality.
The D30 access gap is resolved by the supplied manual copy. Its dedicated RBNZ
column, less NZDM non-market issuance, yields matched marketable nominal holdings.
Corrected holdings fall from NZD 50.093bn (2021Q4) to 11.691bn (2026Q2), while the
outside-RBNZ nominal stock rises from 73.702bn to 182.087bn. This is not an LSAP-only
flow or pure private-sector free float. No repeat D30 or broad Bloomberg export is
needed for these completed tests.

More defensible supply interpretation also requires vintage-confirmed GDP/holdings, scope-matched
Swiss and Danish holdings, and federal-only German holdings if that narrower scope is retained.
Do not insert quarter-end stocks into a predictive backtest without publication-time evidence.
Executable trading returns would additionally require synchronized bid/ask and complete
portfolio-leg financing/carry/DV01 conventions; no such profitability claim is made.

Other open measurement items are 3M forward-point conventions, EM NDS/CCS rules,
JPY 20Y/30Y and NOK 1Y conventions, NZD detailed swap terms, and independent
benchmark/dollar-convenience validation. These do not block the bounded 5Y/10Y project.

## Reproduce

Install [requirements](../requirements.txt), then from the checkout root:

```bash
python src/restore_shared_data.py
python -m unittest discover -s tests
python -m src.build_research_notebook --execute
```

The original data bundle is checksum-verified. No live Bloomberg login is needed for this snapshot.
If the November 19 raw CDS workbooks are absent, the notebook explicitly loads the
archived aggregate CDS results; it does not claim to rebuild those raw inputs.
The paper itself is linked rather than redistributed; if no local paper PDF exists, its
runtime receipt checksum is null, without changing the recorded model or coefficients.

December 4 final-stage verification after AOFM ingestion: 45 tests ran (44 passed, one independent-source check skipped). All 78 code cells executed without errors, including the Australian source bridge and expanded cohorts. The CDS section is rebuilt from the archived raw workbook with epoch-aware dates. Twelve final figure pairs are exported in PNG/PDF; source-extraction independence and CDS contract metadata remain explicitly unverified.

November 16 verification used a clean archive of the files staged for GitHub:
285 bundle checksums verified, 31 tests passed, all 67 notebook code cells executed
without errors, the new supply figure was embedded, and four key result tables
matched the archived results within numerical tolerance.
