# The Rebound in Relative U.S. Treasury Convenience

Antong (Charlotte) Liu and Qiyuan (Elivia) Cong

Slides 1–21: seminar. Slides 22–32: empirical appendix. Slides 33–36: references and credits. The seven-minute track is a separate rehearsal script.

## 1. The Rebound in Relative U.S. Treasury Convenience

Hi, we’re Charlotte Liu and Elivia Cong. We ask what changed when the relative convenience of holding U.S. Treasuries rebounded after 2023. We’ll show how we reconstructed that measure, which market prices account for the rebound, and what happened when we tried to forecast and trade it.

Our main comparison is a change in relative yields. Keep the dollar, the Treasury and the foreign bond separate throughout the talk.

**Sources**

- NYU Courant, MATH-GA 2755, Fall 2026.
- NYU wordmark from the supplied assets. Template by Timothy Sanders, CC BY 4.0. https://www.overleaf.com/latex/templates/new-york-university-nyu-presentation-template/vgnmxfjctkcr

## 2. Treasuries lost much of their relative yield advantage

Investors once accepted substantially lower yields on Treasuries than on comparable currency-hedged foreign bonds. Both public measures later moved below zero. The 2008 spike is a reminder that the decline was not smooth.

The series here is a rolling median of 21 observations of the daily G10 median. Du, Keerati and Schreger attribute the historical divergence mainly to a narrowing U.S. swap spread. Our question is what changed after 2023. We answer it with a different, fixed group of eight markets and monthly averages, not by splicing a new line onto this chart.

**Sources**

- Source: Du, Keerati and Schreger (2025a), public V4. Final report, Figure 1.
- V4: https://sites.google.com/view/jschreger/CIP

## 3. Dollar convenience and Treasury convenience

To see what rebounded, we first need to put Treasury yields and foreign bond yields in the same currency. Let’s walk through that comparison.

We compare holding a U.S. asset directly with holding a comparable foreign asset and locking in its conversion back to dollars. The measure is the hedged foreign rate minus the direct U.S. rate at the same maturity. Dollar convenience uses benchmark rates, while Treasury convenience uses government bond yields. After the example, we will derive the decomposition.

We write i for the foreign market and $ for the United States. The published series checks government-bond CIP directly. Our swap-based benchmark measure is a proxy for dollar convenience.

**Sources**

- Source: Du, Keerati and Schreger (2025b), equations 1, 2 and 5. Final report, Section 2.1.
- https://doi.org/10.17016/IFDP.2025.1427

## 4. Why the forward premium enters with a minus sign

A hundred dollars buys ninety euros. At five percent, that becomes ninety-four euros and fifty cents. Divide by the forward rate we locked in today. We get 102 dollars and 94 cents, a simple return of 2.94 percent. Buying back each dollar takes more euros than at spot. In logs, the division becomes a subtraction, which is why rho has a minus sign. The hedged foreign log return is 2.90 percent. Subtract the direct U.S. benchmark to get dollar convenience. For Treasuries, the steps are the same with government bond yields.

The 2.90% hedged log return is not yet a convenience yield. Compare it with the one-year U.S. log yield to get the wedge.

**Sources**

- Illustrative calculation using the exchange-rate convention in the final report, Section 2.1.
- Original presentation, numerical example. The rates are hypothetical.

## 5. The same currency hedge cancels in the decomposition

Subtract the dollar formula from the Treasury formula. The same hedge premium appears in both, so it cancels. Regroup by market. Each swap spread is the benchmark swap rate minus the government bond yield. Add dollar convenience back to both sides, and Treasury convenience is dollar convenience plus the U.S. swap spread minus the foreign swap spread.

A decline in the foreign spread raises the relative value of Treasuries, holding the other terms fixed. This can happen without an improvement in U.S. liquidity or an increase in the dollar proxy.

**Sources**

