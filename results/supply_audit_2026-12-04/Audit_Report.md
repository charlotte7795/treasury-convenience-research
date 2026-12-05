# Sovereign Bond Supply: Repository Audit and December 9 Research Plan

Audit date: December 4, 2026. **Audit only:** no new economic regression, financial-data download, pipeline change or notebook rewrite was performed. The broader execution instructions in the attached text are treated as later-stage context; the current request to audit first controls this work.

## Executive Conclusion

**Share with caveats.** A bounded foreign-supply extension is feasible before December 9. Exact replication of the original paper's historical supply regressions is not feasible with the currently assembled sample and should not displace this extension.

- The current stock panel supports **CAD, GBP, corrected NZD and SEK**, with scope qualifications below. There are 19 stock quarters, 2021Q4-2026Q2, and 14 post-2023 quarterly changes per tenor. Germany has a separate, matched **general-government / euro-area central-bank** panel, not Bund-only supply or Bundesbank-only holdings.
- **Australia is the highest-value numerical gap:** monthly RBA holdings already exist, but only one verified Commonwealth nominal gross-stock anchor is assembled. The AOFM now exposes the missing monthly face-value data and transactions publicly. Do not use the broader RBA D4 government-security series as federal nominal bond stock.
- Current 15P results remain inconclusive. Adding corrected NZD removes the favorable lagged relationship from the three-country screen. This does not establish that supply is irrelevant.
- A crucial distinction remains unresolved: **outstanding-stock change is not independently verified government net issuance; a central-bank holdings decline is not necessarily active QT sales.** The observed stock identity is useful accounting, not a causal decomposition into policy shocks.
- The local Downloads CDS workbook contains **all 16 country-tenor series and 12,111 numeric quotes**. Re-downloading those quotes is not necessary. It is outside the repository's expected input folder; the independent extraction workbook is absent. The current CDS loader also rejects **978 Canadian 5Y Excel-serial date rows** in this local file. Normalize dates and verify input version/metadata before a joint supply-CDS model. This audit does not assert that archived CDS results used the same defective serialization.
- There is **no essential Bloomberg price request at this stage**. The first work is targeted official Australian data, German scope/flow verification, and local CDS ingestion. Swiss and Danish inclusion is conditional on a genuinely compatible holdings series.

## 1. Audit Scope and Evidence

The audit covers the original project and its collaboration checkout. The [file manifest](repository_file_manifest.csv) records 129 relevant files, including code, notebooks, raw sources, processed panels, previous tables and documentation. All 115 located collaboration copies match the original files by SHA-256. Files are not counted twice as independent evidence. Screenshots or slide labels are not treated as data.

The [detailed inventory](comprehensive_supply_inventory.csv) has **63 country-measure entries**: nine currencies, seven requested categories. [Coverage checks](source_coverage_checks.csv), [normalized-panel missingness](existing_panel_missingness.csv), [CDS coverage](existing_cds_raw_coverage.csv), [quarterly CDS eligibility](cds_quarter_availability.csv), and [the preservation receipt](audit_receipt.json) retain the calculations. Numerical observations were read from saved values, not template status labels.

Reader environments were kept separate: the legacy UK `.xls` was independently read with `xlrd` installed only into a temporary directory. The research environment was not altered. Twenty-two existing analysis/notebook files were hash-checked unchanged. The audit script is `src/audit_sovereign_supply_inventory.py`.

### Country Readiness

Dates below distinguish raw availability from the narrower common analysis window. `Q19` means 19 actual quarter ends, not 19 publication vintages. Missing amounts are never replaced by zero.

