# Monthly 5Y and 10Y bond supply across the Treasury convenience sample

This extension compares month-to-month movements and fixed calendar subperiods during the 2023–26 rebound. It follows the existing [quarterly supply study](../final_execution_2026-12-04/Final_Research_Findings.md). The study uses outside-central-bank net DV01 as the primary supply measure and net face value as a robustness measure. The same fixed 4% yield is used for DV01. The primary remaining-maturity buckets are [4,6) and [9,11) years. The wider buckets are [3,7) and [8,12) years. March 2023 to June 2026 provides 40 levels and 39 changes per market and tenor. We test changes in bilateral U.S. Treasury convenience and changes in the local government yield minus swap rate. The reported Newey–West intervals are exploratory and unadjusted for multiple comparisons. A positive local spread outcome means an increase in the foreign government yield minus the swap rate, equivalently a compression of the swap-minus-government-yield spread. It is the local contribution to bilateral U.S. Treasury convenience. The total bilateral outcome also includes the U.S. swap-spread and U.S. dollar/basis terms. Market prices use the last complete 5Y/10Y quote date on or before month-end within each country. Lags of 0, 1 and 2 months compare supply in month t−k with pricing in month t. The charts show overlapping trailing three-month changes. Diagnostics use monthly observations and a three-lag Bartlett HAC covariance with small-sample adjustment and a t critical value. The analysis uses finalized holdings and has no publication-date signal or out-of-sample trading test.

## Coverage

| Currency | Scope and status |
|---|---|
| AUD | Prior verified conventional nominal government bond and RBA matched panel, including the Australian nominal green Treasury bond. |
| SEK | Prior verified conventional Swedish bond and Riksbank match. |
| CAD | Complete timing estimates. Bank of Canada fixed-rate domestic federal bonds and Bank of Canada par holdings. Real-return bonds are removed. For 2023–24 there are eight months where calendar month-end gross and last published holdings marks differ by one to three days. From 2025 gross uses the holdings date where available. |
| GBP | Complete timing estimates for conventional gilts minus monetary-policy APF. Gross stocks are from the Heriot-Watt/Institute and Faculty of Actuaries/ESCoE British Government Securities Database. Holdings are reconstructed from Bank of England nominal purchases and sales by ISIN, allowing redemption. The 14 quarterly gross and APF totals independently match the project's published levels within £2m. The subtraction covers the APF portfolio. |
| DKK | Reconstructed sensitivity. The Danish central-bank balance-sheet item DNSNB1/VSA reports zero domestic central government securities for every month used. The underlying conventional gross stock is reconstructed from year-end issue-level anchors and daily nominal net issuance on trade date. Green and inflation-linked issues are excluded. The flow totals do not exactly replicate the anchors. Year-end security-level differences are reported (largest DKK 1.334bn), and December stocks use the published values. Other months are provisional reconstructed stocks. The existing [DKK 5Y benchmark review](../../README.md) also applies to the bilateral price series. |
| NZD | Not estimable on the same basis. NZDM provides marketable nominal issue-level gross positions, but D30 is an aggregate balance. RBNZ D3 would enable an LSAP-only bridge using purchase and sale tabs. Published download returned HTTP 403 in the current session. Even with that file, non-LSAP holdings would need verification or the measure must be labelled outside-LSAP. |
| EUR | Not estimable on the same basis. Use German securities to match the market outcome. Monthly ECB gross stocks for the German general-government sector (S13) and quarterly central-bank holdings context (S121) are broader or less frequent than the required Bund-only issue panel. Securities-lending lists identify eligible issues but give no monthly nominal holdings for each German federal bond. |
| CHF | Not estimable on the same basis. SNB's annual report discloses Confederation holdings at year-end, but monthly per-ISIN face holdings could not be verified. The disclosed holding is nonzero. Its aggregate reported value supplies no monthly maturity-bucket allocation. |

## Results

| Market | 5Y correlation (DV01 / face) | 10Y correlation (DV01 / face) |
|---|---:|---:|
| Australia | −0.026 / −0.075 | −0.020 / −0.026 |
| Sweden | −0.134 / −0.145 | −0.362 / −0.362 |
| Canada | +0.318 / +0.286 | −0.179 / −0.183 |
| United Kingdom | −0.345 / −0.333 | −0.337 / −0.324 |
| Denmark, reconstructed | −0.209 / +0.188 | +0.185 / +0.175 |