- Source: Du, Keerati and Schreger (2025b), equation 6. Final report, Section 2.2.
- Final report, Sections 2.2 and 3.2.

## 6. The reconstruction closely matches 20 public series

Before comparing the recent period with 2023, we need a consistent yardstick. We matched our Bloomberg reconstruction to the published data through June 2025 and checked both benchmark regimes.

We rebuilt the five- and ten-year government-bond measure from Bloomberg. The inputs are U.S. and foreign government yields, interest-rate swaps and cross-currency basis swaps. We matched markets, maturities and trading dates against the published data. All twenty pairs matched closely, with a minimum correlation of 0.991 and maximum mean absolute error of about 1.1 basis points. The only regime-level flag was Denmark at five years in the newer benchmark regime.

We apply the authors’ currency-specific break dates. Legacy interbank rates can include credit and liquidity premia. Agreement of the government yield series does not validate every dollar funding convention. The arithmetic identity closes by construction.

**Sources**

- Sources: Bloomberg and Du, Keerati and Schreger (2025a). Final report, Sections 3.1 and 5.1.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/tables/treasury_final_replication_validation.csv

## 7. Both maturities rebounded but stayed below zero

With the overlap verified, we can extend the same measure through September 2026. First look at the size of the rebound, then at which prices contributed to it.

This chart follows the same eight markets. The public and Bloomberg lines overlap through June 2025, and our series continues through September 2026. Both maturities fell sharply into 2022. Comparing the 2023 average with January through September 2026, the measure rebounded by about twenty-one basis points at five years and eleven at ten years. Both series are still below zero at the end.

Each plotted month averages dates on which the entire basket has matched observations. The comparison of the two period means instead averages market-month cells with equal country weights. September common-day levels are about −21 and −26 bp, respectively. The chart endpoint is not the size of the rebound.

The basket holds Australia, Canada, Switzerland, Denmark, Germany, the U.K., New Zealand and Sweden fixed. Japan and Norway enter validation only. The rebound remains positive at a May cutoff and after dropping each market in turn. Leave-one-out ranges are 19.20 to 24.23 bp at 5Y and 7.62 to 15.77 bp at 10Y.

**Sources**

- Sources: Bloomberg and public V4. Final report, Figure 2. The vertical line marks the public cutoff.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/tables/treasury_final_country_changes.csv

## 8. Foreign swap spreads account for the rebound

Equation six tells us what moved. The U.S. dollar proxy and the U.S. swap spread both pulled convenience down. Narrower foreign spreads more than offset them. At five years, foreign swap rates fell much more than bond yields. At ten years, higher foreign government yields did most of the work. The identity allocates the observed change to prices. A causal explanation requires separate evidence on what moved those prices.

Read the contributions from left to right. Without the change in the foreign spread, the other two terms sum to −16.24 bp at 5Y and −27.93 bp at 10Y. We show which prices moved. The identity cannot tell us why.

**Sources**

- Source: Bloomberg. Final report, Figure 3 and equation 6. Totals use unrounded values.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/final_execution_2026-12-04/rebound_decomposition.csv

## 9. Lower swap rates led at 5Y, higher bond yields at 10Y

The diamonds show the sum of the two bars. Every foreign spread narrowed. At five years, the mean swap rate fell 41.50 bp and bond yields fell only 4.62 bp. At ten years, swaps fell 8.16 bp while government yields rose 30.89 bp.

A 30.89 bp rise in the government yield contributes minus 30.89 bp to swap minus yield. Equation 6 then subtracts that spread. The same yield move therefore contributes plus 30.89 bp to Treasury convenience.

**Sources**

- Source: Bloomberg. Final report, Table 2 and Section 5.2. Supplement, Figure 3. EUR uses Germany.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/tables/treasury_final_country_changes.csv

## 10. Bond stocks outside central banks grew in six markets

