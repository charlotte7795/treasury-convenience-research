# Final Research Findings

Updated December 4, 2026. This is the controlling economic and trading conclusion for the bounded capstone study. The canonical notebook contains the calculations, saved outputs and history; Sections 15R-15S control the final results. Results are latest-vintage retrospective evidence, not causal estimates or a verified real-time supply forecast.

## Bottom Line

The raw-data reconstruction supports a clear relative-Treasury-convenience rebound. Its positive accounting contribution comes from foreign swap-spread compression, not from a recovering dollar-convenience proxy. Measured bond stocks outside central banks/APF rose, but the locked quarterly tests do **not robustly establish supply as the explanation**. Adding sovereign CDS on matched observations does not resolve this gap. The existing models do not beat the random walk for basket forecasts, and the corrected trading proxy does not establish executable profits.

**Stop expanding supply specifications.** The supplied AOFM files have now passed the nominal face-value/RBA scope bridge and Australia has been added to the predeclared cohorts. The inconclusive conclusion survives. No new model, threshold or outcome-selected sample was introduced. No Supply-ARMAX is justified by these results or by unverified release histories. The pre-Australia snapshot is preserved under `output/archive/pre_australia_2026-12-04/`.

## 1. Accounting Result: What Rebounded?

Fixed eight markets, complete country-month means; 2023 annual mean to January-September 2026 mean. Basis points:

| Component | 5Y | 10Y |
|---|---:|---:|
| Relative Treasury convenience | +20.65 | +11.12 |
| Dollar-convenience proxy contribution | -13.17 | -15.20 |
| U.S. swap-spread contribution | -3.07 | -12.73 |
| Minus foreign swap-spread contribution | +36.88 | +39.05 |
| Foreign swap-rate change | -41.50 | -8.16 |
| Foreign government-yield change | -4.62 | **+30.89** |

The identity is `Treasury convenience = dollar proxy + US swap spread - foreign swap spread`. At 10Y the government yield **increased 30.89 bp**, contributing **-30.89 bp** to the foreign swap spread because that spread is swap minus government yield. These signs are not interchangeable. Combined with the -8.16 bp swap move, the foreign spread changes -39.05 bp. Accounting is not causal attribution.

Evidence: [component table](rebound_decomposition.csv); figures 01-04 in [figures/](figures/). Public versus raw validation uses identical country/date observations; the marked extension boundary is the end of the public overlap, not an invented paper-publication date.

## 2. Sovereign Supply: Matched Endpoints

Stock reference dates: **March 31, 2023 to June 30, 2026**. Prices use the same common actual endpoint quote dates, at or before those stock dates, with a seven-calendar-day staleness maximum. Same-quarter mean price sensitivity is also retained. These endpoints differ deliberately from the annual-mean accounting window above.

Amounts below are **local-currency billions**, so their levels cannot be compared directly across currencies. Outside-CB changes normalized by the fixed initial trailing-four-quarter GDP are comparable percentage-point quantities.

| Market | Gross-stock change | CB/APF holding change | Outside-CB change | Outside-CB increase / initial GDP (pp) | 5Y compression (bp) | 10Y compression (bp) |
|---|---:|---:|---:|---:|---:|---:|
| AUD | +58.300 | -106.453 | +164.753 | +6.46 | +40.60 | +60.50 |
| CAD | +258.119 | -170.609 | +428.728 | +14.80 | +25.47 | +33.33 |
| GBP | +473.665 | -270.338 | +744.003 | +28.12 | +55.13 | +38.24 |
| NZD | +49.161 | -36.691 | +85.852 | +21.80 | +33.78 | +45.46 |
| SEK | +145.285 | -232.262 | +377.547 | +6.37 | +46.17 | +52.07 |
| Germany, broader scope | +354.358 | -204.611 | +558.969 | +13.69 | +59.60 | +64.84 |

All measured outside-CB stocks increase. Gross-stock growth is the larger arithmetic contribution in CAD, GBP, NZD and broader Germany; declining holdings contribute more in AUD and SEK. These are stock-accounting quantities, not automatically verified net issuance. GDP denominator growth is separately reported; it is not labeled issuance or QT.

**Australia measurement and flow bridge:** 55 actual monthly stocks (2021Dec-2026Jun), 19 quarter-ends, and 1,006 positive RBA bond-month positions match by maturity/coupon. AOFM FaceValue uses negative liability amounts; these are reversed to positive stock and reconcile to the published total. Individual blanks are retained, not filled. AUD nominal Treasury Bonds include the nominal green bond but exclude indexed bonds, bills and semis; the 32 RBA nominal bond series sum to AGSHSTOT. The June 2022 stock reconciles to the previously saved annual-report control within its published rounding.