| Market | Government bond stock already present | Central-bank holdings already present | Valid subtraction now? | Main remaining issue |
|---|---|---|---|---|
| AUD | One face-value Treasury Bond anchor, June 2022; D4 broad government series is a different universe | RBA AGSHSTOT and 32 bond-level ADBH series, 118 monthly observations Jan 2017-Oct 2026, AUD millions | **No historical matched gross series** | Obtain nominal Commonwealth Treasury Bond monthly face values; exclude indexed bonds, bills and semis |
| CAD | BoC G4 V37371 + V37378, 55 months Dec 2021-Jun 2026, CAD millions at par | V37371, same table; government-account V37383 also present | **Qualified same-table proxy** | Not proven domestic-CAD conventional-only: notes and real-return principal are included; index uplift is excluded |
| CHF | BIS central-government F3 candidate, 18 quarters Dec 2021-Mar 2026, CHF billions nominal | No compatible domestic-Confederation holdings located | **No** | Government bonds are not all central-government liabilities; SNB CHF bond portfolio also holds other issuers |
| DKK | BIS central-government F3 candidate, 18 quarters Dec 2021-Mar 2026, DKK billions nominal | No compatible central-government-only holdings located | **No** | Nationalbank domestic bonds include other types; headline government net debt already nets other assets |
| EUR / Germany | CSEC German S13 original long-term F3, 55 months Dec 2021-Jun 2026, EUR millions face value | SHSS U2/S121 holders of German S13 long-term F3, Q19, face value | **Broader-scope sensitivity only** | General government, all denomination currencies; holder universe is euro-area central banks, not Bundesbank alone; latest holdings provisional |
| GBP | DMO conventional gross gilts, 90 quarters Mar 2004-Jun 2026, GBP billions nominal | APF stock reconstructed from 7,680 purchase / 1,499 sale rows and maturities; nominal ISIN data | **Qualified outside-APF proxy** | Not all BoE portfolios; gross stock can retain other official holdings. DMO's separate “net” sheet is not an ex-BoE series |
| NZD | NZDM Market Nominal Bonds, monthly/bond-level source Jan 2000-Oct 2026; Q19 audited | D30 nominal RBNZ holdings less NZDM non-market RBNZ issuance; D30 has 136 months Jul 2015-Oct 2026 | **Yes, for audited Q19 definition** | All RBNZ portfolios, not LSAP-only; outside RBNZ is not pure private free float. Earlier unmatched source dates are not promoted |
| SEK | Conventional nominal government bonds from 19 original quarter-end reports, SEK billions | Riksbank bond/ISIN holdings, 170 months Aug 2012-Sep 2026; restrict SO1xxx, exclude real and green bonds | **Yes, for selected conventional universe** | Do not use total debt including bills, FX borrowing or swaps. Bond-level gross amounts already exist in archived PDFs but are not normalized |
| USD | MSPD classes and issue lines, 305 months Jan 2001-May 2026; reviewed nominal Notes/Bonds subset and maturity buckets | No Fed/SOMA holdings file located; dealer positions are not Fed holdings | **No ex-Fed measure assembled** | Existing studies use gross Treasury supply; Fed subtraction is optional for a U.S. comparator, not needed for the foreign-only time-FE test |

### GDP, Issuance and Maturities

- **Nominal GDP:** OECD file contains all eight foreign countries, 22 quarterly observations per country **for each of N and Y adjustments**, 2021Q1-2026Q2, current-price local-currency millions. Existing supply code sums four NSA quarters, yielding Q19 annual denominators. Seasonally adjusted observations are already present; do not download them again. Historical release dates are absent. USD has broad federal debt and debt/GDP files, 1966Q1-2026Q1, but no independent standalone nominal GDP file was located.
- **Government gross issuance/redemptions:** no validated historical flow decomposition is normalized for the eight foreign countries. NZDM `Monthly_change` is only the latest October 2026 reconciliation, not a 2023-2026 flow history. BoE APF purchases/sales are **central-bank transactions**, not Treasury issuance/redemptions. Swedish archived reports include single-month changes, not a complete monthly transaction history for every quarter.
- **U.S. raw flow fields exist:** MSPD table 3 has `issued_amt`, `redeemed_amt`, `issue_date`, `maturity_date`, `inflation_adj_amt`, and source line numbers. Their cumulative-versus-period interpretation and nested class totals must be checked before summing them as monthly issuance. Requesting these same fields again is unnecessary.
- **Maturity-specific data:** U.S. nominal issue-level stock is already sufficient for reviewed remaining-maturity buckets. Australia's RBA holdings, NZDM gross stock, BoE APF holdings and Riksbank holdings have bond/maturity detail. UK gross stock has coarse maturity bands; Swedish gross bond amounts and maturities are in the existing PDFs, not yet a machine-readable bond panel. NZD D30 holdings are aggregate, so gross NZDM bond detail alone cannot generate ex-RBNZ maturity buckets. No common foreign 5Y/10Y net-supply panel exists.
- **Publication evidence:** only Sweden's 19 gross-stock release dates are recorded throughout the normalized country panel. Other holdings/GDP historical release-date fields are blank. Snapshot headers such as RBA Nov 2 and D30 Nov 17 do not establish when each past observation was known. German latest SHSS holdings carry `P` (provisional).