Start with the navy segment, which shows the change in gross bonds outstanding. The teal segment shows how much lower central-bank holdings added to the stock outside the central bank. In Australia, gross stock rose by A$58.30 billion and RBA holdings fell by A$106.45 billion. The two changes add to A$164.75 billion outside the RBA. These are changes between two stock observations. Establishing when and why those changes affected spreads takes a different test.

Each endpoint uses compatible stock and holding definitions within that market. The U.K. series subtracts the monetary-policy Asset Purchase Facility. Germany is a broader-government sensitivity, not a Bund-only estimate.

**Sources**

- Sources: National debt offices and central banks, ECB and OECD. Supplement, Figure 4. Germany covers broader government debt.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/final_execution_2026-12-04/country_supply_endpoint_comparison.csv

## 11. Lower central bank holdings need not mean active sales

The Australian numbers are face amounts for nominal Commonwealth Treasury bonds. Settled issuance and scheduled maturities reconcile gross stock within A$0.095 million. The monthly RBA balance reductions coincide with maturities. That is consistent with runoff, but offsetting trades could be invisible.

Bank of England records separate £90.7743 billion of sales and £179.5635 billion of maturities. The sum is £270.3378 billion. Across markets we can measure stock changes, but cannot label all of them as issuance or active sales.

**Sources**

- Sources: AOFM, RBA and Bank of England APF settlement records. Final report, Section 5.4. Totals use unrounded components.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/final_execution_2026-12-04/uk_apf_active_passive_bridge.csv

## 12. Quarterly supply estimates are imprecise

The outcome rises when the local government yield moves up relative to the swap rate. A positive coefficient is consistent with the proposed supply channel. The dots show estimates. Follow the whiskers and notice that all eight cross zero. In the core sample, moving the supply variable back a quarter also changes the sign at both maturities. These regressions absorb common quarter shocks and country averages. The remaining association still mixes supply, demand and hedging.

The four core markets are Canada, the United Kingdom, New Zealand and Sweden. We scale each stock change by prior-quarter trailing annual GDP and estimate each tenor separately. The samples contain 14 quarters, not 56 to 84 independent time observations.

A one-standard-deviation residualized supply move amounts to just 0.54 bp and 0.32 bp in the core fits. We use calendar-quarter HAC intervals with two lags and 13 degrees of freedom. Gross stock, separate components and country deletions also leave substantial uncertainty.

Rounding check: the 10Y coefficient for core plus Australia and broader Germany is 4.944909 in the archived table. This exhibit uses +4.94 bp directly. The report prose gives +4.95 bp. The interval and interpretation are unchanged.

**Sources**

- Sources: Official supply data, OECD and Bloomberg. Final report, Figure 4. Country and quarter effects, 95% HAC intervals, two lags.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/final_execution_2026-12-04/supply_final_regressions.csv

## 13. The monthly relationship varies by market and maturity

The local outcome is the change in government yield minus the swap rate. The bilateral outcome adds the dollar proxy and the U.S. swap spread. We assign individual bonds to buckets by remaining maturity and use a fixed 4% valuation yield for DV01.

Canada’s 5Y correlation is +0.105 with local compression and +0.318 with bilateral convenience. The bilateral correlation changes sign when supply leads by one month. Final monthly stocks are retrospective, not live trading inputs.

**Sources**

- Sources: National debt and holdings data, Bloomberg. Supplement, Figure 5. March 2023 to June 2026. Denmark is a reconstruction.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/supply_timing_2026-12-08/comparative_summary.csv

## 14. CDS repricing points in the opposite direction

Sovereign CDS is a market measure of the cost of protection against default. In the weekly data, wider CDS went with narrower foreign swap spreads. But average CDS fell over our rebound window. For the same countries, the CDS-implied change was about minus four basis points, while actual compression was about plus forty. The saved-value workbook reproduces the slopes. We still need Bloomberg DES and FLDS confirmation of the instruments, units and quote source, so the credit interpretation is conditional on the supplied labels. The episode comparison transports an estimated weekly slope across periods and serves as a sign-and-scale diagnostic.