From March 2023 to June 2026, actual settled nominal issuance is **AUD 290.000bn** and scheduled maturity principal from prior-month face stock is **231.699708bn**. The **-AUD 95,000** residual is retained (monthly absolute maximum AUD 60,000), yielding the 58.300197bn gross-stock increase. The provided buyback and switch archives have no recorded analysis-window events; exhaustiveness is not independently certified. This is an issuance-identified scheduled-maturity bridge, not complete independently observed net transaction flows. About **64.6%** of the outside-RBA stock increase comes from lower RBA holdings. Every observed post-March-2023 holding reduction aligns with maturity months; there are no nonmaturity net position changes. This is consistent with passive runoff but does not rule out offsetting gross trades. The actual net/GDP ratio increases 2.83 pp, less than the fixed-denominator 6.46 pp contribution because GDP grew. Newer observations and future settlement dates in the source files are excluded from the frozen sample.

Coverage boundaries: CAD uses the same-table G4 par bonds/notes proxy, not verified domestic conventional-only debt; GBP subtracts monetary-policy APF, not all BoE portfolios; NZD uses the corrected D30 nominal marketable-holdings bridge, not LSAP-only; SEK matches conventional nominal bonds and SO1xxx holdings; Germany matches S13 long-term face-value debt to euro-area central-bank holders, not federal Bunds or Bundesbank-only holdings. German all-denomination coverage can also contain FX/stock-flow effects. Other official holders are not universally removed: these are not pure private-sector free-float measures.

**Actual active/passive distinction where available:** the existing UK APF nominal settlement/ISIN records reconcile the £270.338bn holdings decline into **£90.774bn active sales** and **£179.564bn maturity runoff**, with no purchases recorded in the window and a numerical reconciliation error below £2m. This result is APF-specific. Other countries' negative holding changes remain stock changes, not inferred active sales.

Evidence: [country comparison](country_supply_endpoint_comparison.csv), [quarterly stocks](supply_stock_panel.csv), [Australia scope receipt](australia_scope_receipt.json), [Australia monthly flow bridge](australia_monthly_stock_flow_bridge.csv), [matched bond positions](australia_bond_scope_match.csv), [UK active/passive bridge](uk_apf_active_passive_bridge.csv), and figures 05a-05e.

## 3. Locked Quarterly Supply Tests

Primary core: CAD/GBP/NZD/SEK; **14 quarters, 2023Q1-2026Q2**, 56 country-quarter rows per tenor. Germany sensitivity: five countries, 70 rows. Outcome is the change in government yield minus swap, so positive means foreign swap-spread compression. Explanatory balance changes use previous-quarter trailing-four-quarter GDP. Coefficients below are **bp per 10 GDP percentage points**; divide by ten for a one-GDP-pp change. Country and quarter effects remove fixed market differences and common global repricing. Intervals are exploratory 95% calendar-quarter-score HAC-2 with t(T-1); HAC-4 and all country deletions are saved.

| Core specification / predictor | 5Y estimate [95% CI] | 10Y estimate [95% CI] |
|---|---|---|
| Net stock change | +9.14 [-14.83, +33.11] | +5.45 [-15.03, +25.93] |
| Gross stock change, alone | +7.14 [-5.21, +19.49] | +2.38 [-8.82, +13.59] |
| One-quarter lagged net change | -1.10 [-52.28, +50.08] | -5.43 [-42.76, +31.91] |
| Gross change, controlling holding reduction | +4.02 [-33.44, +41.49] | +8.37 [-27.39, +44.12] |
| Holding reduction, controlling gross change | -7.90 [-89.20, +73.40] | +15.15 [-66.91, +97.21] |

Adding broader Germany gives contemporaneous net slopes **+6.94 [-15.50, +29.37]** and **+4.55 [-15.27, +24.36]**. All contemporaneous net-change country-deletion intervals include zero; the core 10Y sign turns negative when NZD is removed. The former favorable three-country lag result is not a defensible selected headline. At the core within-sample exposure SD, the contemporaneous point estimates imply only about **0.54 bp / 0.32 bp** of quarterly repricing, with wide uncertainty.

**Australia update, same predeclared models:** core plus AUD has 70 rows per tenor; core plus AUD and broader Germany has 84. Net-change slopes are **+10.24 [-10.22,+30.69] / +5.85 [-14.79,+26.49]** with AUD, and **+7.91 [-11.23,+27.04] / +4.95 [-15.46,+25.35]** with both additions. One-quarter lagged slopes with AUD are -3.01/-6.31; with AUD and Germany -8.33/-11.71. All these intervals span zero. Gross/holdings splits and all contemporaneous net country-deletion intervals also span zero. The four cohorts retain only 14 distinct calendar quarters, not necessarily independent shocks. Original core and German-sensitivity coefficients are unchanged; this is a sample expansion, not new specification search.