### Compatibility Gates

Before subtracting, match issuer sector, instrument class, denomination currency, valuation, reference date and reporting ownership convention. Face/nominal quantities avoid ordinary bond-price valuation effects, but do not remove FX translation, index uplift, reclassification, revisions or maturity-bucket migration.

The current corrected panel has 76 paired rows for CAD/GBP/NZD/SEK. Germany is **not missing everywhere**: its 19 matched pairs are assembled separately by `german_general_government()`. Conversely, neither the Australian single anchor nor CHF/DKK BIS candidates authorize a complete net-supply series. The “net outside CB” label must not imply every other government holder has been removed.

The old `build_public_sovereign_supply.py::new_zealand()` still recreates the invalid NZDM-only measure if called on its own. The current dynamics runner replaces that country with the D30 bridge; the old paired-stress runner rejects the withdrawn scope by default. Proposed cleanup after the audit: quarantine or deprecate that legacy collector path, preserving its archived output rather than silently overwriting it.

## 2. Previous Supply Research: What Is Already Done

| Study and controlling evidence | Question, method and sample | Existing result | Limit / unresolved issue |
|---|---|---|---|
| Broad FRED U.S. fiscal screen; `analyze_eq5_supply_extension.py`, `Eq5_UST_Supply_Extension_First_Pass.md` | Aggregate G10 Treasury convenience against broad U.S. debt/GDP and controls; monthly 2000-Jun 2026, quarterly debt carried into months | 5Y level correlation -0.822; standardized level coefficient -17.93 bps, HAC t=-5.91; annual-change coefficient -0.41, t=-0.18 | **U.S. fiscal pressure**, not foreign spreads. Persistence and broad debt scope. Old quarter-start labels/forward fill are not quarter-end or release-time alignment; do not reuse as a forecast feature |
| Official U.S. supply/dealer first pass; `analyze_eq5_supply_dealer_official.py` | MSPD maturity supply and NY Fed inventory versus aggregate 5Y/10Y convenience; fiscal Jan 2001-May 2026, dealer subperiod after 2013 | Level correlations -0.854/-0.857 for selected 5Y/10Y buckets; post-2013 level coefficients mixed | Early all-security maturity construction differs from the later nominal-only reconciliation. Reporting breaks and trends; dealer inventory is not spare capacity. Superseded for headline interpretation |
| U.S. robustness family; `analyze_eq5_supply_dealer_robustness.py`, robustness memo | Detrending, annual differences, post-2013 samples, reporting-break dummies and within-break correlations | Level relationships weaken; 10Y inventory signs vary across reporting regimes | **U.S. supply/inventory**, not a foreign-supply mechanism. First-pass break dummies are weaker than excluding whole differencing windows crossing a break |
| Reviewed U.S. supply/inventory extension; `analyze_treasury_interim.py`, notebook 15/15C, final-findings memo | Nominal Notes/Bonds only, CUSIP line reconciliation, fixed cohorts, 2013-Apr to 2026-May; controls, calendar HAC, full break-window exclusion | Annual-change gross-supply coefficients -4.336 bps/SD (5Y, CI [-6.703,-1.970]) and -5.662 (10Y, [-9.121,-2.203]), 104 complete months; supply-share intervals cross zero | Valid bounded **U.S. descriptive association**; not foreign issuance, not ex-Fed supply, not causality. 10Y (7,11] bucket differs from paper (6,11] |
| Fixed pre-stress gross-debt screen; `analyze_stress_supply_pilot.py`, notebook 15H | October 2022 IMF gross general-government debt/GDP exposure versus relative-convenience responses in 13 recent stress weeks; weekly cross-sectional slopes with temporal HAC | Positive point estimates; excluding the April 2025 tariff weeks makes intervals include zero | **Safe-haven heterogeneity**, not post-2023 stock dynamics or foreign spread compression. Broad IMF debt is not marketable nominal bond supply |
| Legacy net-versus-gross stress screen; notebook 15I, `stress_supply_paired_*`, `stress_supply_net_minus_gross.csv` | Fixed 2021Q4/2022Q2 exposures, four/five/six-country designs and stress-week responses | Former positive results and net-minus-gross contrasts are retained for audit only | **WITHDRAWN:** wrong NZD holdings definition. Do not revive these coefficients by citing the later D30 correction; they were not re-estimated with corrected data |
| Current foreign supply dynamics; `analyze_supply_dynamics.py`, notebook 15P, `supply_dynamic_regressions.csv` | Changes in foreign government yield minus local swap; actual quarterly stock changes / lagged trailing-4Q GDP; country and quarter FE; 2023Q1-2026Q2; 14 quarters; net, one-quarter lag, gross/holdings split; HAC 2/4, country deletion | Corrected four-market net slopes +9.141 / +5.453 bps per 10 GDP pp; CIs [-14.828,33.111] / [-15.028,25.934]. Lag slopes -1.101/-5.428, CIs include zero. Adding Germany gives +6.938/+4.548, imprecise | **Directly relevant foreign-spread mechanism**, but small sample and qualified scopes. Country/time FE identify relative cross-country changes, not a common global QT effect. No independent issuance/CB transaction-flow decomposition; no supply+CDS regression yet |