At 5Y the matched sample is Canada, Switzerland, Germany and New Zealand. At 10Y it excludes Germany. The weekly fits include country and week effects. Repairing 978 Canadian date cells does not independently confirm the CANPAC entities, contract terms, quotation source or basis-point field.

**Sources**

- Source: Bloomberg, conditional on the saved CDS labels. Final report, Figure 5. Whiskers reflect only weekly slope uncertainty.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/final_execution_2026-12-04/cds/sovereign_cds_rebound_summary.csv

## 15. The random walk leads both basket forecasts

For the basket, we average the eight markets first and forecast one series. For bilateral forecasts, we model each U.S.–foreign pair separately and pool the errors. The random walk wins for both baskets. The individual pairs show small gains.

The forecasts predict weekly changes. The random walk predicts zero. We refit the two no-drift alternatives at every eligible Friday. The 5Y and 10Y samples include 73 and 71 origins, respectively. Both bilateral models lose to the random walk in 2025 and improve in 2026.

**Sources**

- Source: Bloomberg. Final report, Table 3. January 17, 2025 to September 18, 2026. Lower RMSE indicates a smaller forecast error.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/tables/treasury_one_week_blp_rmse.csv

## 16. Settled supply flows did not improve the forecasts

Only Australian tenders and active U.K. APF sales enter the overlay. Use the prior week’s DV01 flow and estimate the correction from forecast errors already observable by the signal date. No future stock vintages enter.

We observe only three active U.K. 10Y flow weeks. The result applies to these two public components, not to every possible measure of net supply. The face-value and direct AR checks also fail to reduce the four RMSEs.

**Sources**

- Sources: AOFM, Bank of England and Bloomberg. Final report, Section 5.6. Flows must settle strictly before each Friday forecast.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/public_supply_forecasting_2026-12-08/forecast_summary.csv

## 17. A forecast sets direction, and volatility sets exposure

The forecast sets trade direction. Volatility sets position size. Inverse volatility gives calmer markets more weight and still uses the full budget. The signal filter skips positions if the forecast is less than a quarter of predicted volatility in magnitude. That left just eight to fifteen percent of the budget deployed.

For a positive signal we buy the Treasury and short the dollar-hedged foreign bond. Reverse both legs for a negative signal. A DV01 matches the dollar value of a one-basis-point yield change, not the capital invested.

We use EWMA decay of 0.94 or GARCH(1,1) calibrated before 2025. For each market we compare the absolute forecast with one quarter of that market’s predicted volatility. A skipped allocation stays idle.

**Sources**

- Sources: Bloomberg and authors’ simulation. Final report, Sections 3.6 and 5.6. Exposure is the average share of the DV01 budget used.
- Supplement, trading replay and volatility diagnostics.

## 18. Entry timing removes most of the apparent profit

Weekly averages incorporate observations from before the signal could be traded. Holding origins and weights fixed isolates a 17.85 bp reduction from using subsequent marks. An earlier headline used an additional origin and is not the baseline here.

Enter on the first common mark after Friday. Exit on the last common mark within seven calendar days of the signal. Require at least two marks in both the primary and delayed windows. The full-budget scenario charges 72 times 0.25 bp, or 18 bp.

**Sources**

- Source: Bloomberg and authors’ simulation. Final report, Section 5.6. The 0.25 bp round-trip cost is illustrative.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/final_execution_2026-12-04/trading_execution_bridge.csv

## 19. Both equal-DV01 strategies lose after assumed costs

Gross P&L is the signed change in the spread, normalized by the DV01 budget. The two paths turn down sharply in spring 2026. Even with no assumed cost the final gains are small relative to the swings.

These are indicative marks. Bid–ask spreads, funding, carry and roll are not independently modeled. The two lines differ only in the illustrative charge.

**Sources**