The table shows same-month Pearson correlations with the bilateral convenience change using the primary buckets. See the exact [contemporaneous table](comparative_summary.csv) for both pricing outcomes and their local-currency slope intervals.

- Australia’s primary-bucket intervals span zero at both tenors and all three lags for both supply measures and both outcomes. In 2026 H1, DV01 increased by AUD 6.09mn/bp at 5Y and AUD 11.83mn/bp at 10Y while bilateral convenience fell by 4.27 bp and 5.56 bp. In 2025, the U.S. swap-spread contribution was the largest positive component at both tenors while the Australian component declined. The [Australian case](australia/README.md) includes stock-flow and announcement diagnostics.
- Sweden’s 10Y correlations fall to +0.016/+0.029 with wider buckets. In May 2026, SGB 1066 crossed below the 9-year lower bound while remaining outstanding. Its prior-month outside-Riksbank stock was SEK 85.78bn face, or SEK 58.85mn/bp DV01. Bucket migration changes both measures without requiring a sale or redemption. See the [Australia and Sweden comparison](Australia_Sweden.md).

- Canada 5Y is contemporaneously positive for bilateral convenience in both measures (+0.318 DV01, +0.286 face) and remains positive with wider bands (+0.352, +0.329). The local spread channel is much weaker (+0.105, +0.097) and its intervals span zero. At a one-month supply lead, convenience correlations turn negative (−0.322, −0.306). Canada 10Y contemporaneous correlations are negative and the principal intervals include zero.
- UK contemporaneous convenience correlations are negative in the primary buckets, with estimates of −0.345/−0.333 at 5Y and −0.337/−0.324 at 10Y (DV01/face). Local spread-compression intervals span zero and all wider-bucket contemporaneous intervals span zero. The 5Y convenience correlation becomes positive when supply leads by one month.
- Denmark reconstructed 10Y correlations are +0.185/+0.175 for convenience and +0.222/+0.216 for local compression. Wider-bucket estimates are weaker and their intervals span zero. Denmark 5Y convenience correlation reverses sign across the two measures (−0.209/+0.188).

## Interpretation

The economic channel is that a larger supply of duration outside the central bank can raise the local government yield relative to the swap rate, increasing the local contribution to relative U.S. Treasury convenience. The most informative comparison is therefore the maturity-matched local spread response, and how it changes across time and bucket definitions. The cross-country evidence shows that both the local link and its translation into bilateral convenience vary. Separating issuance, central-bank holdings and maturity migration matters because each can change measured outside-bank DV01. The findings support treating supply as a mechanism to discuss in the paper. They do not establish a robust contribution to the rebound or qualify supply as an implemented trading factor.

## Files and reproduction

- [Coverage and source gaps for all eight markets](country_coverage.csv)
- [Full four-market lead/lag table](lag_diagnostics.csv) and [calendar-period changes](calendar_periods.csv)
- [Denmark lead/lag table](dk_lags_reconstructed.csv), [calendar periods](dk_calendar_reconstructed.csv) and [year-end ISIN reconciliation](dk_annual_reconciliation.csv)
- [Quarter-end validation of UK stocks](gbp_quarterly_validation.csv) and [normalized panels, bond matches and source manifests](../../data/derived/supply_timing_2026-12-08/)
- [Australia and Sweden chart](Australia_Sweden_Supply_Timing.png), [Canada and UK chart](Canada_UK_Supply_Timing.png) and [Denmark chart](Denmark_Reconstructed_Supply_Timing.png)
- [Analysis notebook](../../notebooks/Monthly_Sovereign_Supply_Timing.ipynb)

Install the repository requirements and run `python -m src.reproduce_monthly_supply_timing /tmp/supply-timing-replay --check` from the project root to rebuild the cross-market diagnostics and charts from the tracked monthly inputs and verify the numeric tables. DV01 units are local-currency millions per bp. Face amounts are local-currency billions, so slopes for the two measures have different units. See the [data documentation](../../data/derived/supply_timing_2026-12-08/README.md) for raw-source reconstruction.