The favorable three-country lag slopes (+38.03/+20.76) lose support when corrected NZD is included. This is already documented sensitivity, not an invitation to select the three-country sample. The main 15P specification need not be run again unless inputs/scope genuinely change.

Rebound accounting and foreign swap/yield decomposition (`analyze_foreign_swap_spread_rebound.py`, `analyze_treasury_final.py`, notebook 15B-15C) locate the positive foreign-spread contribution. They do **not** estimate a supply mechanism. Country stress attribution 15G is another different question. CDS-only Extension 1 and forecasting/trading 15J-15Q do not contain a joint supply-CDS mechanism test.

## 3. Reconciliation with the Original Paper

Controlling version: the local 71-page `Decoupling Dollar and Treasury Privilege.pdf`, not an assumed latest online revision.

| Paper object | Verified definition and specification | Difference from our current 15P |
|---|---|---|
| Section 3.4, PDF p15 | CRSP face-value U.S. Treasury supply in <1, 1-3, 3-6, 6-11, 11-30 year maturity ranges; Haver nominal GDP; quarterly debt averages; foreign government outstanding from national sources | We use official MSPD for an older U.S. extension; foreign 15P uses quarter-end matched stock changes and trailing-4Q OECD GDP |
| Eq.8 / Table 6, PDF pp29-30/52 | 5Y Treasury convenience on separate log U.S. and foreign federal debt/GDP terms, VIX and optional equivalent-tenor U.S./foreign CDS; 2000-2024, pre/post-GFC; country FE; spatial/serial robust errors with eight quarterly lags | Not the same dependent variable, period, normalization or FE design as 15P. This is not simply a regression on one foreign-minus-U.S. supply ratio |
| Eq.9 / Table 7, PDF pp31-32/53 | Pooled 3M/1Y/5Y/10Y convenience with tenor-specific U.S. supply/GDP; country FE; main text says columns 2-6 also include time FE; CDS in later columns | Common U.S. supply can be identified across tenors in that pooled design. It cannot be separately identified in our single-tenor model with full quarter FE |
| Figure 9, PDF p46 | Cross-country 2010-2025 average 10Y swap-minus-government yield spread versus average debt/GDP, with and without CB holdings | A long-period cross-section, not post-2023 quarterly causal evidence. Our 2021-2026 holdings sample cannot exactly reproduce it |
| Appendix Table A4, PDF p70 | 5Y convenience with foreign federal debt net of CB holdings / GDP, country FE, VIX and optional CDS; U.S. row labeled tenor-specific supply/GDP | Important predecessor to our mechanism. The note does not justify assuming all U.S. supply is ex-Fed. Historical holding/source/annualization details still need author-level reconciliation for exact replication |