- Source: Bloomberg and authors’ simulation. Final report, Figure 6. Equal DV01 across eight markets. The cost is illustrative.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/final_execution_2026-12-04/final_trading_weekly_paths.csv

## 20. Weekly mean P&L intervals include zero

The 95% intervals describe weekly mean P&L. Weekly SD and average P&L use bp per week. Total P&L and maximum drawdown use spread bp. Proxy Sharpe is the square root of 52 times weekly mean divided by weekly SD.

The common cost is constant each active week, so it shifts the mean without changing SD. The intervals are too wide to establish a positive expected net result.

**Sources**

- Source: Final report, Table 4. Four-week circular calendar blocks, 2,000 draws. Costs in bp per deployed DV01 round trip.
- Supporting materials: reproduction/trading_intervals.csv and bootstrap_trading.py.

## 21. What the rebound tells us about Treasury pricing

Let’s return to the original question. The decomposition gives us a clear answer about which prices moved. The supply, credit and trading tests tell us where the evidence is still limited.

If you take away one result, it’s that the two maturities rebounded through different foreign price components. Lower swap rates mattered most at five years. Higher government yields mattered most at ten. We still need a design that isolates supply from demand and hedging. The bilateral gains were small. Public flows made all four RMSEs worse. Retesting the strategy with executable quotes and fuller costs would tell us whether the gross signals translate into a trade.

Separating the swap leg from the government yield leg is the central result. A useful next test would isolate unexpected supply news rather than treating a change in the measured stock as a shock. Executable prices would be essential for a new trading test.

**Sources**

- Sources: Final report, Sections 5–7. Supplement and authors’ calculations.
- Final report, discussion and conclusion.

## 22. Convenience fell relative to ordinary weeks

We identified thirteen stress weeks using unusually large increases in the VIX, a market volatility gauge. Treasury convenience changes were about 1.25 basis points lower than in ordinary weeks. Australia, Germany and Sweden showed the largest negative bilateral differences. The common U.S. swap spread also contributed negatively. When Australia is removed, the five-year interval spans zero.

The stress indicator selects log changes in weekly-average VIX above the 90th percentile estimated over 2010–2022. Each average requires at least three observations. We identify 13 weeks per maturity.

The common U.S. spread contributes −0.71 and −0.96 bp once. At 5Y and 10Y, the bilateral contrasts are Australia −3.99 and −3.74 bp, Germany −2.57 and −2.46 bp, Sweden −2.46 and −2.42 bp. The dots show individual comparisons, not additive contributions or absolute Treasury returns.

**Sources**

- Source: Bloomberg. Final report, Section 5.3. Whiskers: 95% HAC intervals, 26 lags. Basket: 95% block bootstrap intervals.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/tables/country_stress_estimates.csv

## 23. The Swedish 10Y result depends on the cutoff

We value each nominal bond at a fixed 4% yield so that changing market yields do not mechanically alter the duration measure. We use four to under six years for the 5Y bucket and nine to under eleven years for 10Y.

In May 2026 one Swedish bond moved below nine years remaining. The measured DV01 in the narrow bucket dropped even though the bond remained outstanding. Widening the bucket largely removes the correlation. Face amounts and lags provide separate robustness checks.

**Sources**

- Sources: Swedish National Debt Office, Sveriges Riksbank and Bloomberg. Final report, Section 5.4.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/supply_timing_2026-12-08/comparative_summary.csv

## 24. Australia and Sweden: changes over three months

The large Swedish 10Y supply move illustrates a maturity rule. It is not evidence that the central bank sold the bond. Australian outcomes likewise do not track every change in measured duration.

Each point is a trailing three-month change from the monthly data. The rows show outside-central-bank DV01, government yield minus swap rate, and bilateral Treasury convenience. Each axis uses its own scale. The windows overlap, so they are descriptive.

**Sources**

- Sources: AOFM, RBA, Swedish National Debt Office, Sveriges Riksbank and Bloomberg.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/supply_timing_2026-12-08/