The direct 10Y-minus-5Y response contrast is **-3.69 [-17.46, +10.08]** in the core, and **-2.39 [-15.78, +11.00]** with broader Germany. There is no precise maturity-response difference. Because the same aggregate stock measure enters both tenors, this is a price-sensitivity comparison, not maturity-specific supply identification.

With AUD, the paired-tenor contrast is **-4.39 [-16.61,+7.83]**; with AUD and broader Germany it is **-2.96 [-14.95,+9.03]**. The maturity conclusion is unchanged.

Net versus gross models use identical samples. Split models never include net, gross and holdings together. Four/five country clusters and 14 time periods do not justify strong asymptotic confidence, causal claims, or selecting a favorable p-value. Quarter effects also mean these tests cannot determine the effect of a common global QT wave.

Evidence: [all supply coefficients and robustness](supply_final_regressions.csv), [paired-tenor contrast](supply_tenor_contrast.csv), [quarterly estimation panel](supply_final_quarterly_panel.csv), figure 05d.

## 4. CDS Correction and Joint Test

The raw workbook uses the **1900 Excel date system / 1899-12-30 epoch**. The old native-date-only parser would accept 11,133 observations and reject all 978 Canadian 5Y serial-date observations. The repaired parser accepts **12,111**, including CAD 5Y January 2, 2023-September 30, 2026; no duplicate keys, weekend dates, nonpositive/nonfinite quotes, or out-of-window dates pass validation. Raw prices are unchanged. The independent extraction workbook is absent, so that second-source reconciliation is not claimed.

Recomputed CDS regressions equal the archived coefficients at saved precision. Weekly two-way-FE yield-minus-swap slopes remain **+0.255 at 5Y [0.113,0.397]** and **+0.232 at 10Y [0.062,0.402]**. Thus the archived analysis apparently already incorporated these observations; the correction restores direct raw-file reproducibility rather than creating a new weekly finding. Reference-entity and quote-unit metadata remain inherited from the supplied workbook, not newly DES-certified.

**Metadata boundary:** the raw workbook still explicitly marks curve identity/units/source as unverified. Accordingly all CDS interpretations here are conditional on the supplied curve labels. In particular the editable Canadian CANPAC entries require confirmation from the original downloader or existing DES/FLDS evidence before a definitive sovereign-credit interpretation. This is a genuine metadata gap, not a reason to redownload numeric histories or invent a replacement ticker. The missing independent extraction and metadata confirmation are different limitations.

The joint supply/CDS comparison uses **the same actual rate/CDS dates** and exactly the same observations across its three models. It requires complete monthly/quarterly means and adjacent quarters; no CDS filling. The locked gate requires >=3 countries, >=8 quarters, >=28 rows, >=4 observed quarterly changes per country and >=2 countries per quarter. These are feasibility safeguards, not proof of adequate statistical power.

| Tenor / sample | Supply-only slope | CDS-only slope | Combined supply slope | Combined CDS slope |
|---|---|---|---|---|
| 5Y: AUD/CAD/GBP/NZD, 42 rows, 13 quarters | 10.92 [-14.40,36.25] | 0.135 [-0.457,0.727] | 12.63 [-14.64,39.89] | 0.238 [-0.550,1.025] |
| 10Y: CAD/GBP/NZD/SEK, 42 rows, 13 quarters | 8.00 [-23.29,39.29] | 0.031 [-0.864,0.927] | 10.75 [-29.69,51.18] | 0.141 [-1.032,1.313] |

Supply is per 10 GDP pp; CDS coefficients are per 1 bp CDS change. Within R-squared increases from **0.0421 to 0.0586** at 5Y and **0.0171 to 0.0253** at 10Y when CDS is added to supply. Neither predictor is precise. The 5Y sample gains nine existing Australian CDS/rate rows after its supply leg is admitted; the 10Y sample is unchanged because AUD has only three eligible adjacent quarterly changes, below the fixed four-change minimum. The two tenor samples are not identical country cohorts. The former 33-row 5Y joint result is retained in the archive, not presented as current. This small quarterly test does not contradict a weekly association on a different sample or establish forecasting value.

Evidence: [ingestion changes](cds/sovereign_cds_ingestion_check.csv), [rebuild versus archive](cds_repair_vs_archive.csv), [joint coverage](supply_cds_joint_coverage.csv), [joint-model results](supply_cds_joint_results.csv), [exact joint sample](supply_cds_joint_sample.csv).

## 5. Original-Paper Replication Versus Our Extension