The paper finds negative U.S. and positive foreign supply associations with relative Treasury convenience; tenor-specific U.S. effects vary by period and weaken in some post-GFC specifications. Its empirical association and conceptual intermediary mechanism are not an exogenous issuance experiment. Our extension should be described as a **new post-2023, source-matched foreign-spread test**, not an exact replication of Tables 6/7/A4.

## 4. Additional Data: Exact, Prioritized Requests

Full fields, dates, priorities and fallback status are in [Data_Acquisition_Plan.csv](Data_Acquisition_Plan.csv). **Freeze the primary economic window at 2023Q1-2026Q2** and collect stock anchors back to 2021Q4. Do not extend the endpoint merely because one provider has newer observations.

### Priority 1: Australia

From the [official AOFM Data Hub](https://www.aofm.gov.au/data-hub), obtain the settlement-basis **Treasury Bonds** face-value month-end history, December 2021-June 2026. The page identifies `portfolio_aggregate_-_treasury_bonds_-_settlement.xlsx`; request date, bond identifier, maturity and nominal face amount. This is the missing gross leg for existing RBA holdings. Do not mix dealt-date stock with settlement-date holdings or use indexed/semigovernment totals.

For the issuance-versus-runoff question, use the same hub's `treasury bonds - issuance.xlsx`, `treasury bonds - buybacks.xlsx` and `treasury bonds - conversion and switch.xlsx`; require settlement date, issue/ISIN, nominal quantity and transaction type. Verify maturity/redemption amounts from matched bond histories or obtain the official redemption schedule. Use Jan 2022-Jun 2026 transaction history and a Dec 2021 opening balance. Do not substitute cash proceeds or a borrowing forecast for face-value quantities. File links are verified on the page; actual historical rows are not downloaded or asserted complete in this audit.

### Priority 2: Germany

**Reuse** `ecb_csec_de_long_gov_face.csv` and `ecb_shss_de_long_gov_face.csv`; 19 matched quarter ends already exist. First confirm the intended holder universe: domestic-currency central-bank absorption should normally include the Eurosystem holdings of German debt, not just the Bundesbank. Existing SHSS uses U2/S121; label it accordingly.

For genuine flow decomposition, request the ECB CSEC/SHSS issuance, redemption and net-transactions counterparts with the **same** issuer, instrument, maturity, currency and face-value definitions. Check public availability in the [SHSS documentation](https://data.ecb.europa.eu/data/datasets/SHSS/data-information) and [ECB securities methodology](https://www.ecb.europa.eu/stats/financial_markets_and_interest_rates/securities/html/index.en.html). Some detailed holder/issuer breakdowns are restricted; no narrower key is presumed to exist.

For a federal-only comparison, the [Bundesbank securities-issues statistics](https://www.bundesbank.de/en/statistics/money-and-capital-markets/-/securities-issues-statistics-809422) provide nominal stock and issuance/redemption tables, including public debt by issuer. Obtain central-government conventional nominal bonds, excluding bills and indexed securities, plus matching federal-issuer nominal CB holdings **only if published and comparable**. Otherwise retain the existing S13 sensitivity, not an invalid federal-stock minus S13-holdings subtraction. The Finance Agency's outstanding/own-holdings page provides another source, but own holdings are issuer inventory, not central-bank holdings; its jurisdiction notice must not be falsely accepted.

### Priority 3: Switzerland and Denmark, Conditional

- **CHF:** [FFA data/publications](https://www.efv.admin.ch/en/data-publications) lists Confederation bond outstanding and auction-result files. Request historical month-end domestic nominal Confederation bonds and face-value transactions for the same 2021Q4-2026Q2 interval. Separately establish an SNB **Confederation-only nominal holdings** series. [SNB documentation](https://www.snb.ch/en/services-events/digital-services/faq-overview/qas_assets) explicitly says its CHF bond portfolio includes other issuers; that total is not a compatible subtraction. If a nominal issuer breakdown is unavailable, use gross-only supplementary evidence or exclude CHF from net-supply tests, without setting holdings to zero.
- **DKK:** [Nationalbank's securities statistics](https://www.nationalbanken.dk/en/news-and-knowledge/data-and-statistics/securities/20260327-the-insurance-and-pension-sector-owns-nearly-half-of-government-debt-securities) links to its [government-debt securities Statbank view](https://nationalbanken.statbank.dk/nbf/252900). Request DKK central-government nominal bonds by holder, specifically central bank, plus gross issuance/redemptions. Verify 2023 history and nominal basis before inclusion. A central-bank balance-sheet domestic-bonds line, mortgage bonds, and government debt net of Treasury-account assets are not substitutes.

Time-box each optional country to half a day. Failure to obtain compatible holdings is a documented exclusion, not grounds for widening the definition until the result becomes significant.

### Existing-Country Flows and Optional U.S. Comparator

- CAD: use [BoC bond/ISIN outstanding](https://www.bankofcanada.ca/markets/government-securities-auctions/goc-t-bills-bonds-outstanding/) and government transaction records to resolve domestic conventional scope and separate face issuance/redemptions. Existing G4 stock/holdings do not need re-download for the current proxy.
- GBP: [DMO gross/net issuance](https://dmo.gov.uk/data/gilt-market/gross-and-net-issuance-data/) has monthly data. Select conventional nominal quantities and reconcile with debt stock; cash sales and index-linked totals must remain separate. Existing APF purchases/sales already support an all-APF holding-stock runoff calculation, not an all-BoE calculation.
- NZD: no D30 re-download. Historical nominal NZGB tender/syndication, buyback and redemption transactions are needed **only** to label Delta G as verified government net issuance. Existing D30 stock changes support the weaker balance-change accounting.
- SEK: **extract existing** archived bond-level gross quantities/maturities before requesting more gross stock data. For actual flows, get the missing intervening-month reports or official nominal issuance/redemption transactions from [Riksgalden](https://www.riksgalden.se/en/press-and-publications/publications/Government-debt/). Do not equate net borrowing requirement with conventional bond issuance.
- USD optional: current gross MSPD data suffice for the existing U.S. study. [NY Fed SOMA](https://www.newyorkfed.org/markets/soma-holdings) can supply Treasury CUSIP/par holdings for an ex-Fed comparator; match nominal Notes/Bonds and dates, exclude TIPS/FRNs/MBS as appropriate. Direct BEA nominal GDP would be needed for a genuine U.S. debt/GDP reconstruction. Neither addition is required for the foreign-only time-FE mechanism test.

### Bloomberg: No Unverified Ticker Request

No necessary new Bloomberg quote series has been established. For any future official-source failure, the request must state domestic issuer and nominal instrument universe, face/nominal amount rather than market value, reference date, holder identity, settlement date, units, December 2021-June 2026 monthly/quarterly coverage, and exact series/field metadata. **Verified Bloomberg ticker: not established for the missing supply/holdings series.** A candidate must be researched on DES/FLDS and independently reconciled before any BDH template is generated. No invented ticker or generic PX_LAST template is supplied here.

## 5. Proposed Empirical Work, Locked Before New Results

### A. Long-Horizon Accounting First

For the four existing measured markets, then Australia if matched data pass, fix 2023Q1-2026Q2. Keep Germany as a separately labeled broader-scope sensitivity. Show quarter-end gross bond stock G, comparable CB holdings H, and N=G-H. Plot local-currency balances and GDP-normalized values separately.

At matched March 2023/June 2026 endpoints, pair the stock reference dates with the last common observed rate session at or before each quarter-end (maximum seven calendar days stale, no filling). Show a same-quarter monthly-mean rate sensitivity. Do **not** pair quarter-end stock with a full 2023 or Jan-Sep 2026 annual average. Dates/cohorts must be identical within each comparison.

Decompose Delta N = Delta G - Delta H in local currency and with a **fixed initial annual-GDP denominator**, so contributions add exactly. If displaying changes in N/GDP, separately show the denominator-growth effect; do not attribute that effect to issuance or QT. Delta G is labeled balance change until gross issuance, maturity redemptions and buybacks reconcile; Delta H includes maturities, sales, purchases and any stock-flow adjustments, not just active sales.

Use two country-labeled scatter panels: change in outside-CB supply versus compression of foreign swap-minus-government yield, at 5Y and 10Y. Four/five/six points are descriptive; both maturities for one country do not double the independent country count. This first answer to the long-horizon question has not yet been produced in matched supply/rate form.

### B. Reuse the Existing Quarterly Design

Define b = government yield minus local swap = negative foreign swap spread. An increase in b is foreign spread compression and contributes positively to relative Treasury convenience. Supply pressure predicts a positive association, not an automatic causal effect.

Primary model, separately at 5Y and 10Y:

`Delta b[i,q,n] = country_FE + quarter_FE + beta[n] * (Delta N[i,q] / previous_4Q_GDP[i,q] * 10) + error`.

Use the **already completed** 15P specifications: contemporaneous net balance change; one-quarter lagged net change; and a separate model with Delta G and negative Delta H. Never include net, gross and holdings together because of their accounting collinearity. For a fair gross-versus-net comparison, use identical country-quarter observations and report coefficient/interval, within fit and residual variation, not the most favorable p-value.

Do not refit merely to relabel existing results. Re-estimation is justified only after a material scope correction, new valid Australian inputs, verified flow data, or the one planned CDS comparison. Do not add many lags, thresholds or country trends to this 14-quarter sample.

Quarter effects remove common global repricing, including the common U.S. term. Thus beta measures **relative cross-country association**, not how much of the aggregate worldwide rebound was caused by QT. A common U.S. supply/VIX/U.S. CDS regressor is collinear with these single-tenor quarter effects and should not be added as if separately identified.

### C. Maturity Contrast Without Mislabeling Aggregate Supply

Compare 5Y and 10Y responses on the exact same country-quarter sample; estimate the paired contrast using Delta b[10Y] minus Delta b[5Y], or jointly preserve outcome covariance. Do not compare two independent t-statistics. With one aggregate G/H input, this is **maturity-dependent price sensitivity**, not proof of maturity-specific supply scarcity. Bucket-level causal claims require matched gross and CB holdings by remaining maturity.

### D. One Incremental CDS Test, Subject to Coverage

Use the existing 16-series local workbook; first normalize Excel serial dates and confirm country/reference-entity/unit conventions, especially CANPAC. Preserve raw values and reconcile version/checksum against the archived coverage table. Missing independent extraction is an audit gap, not a reason to redownload existing numeric quotes.

Aggregate CDS using actual observations and the same quarter/date convention as rates. Count eligible levels and adjacent changes explicitly. The audit's CDS-only screen (at least 15 observations in each of three months) leaves just **four common quarterly levels and two adjacent changes at 5Y**, and **six levels/four changes at 10Y**, for CAD/GBP/NZD/SEK jointly. These are upper bounds before matching rate dates, not a usable balanced 14-quarter joint sample.

Therefore do not mechanically require a balanced four-country CDS panel, forward-fill missing CDS quarters, or claim 56 independent observations. A pre-declared **unbalanced matched sample** may be used for one baseline versus baseline-plus-Delta-CDS comparison, with country and quarter FE and identical observations in both models. Publish country/quarter counts, effective within-time variation, and whether the two price tenors share a meaningful comparison sample. Stop if the design is rank-deficient or contains too few independent quarters. A full-history CAD/NZD plus broader Germany subset can be shown as a separate, explicitly narrower diagnostic, subject to metadata, not selected because its coefficient is significant.

Report the supply effect/interval before and after CDS and incremental within R-squared, without treating in-sample fit as prediction. U.S. CDS is not a prerequisite: its common change is absorbed by quarter FE in the separate-tenor model. Missing early AUD 10Y, GBP 5Y, DKK and SEK CDS coverage is a real precision limitation; do not prioritize a broad CDS history pull before the supply mechanism.

### E. Robustness and Effective Sample Size

- Freeze country inclusion by measurement quality: current four; add Australia if independently matched; Germany separately; CHF/DKK only if compatible. Retain the original three-country screen for historical sensitivity, not as a selected main sample.
- Retain country-deletion and HAC 2/4 results already in 15P. There are 14 quarterly shocks, not 56/70 independent shocks or hundreds of interpolated monthly observations. Four/five country clusters are too few for routine cluster-asymptotic certainty.
- Prefer differences to trending levels. Report exploratory intervals, economic magnitudes and leave-one-country influence; acknowledge small-T uncertainty and no multiplicity-adjusted confirmatory inference.
- Verify stock identity and stock-flow residuals. Keep original maturity versus remaining maturity, APF versus all central-bank holdings, and original versus revised data separate.
- Benchmark definitions remain heterogeneous across countries; retain the existing NZD swap-convention caveat. Changing the supply measure does not validate the swap benchmark independently.
- No supply-augmented forecasting before verified release-date histories. Lagging a quarter-end observation is not proof it was published. If later feasible, forward-fill only after the documented release date, never backfill. Forecasting is not a required December 9 deliverable.

## 6. Work Schedule and Stopping Rules

| Date | Bounded work | Completion check |
|---|---|---|
| Dec 4 | Finish this audit, freeze definitions and preserve earlier results | Inventory, prior-study map, exact gaps and unchanged-pipeline receipt |
| Dec 5 | Acquire only Australian nominal gross stock/transactions; verify German scope/flow options; normalize existing CDS input dates | Gross/holdings compatibility gates, stock-flow bridge, no data-driven country selection |
| Dec 6 | Produce matched long-horizon supply accounting and two price-tenor scatter plots; update existing 15P only for genuine new inputs | Equal countries/dates; Delta N identity; clear balance-change versus actual net-issuance labels |
| Dec 7 | One nested supply-versus-supply-plus-CDS test if sample and metadata permit; otherwise document the non-estimability | Same sample in nested models, actual quarter counts, no filled credit series |
| Dec 8 | Complete pre-specified scope/country/maturity/HAC sensitivity; write economic interpretation | Explain instability rather than search for significance; preserve negative results |
| Dec 9 | Freeze economic results and integrate into original notebook | Reproducible source-to-result trace; explicit limitations; no further country expansion |

Do not start a 2000-2024 global supply reconstruction, exact all-paper replication, new forecasting architecture, or a presentation redesign in this audit. Stop optional acquisition by Dec 6 if comparable inputs cannot be obtained. A transparent result of **economically plausible but empirically inconclusive** is acceptable; a spurious causal story is not.

## What Can and Cannot Be Concluded Now

**Can:** reconstruct and validate relative Treasury convenience; attribute its rebound mechanically to the components; audit actual outside-CB/APF stock histories for four qualified markets plus broader Germany; report the already completed, imprecise quarterly foreign-spread associations; identify exactly what Australia is missing; establish that the current all-four balanced CDS design is too thin.

**Cannot:** say government net issuance rather than central-bank reduction caused the rebound; interpret Delta H as active QT sales; claim broad German debt is Bund-only or U2 holders are Bundesbank-only; infer absent Swiss/Danish holdings are zero; infer actual portfolio returns from a spread P&L proxy; claim exact original-paper supply replication or a leakage-free supply forecast.

The remaining high-value contribution is a **measurement-disciplined economic mechanism test with honest negative results**, not another generic price download. The pipeline and notebook are intentionally unchanged pending that execution phase.