## 25. Canada and the U.K.: changes over three months

The non-overlapping one-month correlation for Canada 5Y is +0.318 with bilateral convenience and +0.105 with local compression. The first changes sign when supply leads by one month. Do not read those correlations off the smoothed panels.

Each point is a trailing three-month change from the monthly data. The rows show outside-central-bank DV01, government yield minus swap rate, and bilateral Treasury convenience. Each axis uses its own scale. The windows overlap, so they are descriptive.

**Sources**

- Sources: Bank of Canada, U.K. DMO, British Government Securities Database, Bank of England and Bloomberg.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/supply_timing_2026-12-08/

## 26. Denmark: changes over three months

Denmark is reconstructed rather than continuously observed on the same basis as the four core monthly markets. Keep it distinct from both the core panel and the Denmark 5Y benchmark transition check.

Each point is a trailing three-month change from the monthly data. The rows show outside-central-bank DV01, government yield minus swap rate, and bilateral Treasury convenience. Each axis uses its own scale. The windows overlap, so they are descriptive.

**Sources**

- Sources: Danmarks Nationalbank and Bloomberg. Sensitivity sample only.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/supply_timing_2026-12-08/

## 27. Supply and CDS remain imprecise in joint tests

We fit supply only, CDS only and the joint specification on exactly the same observations within a tenor from 2023Q2 through 2026Q2. The 5Y sample covers Australia, Canada, the U.K. and New Zealand. At 10Y Sweden replaces Australia.

Supply slopes use bp of compression per ten GDP percentage points. CDS slopes use bp of compression per bp of CDS widening. Improvements in within-sample fit are small and do not demonstrate predictive power. CDS metadata remain unverified.

**Sources**

- Sources: Bloomberg and national supply data. Final report, Section 5.5. Country and quarter effects. HAC intervals with two lags.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/final_execution_2026-12-04/supply_cds_joint_results.csv

## 28. Why we model changes instead of levels

ADF takes a unit root as the null, while KPSS takes stationarity as its null. The 10Y trend ADF p-value is 0.0165 and is sensitive to lag choice. We therefore avoid claiming stable long-run mean reversion.

MA(1) has the lowest corrected Akaike information criterion at both maturities. A negative coefficient captures a tendency for changes to reverse. It does not guarantee better forecasts. Basket volatility forecasts favored GARCH, while bilateral volatility favored EWMA.

**Sources**

- Source: Final report, Sections 3.6 and 5.6. ADF and KPSS specifications omit a time trend.
- Said and Dickey (1984), Kwiatkowski et al. (1992), Hurvich and Tsai (1989).

## 29. Bilateral gains concentrate in 2026

For 5Y we have 40 origins in 2025 and 33 in 2026. For 10Y the counts are 41 and 30. Pooling the eight markets gives 584 and 568 bilateral errors. The full-sample 10Y MA improvement is less than 0.001 bp.

Australia accounts for 84% of the 5Y and 71% of the 10Y reduction in 2026 pooled AR squared errors relative to the random walk. The gains survive excluding Australia, Germany and Sweden in part because of New Zealand. Germany worsens in the full sample.

**Sources**

- Source: Bloomberg. Final report, Table 3. Forecast origins from January 17, 2025 to September 18, 2026.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/tables/treasury_one_week_blp_rmse.csv

## 30. Position sizing changes exposure and drawdown

Compare the gross case with a cost scenario of one quarter basis point per unit of deployed DV01 per round trip. The charge is a modeling assumption. The indicative marks do not capture execution, financing, carry or roll. Sharpe, drawdown and weekly volatility are calculated before costs. With AR and EWMA filtering, zero-cost Sharpe was 0.43, and maximum drawdown was 4.54 basis points. Every strategy lost money at a quarter basis point. AR with EWMA filtering lost the least.