The raw CIP/convenience construction and public-overlap comparison remain replication evidence. These supply tests are **our post-2023 mechanism extension**, not exact reproduction of original Eq.8/9, Tables 6/7/A4 or Figure 9. The paper uses different periods, debt/GDP definitions, outcomes and fixed-effects structures; Figure 9 is a long-period cross-section, not this quarterly design. Do not relabel the new tables as exact paper replications.

No US ex-Fed download is needed to execute the present single-tenor country/quarter-FE tests. A common US supply term is absorbed by quarter effects; subtracting a common US quarterly supply change cannot independently identify it. Exact historical paper supply replication would be a separate data exercise and is outside the frozen scope.

## 6. Forecasting and Corrected Trading

Existing expanding-window no-drift MA(1)/AR(1) forecasts are unchanged; no new specifications, filters, volatility rules or Supply-ARMAX. Basket one-week-ahead RMSE, bp:

| Basket | Random walk | MA(1) | AR(1) | Forecasts |
|---|---:|---:|---:|---:|
| 5Y | **1.286** | 1.336 | 1.329 | 73 |
| 10Y | **1.494** | 1.596 | 1.562 | 71 |

The random walk leads both baskets. Forecast origins run January 17, 2025-September 18, 2026. The table retains all bilateral forecasts too; prediction dates and targets are not changed to rescue trading performance.

### Primary Trading Performance

Fixed equal absolute-DV01 positions, eight markets, **72 identical forecast origins**, January 17, 2025-September 11, 2026. Entry is the first common actual quote session after signal completion; exit is the final common session in that completed comparison week. Exposure is active in all 72 eligible weeks, mean absolute exposure 1.0; 72 of 87 calendar origins are eligible, with excluded observations not filled as zero P&L.

| Signal / assumed round-trip cost | Mean weekly bp [95% CI] | Weekly SD bp | Annualized P&L Sharpe | Cumulative bp | Maximum drawdown bp |
|---|---|---:|---:|---:|---:|
| MA(1), zero | 0.036 [-0.337,0.400] | 1.368 | 0.189 | +2.587 | 16.331 |
| MA(1), 0.25 bp | -0.214 [-0.587,0.150] | 1.368 | -1.129 | -15.413 | 22.475 |
| AR(1), zero | 0.034 [-0.304,0.353] | 1.187 | 0.207 | +2.449 | 14.759 |
| AR(1), 0.25 bp | -0.216 [-0.554,0.103] | 1.187 | -1.312 | -15.551 | 20.223 |

Intervals are exploratory circular four-calendar-week block-bootstrap intervals, conditional on the fixed models. Weekly-volatility, Sharpe and scaled cumulative-P&L intervals are also in the performance CSV. Annualized Sharpe is `sqrt(52)*mean(weekly P&L)/SD(weekly P&L)` under a zero proxy cash benchmark; it is not an investable excess-return Sharpe.

**Execution reconciliation:** the old +21.582 bp MA(1) headline used 73 origins. Removing the unmatched origin accounts for +1.143 bp, leaving +20.439 bp on the common 72 origins. Correcting only entry/exit marking removes another **17.852 bp**, leaving +2.587 bp. For AR(1), the corresponding bridge is +20.650 -> +19.507 -> +2.449 bp. Do not attribute the whole change to sample size or compare different position rules.

The **0.25 bp total round-trip cost is illustrative**, not an observed/calibrated cost estimate. It is charged once per deployed spread budget each week. The zero-cost break-even budget is only about 0.036 bp for MA(1) / 0.034 bp for AR(1). Both zero-cost mean intervals include zero. Even cost-adjusted negative point estimates have intervals including zero: the supported conclusion is **no established profitable executable strategy**, not a proven negative expected return.

These are normalized DV01 spread-P&L proxies, not actual capital returns, NAVs or alpha. Indicative component quotes are not synchronized executable bid/ask; financing, carry, roll, hedge revaluation and full-leg transaction costs are not modeled. Historical weekly-mean trading, alternative position filters and invalid NZD stress-supply results remain historical/withdrawn, not final headlines.

Evidence: [forecast performance](final_forecasting_performance.csv), [trading performance and intervals](final_trading_performance.csv), [execution bridge](trading_execution_bridge.csv), [weekly paths](final_trading_weekly_paths.csv), figures 06-07.

## Freeze and Remaining Action

All finite models, including the Australia additions, have been executed. The earlier AOFM access gap is resolved by four checksummed user-supplied workbooks; failed automatic requests remain historical provenance. No further model search is justified. [Remaining_Data_Gaps.md](Remaining_Data_Gaps.md) now requests only genuine CDS contract-metadata confirmation, not another quotation download. Do not delay the completed study for CHF/DKK, US ex-Fed data or new trading inputs. Trading, forecasting, raw CIP and the annual-mean rebound accounting are unchanged by the new supply files.