Each signal trades the same calendar. Gross metrics use next-session entry. The cost applies to the amount of the DV01 budget actually deployed, not the full amount when exposure is small.

**Sources**

- Source: Supplement, trading intervals. Weekly SD in bp. P&L and maximum drawdown in spread bp. Sharpe is an annualized proxy.
- Supporting materials: reproduction/trading_intervals.csv.

## 31. The EWMA filter leaves most of the budget idle

Both panels use the same AR signal and the same vertical scale. The equal-weight trade ends down 15.55 basis points after costs. The EWMA filter reduces exposure and the loss to 0.64 basis points.

Filtered AR trades in 57 of 72 weeks, using 13.9% of the DV01 budget on average. Lower exposure cuts the cost charge as well as gross risk. We do not infer an improvement in signal quality from a smaller loss.

**Sources**

- Source: Bloomberg and authors’ simulation. Final report, Section 5.6. The 0.25 bp cost is illustrative.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/final_execution_2026-12-04/final_trading_weekly_paths.csv

## 32. The supply adjustment changed five positions

The monthly test uses finalized monthly positions to ask whether changes in outside-central-bank duration and spreads move together. A bond can cross a maturity boundary while it is still outstanding. For example, this matters for Swedish 10Y results. The flow test asks what could have been used by a Friday forecast. We only use public auction or gilt-sale flows settled before the origin. The added DV01 signal increases RMSE in all four comparisons. The equal-weight overlay improves cumulative net proxy P&L by 3.38 bp, with a block-bootstrap interval of −0.88 to +9.94 bp. It still loses 12.03 bp at the assumed 0.25 bp round-trip charge.

The incremental interval describes a difference in cumulative P&L, unlike the intervals for weekly means in Table 4. Three Australian and two U.K. direction changes drive the entire DV01 difference. The adjusted strategy remains negative after costs.

**Sources**

- Sources: AOFM, Bank of England and Bloomberg. Final report, Section 5.6. Paired four-week circular blocks, 2,000 draws.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/public_supply_forecasting_2026-12-08/

## 33. Benchmark measures and market structure

Thank you for listening. The original CIP series and research papers are listed here.

The reference paper is the Federal Reserve discussion paper. The separately published V4 data are the comparison benchmark.

**Sources**

- Full bibliographic details and data links appear in the Word-aligned final report.
- Final report bibliography. https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/

## 34. Arbitrage, safe assets and sovereign credit

These studies motivate the tests of bond supply, sovereign credit and intermediaries. Our decomposition does not establish which mechanism prevailed.

**Sources**

- Full bibliographic details and data links appear in the Word-aligned final report.
- Final report bibliography. https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/

## 35. Official data and instrument coverage

Stocks and measured central bank holdings must use compatible issuer coverage and valuations. The German sample covers broader government. Denmark is a separate reconstruction. OECD GDP is in current local prices.

**Sources**

- Source directory: final report, Section 4 and bibliography. Supporting materials include data definitions and frozen inputs.
- https://github.com/charlotte7795/treasury-convenience-research/tree/16da8ef2c89cd272c3b8fd41c416237b606bc4bb/results/final_execution_2026-12-04/

## 36. Methods and acknowledgments

Samim Ghamami provided early research direction and guidance on replication. Rob Reider and Calin Ciordas provided project mentorship.

OpenAI ChatGPT and Codex assisted with organization, editing, coding, debugging, processing, documentation, reproducibility checks and presentation design. Evidence comes from the sources and archived results identified on each slide.

The updated Beamer theme adapts the original with new layout, typography, colors, charts and notes. The supplied NYU wordmark retains its original ownership.

**Sources**

- Adapted from Timothy Sanders, New York University (NYU) Presentation Template, CC BY 4.0. Source and license in the notes.
- https://www.overleaf.com/latex/templates/new-york-university-nyu-presentation-template/vgnmxfjctkcr (license: https://creativecommons.org/licenses/by/4.0/)
